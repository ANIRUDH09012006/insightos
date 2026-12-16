from io import BytesIO
import sqlite3
import numpy as np
import pandas as pd
import pytest
from insightos import charts, ml, operations, stats
from insightos.ingest import ingest, persist_duckdb

@pytest.fixture
def frame():
    rng=np.random.default_rng(112)
    return pd.DataFrame({'sales':rng.normal(size=120),'cost':rng.normal(size=120),
       'units':rng.integers(1,10,120),'region':rng.choice(['north','south','west'],120),
       'category':rng.choice(['A','B','C'],120)})

@pytest.mark.parametrize('operation',sorted(operations.OPERATIONS))
def test_operation(frame,operation):
    result=operations.execute(frame,operation,column_id='sales',group_id='region')
    assert result is not None
    if operation=='count': assert result==120
    elif operation=='group_count': assert result.sum()==120
    elif operation=='sum': assert result==pytest.approx(frame.sales.sum())
    elif operation=='mean': assert result==pytest.approx(frame.sales.mean())
    elif operation=='variance': assert result==pytest.approx(frame.sales.var())

def test_analytics_expected_values():
    f=pd.DataFrame({'x':[1.,2.,2.,None,-1.,5.], 'g':['A','A','B','B','B','C']})
    expected={'count':6,'missing':1,'nonmissing':5,'distinct':4,'duplicates':1,'sum':9,
              'mean':1.8,'median':2,'range':6,'min':-1,'max':5,'negative':1,'positive':4,
              'zeros':0,'q1':1,'q3':2,'iqr':1,'missing_rate':1/6}
    for op,value in expected.items(): assert operations.execute(f,op,'x')==pytest.approx(value)
    assert operations.execute(f,'group_sum','x','g').to_dict()=={'A':3,'B':1,'C':5}

@pytest.mark.parametrize('name', sorted(charts.CHARTS))
def test_chart_renders_png(frame,name):
    spec={'kind':name,'x_id':'sales','y_id':'cost','size_id':'units'}
    if name=='stacked_bar': spec.update(x_id='region',y_id='category')
    figure=charts.render_chart(frame,spec)
    target=BytesIO(); figure.savefig(target,format='png')
    assert target.getvalue().startswith(b'\x89PNG\r\n\x1a\n')

@pytest.mark.parametrize('name',sorted(ml.ALGORITHMS))
def test_algorithm_fits_and_handles_unseen_rows(frame,name):
    X=frame[['sales','cost','units']]
    train,test=X.iloc[:90],X.iloc[90:]
    task,_=ml.ALGORITHMS[name]
    target=frame['sales']+frame['cost'] if task=='regression' else (frame['sales']>0).astype(int)
    estimator=ml.fit_algorithm(name,train,target.iloc[:90] if task in {'regression','classification'} else None)
    if name=='pca': assert estimator.transform(test).shape==(30,2)
    else: assert len(estimator.predict(test))==30

@pytest.mark.parametrize('name',sorted(stats.TESTS))
def test_statistical_function(frame,name):
    a,b=frame.sales.to_numpy(),frame.cost.to_numpy()
    if name=='chi_square_independence': args=([[4,3],[2,7]],)
    elif name=='shapiro': args=(a,)
    else: args=(a,b)
    result=stats.run_test(name,*args)
    assert np.isfinite(result['statistic']) and 0<=result['p_value']<=1

@pytest.mark.parametrize('format',['csv','xlsx','sqlite'])
def test_ingestions_and_duckdb(frame,tmp_path,format):
    path=tmp_path/f'sales.{format}'
    if format=='csv': frame.to_csv(path,index=False)
    elif format=='xlsx': frame.to_excel(path,index=False)
    else:
        with sqlite3.connect(path) as c: frame.to_sql('sales',c,index=False)
    loaded, manifest=ingest(path,table='sales' if format=='sqlite' else None)
    pd.testing.assert_frame_equal(loaded.drop(columns='_row_id'),frame,check_exact=False,rtol=1e-12)
    assert manifest['rows']==120 and len(manifest['sha256'])==64
    assert persist_duckdb(loaded,tmp_path/'sales.duckdb')==120

def test_stats_known_results():
    assert stats.run_test('pearson',[1,None,3,4],[2,7,6,8])['statistic']==pytest.approx(1)
    assert stats.run_test('chi_square_independence',[[5,5],[5,5]])['p_value']==pytest.approx(1)

def test_nlq_guards():
    from insightos.nlq import parse
    for question in ['drop table sales','SUM(sales); DELETE rows','mean sales vs mean cost',
                     'mean sales where region equals west','mean and median sales']:
        with pytest.raises(ValueError): parse(question,['sales','cost','region'])

def test_duplicate_detection_ignores_internal_ids():
    from insightos.quality import profile
    f=pd.DataFrame({'_row_id':[0,1,2],'x':[10,10,12]})
    assert profile(f)['duplicates']==1
