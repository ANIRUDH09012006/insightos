"""Batch processing, test recommendations and benchmarkable ML selection."""
from __future__ import annotations
import hashlib
from pathlib import Path
import duckdb
import numpy as np
import polars as pl
from sklearn.metrics import f1_score, mean_absolute_error
from sklearn.model_selection import train_test_split
from sklearn.ensemble import IsolationForest
from sklearn.inspection import permutation_importance
from .advanced import load_frame
from .ingest import MAX_BYTES
from .ml import fit_algorithm,ALGORITHMS
from .stats import describe_test

def lazy_profile(path,max_rows=1_000_000):
    path=Path(path)
    if path.stat().st_size>MAX_BYTES or not 1<=max_rows<=5_000_000:
        raise ValueError('Input exceeds resource limits')
    scan={'.csv':pl.scan_csv,'.parquet':pl.scan_parquet,'.ndjson':pl.scan_ndjson}.get(path.suffix.lower())
    if scan is None: raise ValueError('Use CSV, Parquet or NDJSON')
    # Read one extra row to detect over-limit inputs without reporting a
    # prefix count as the total dataset size.
    f=(scan(path,null_values='') if path.suffix.lower()=='.csv' else scan(path)).limit(max_rows+1)
    # Polars exposes streaming as a boolean in the supported 1.x API; passing
    # it as an engine name is rejected by current releases.
    missing=f.select(pl.len().alias('rows'),pl.all().null_count().name.suffix('_nulls')).collect(streaming=True)
    profile = missing.to_dicts()[0]
    if profile['rows'] > max_rows:
        raise ValueError(f'Input exceeds the {max_rows:,}-row profiling limit')
    return profile

def append_batch(db_path,file_path,table=None):
    p=Path(file_path)
    if p.stat().st_size>MAX_BYTES: raise ValueError('Input exceeds resource limits')
    with p.open('rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
    if p.suffix.lower() in {'.sqlite','.sqlite3','.db'}:
        digest=hashlib.sha256((digest+':'+str(table)).encode()).hexdigest()
    df=load_frame(p,table=table).drop(columns=['_row_id'],errors='ignore')
    with duckdb.connect(str(db_path),config={'threads':1,'memory_limit':'512MB'}) as c:
        c.execute('BEGIN TRANSACTION')
        c.execute('CREATE TABLE IF NOT EXISTS batch_registry (digest VARCHAR PRIMARY KEY, rows BIGINT)')
        if c.execute('SELECT rows FROM batch_registry WHERE digest=?',[digest]).fetchone():
            return {'appended':0,'duplicate_batch':True}
        c.register('incoming_batch',df)
        c.execute('CREATE TABLE IF NOT EXISTS source_data AS SELECT * FROM incoming_batch LIMIT 0')
        target=c.execute('DESCRIBE source_data').fetchall()
        incoming=c.execute('DESCRIBE incoming_batch').fetchall()
        if [(r[0],r[1]) for r in target]!=[(r[0],r[1]) for r in incoming]:
            raise ValueError('Batch schema differs')
        if c.execute('SELECT COUNT(*) FROM source_data').fetchone()[0]+len(df)>1_000_000:
            raise ValueError('Total row cap exceeded')
        c.execute('INSERT INTO source_data SELECT * FROM incoming_batch')
        c.execute('INSERT INTO batch_registry VALUES (?,?)',[digest,len(df)])
        c.execute('COMMIT')
        return {'appended':len(df),'duplicate_batch':False}

def select_model(frame,target,task,seed=42):
    if task not in {'classification','regression'}: raise ValueError('Choose classification or regression')
    clean=frame.dropna(subset=[target])
    x=clean.drop(columns=[target,'_row_id'],errors='ignore').select_dtypes('number')
    y=clean[target]
    x_dev,x_test,y_dev,y_test=train_test_split(x,y,test_size=.2,random_state=seed,
        stratify=y if task=='classification' else None)
    x_train,x_valid,y_train,y_valid=train_test_split(x_dev,y_dev,test_size=.25,random_state=seed,
        stratify=y_dev if task=='classification' else None)
    score=(lambda a,b:f1_score(a,b,average='macro',zero_division=0)) if task=='classification' else mean_absolute_error
    runs={}
    for name,(kind,_) in ALGORITHMS.items():
        if kind==task:
            m=fit_algorithm(name,x_train,y_train)
            runs[name]=float(score(y_valid,m.predict(x_valid)))
    selected=(max if task=='classification' else min)(runs,key=runs.get)
    estimator=fit_algorithm(selected,x_dev,y_dev)
    score_name='f1_macro' if task=='classification' else 'neg_mean_absolute_error'
    importance=permutation_importance(estimator,x_test,y_test,n_repeats=3,random_state=seed,n_jobs=1,scoring=score_name)
    return {'selected':selected,'validation':runs,'test':float(score(y_test,estimator.predict(x_test))),
        'split_rows':[len(x_train),len(x_valid),len(x_test)],
        'test_permutation_importance':dict(zip(x.columns,importance.importances_mean.tolist()))}

def unsupervised(frame):
    x=frame.drop(columns=['_row_id'],errors='ignore').select_dtypes('number')
    if x.shape[1]<2: raise ValueError('At least two numeric columns needed')
    clusters=fit_algorithm('kmeans',x).predict(x)
    components=fit_algorithm('pca',x).transform(x)
    detector=IsolationForest(n_estimators=30,random_state=42,n_jobs=1)
    anomalies=detector.fit_predict(x.fillna(x.median()).fillna(0))==-1
    return {'counts':np.bincount(clusters).tolist(),'components':list(components.shape),'anomalies':int(anomalies.sum())}

def statistical_insight(frame,left,right,relation='correlation'):
    a,b=frame[left],frame[right]
    methods={'correlation':'spearman','difference':'welch_t','association':'chi_square_independence'}
    method=methods[relation]
    args=(a,b) if relation!='association' else (__import__('pandas').crosstab(a,b),)
    r=describe_test(method,*args)
    if relation=='association':
        r['excluded_rows']=len(frame)-r['sample_sizes']['observations']
    r.update(method=method,conclusion=f"Observed {method} statistic of {r['statistic']:.4g} with p={r['p_value']:.4g} under the listed assumptions.")
    return r
