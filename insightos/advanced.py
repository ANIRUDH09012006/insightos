from __future__ import annotations
import json, re
from pathlib import Path
import duckdb
import pandas as pd

from .nlq import parse
from .ingest import ingest, MAX_BYTES

def quote(name):
    return '"' + name.replace('"', '""') + '"'

def load_frame(path, *, table=None, maximum=1_000_000):
    path=Path(path)
    if not 1<=maximum<=1_000_000 or path.stat().st_size>MAX_BYTES:
        raise ValueError('Input exceeds resource limits')
    suffix=path.suffix.lower()
    if suffix not in {'.parquet','.json','.jsonl','.ndjson'}:
        return ingest(path, table=table, max_rows=maximum)[0]
    with duckdb.connect(config={'threads':1,'memory_limit':'512MB'}) as c:
        source='read_parquet' if suffix=='.parquet' else 'read_json_auto'
        return c.execute(f'SELECT * FROM {source}(?, hive_partitioning=false) LIMIT ?' if suffix=='.parquet'
                         else f'SELECT * FROM {source}(?) LIMIT ?', [str(path),maximum]).fetchdf()

_SCALARS={'mean':'AVG','min':'MIN','max':'MAX','median':'MEDIAN','sum':'SUM',
          'std':'STDDEV_SAMP','variance':'VAR_SAMP','nonmissing':'COUNT','skew':'SKEWNESS',
          'kurtosis':'KURTOSIS'}
_GROUP={'group_mean':'AVG','group_min':'MIN','group_max':'MAX','group_median':'MEDIAN','group_sum':'SUM'}

def compile_plan(plan, columns):
    if set(plan)-{'intent','column_id','group_id'}:
        raise ValueError('Unknown plan fields')
    op,c,g = plan['intent'],plan.get('column_id'),plan.get('group_id')
    if c is not None and c not in columns or g is not None and g not in columns:
        raise ValueError('Unknown column')
    if op=='count' and c is None and g is None: return 'SELECT COUNT(*) AS value FROM source_data'
    if op=='group_count' and c is None and g is not None:
        gr=quote(g); return f'SELECT {gr} AS group_key, COUNT(*) AS value FROM source_data GROUP BY 1 ORDER BY 1 LIMIT 10000'
    if c is None: raise ValueError('Missing value column')
    x=quote(c)
    if op in _GROUP and g is not None:
        gr=quote(g); return f'SELECT {gr} AS group_key, {_GROUP[op]}({x}) AS value FROM source_data GROUP BY 1 ORDER BY 1 LIMIT 10000'
    if g is not None: raise ValueError('Unexpected group')
    if op in _SCALARS: expr=f'{_SCALARS[op]}({x})'
    elif op=='missing': expr=f'COUNT(*)-COUNT({x})'
    elif op=='missing_rate': expr=f'(COUNT(*)-COUNT({x}))::DOUBLE/NULLIF(COUNT(*),0)'
    elif op=='distinct': expr=f'COUNT(DISTINCT {x})'
    elif op=='duplicates': expr=f'COUNT({x})-COUNT(DISTINCT {x})'
    elif op in ('q1','q3','iqr'):
        lo=f'QUANTILE_CONT({x}, 0.25)'; hi=f'QUANTILE_CONT({x}, 0.75)'
        expr={'q1':lo,'q3':hi,'iqr':hi+'-'+lo}[op]
    elif op=='range': expr=f'MAX({x})-MIN({x})'
    elif op in ('zeros','negative','positive'):
        token={'zeros':'=','negative':'<','positive':'>'}[op]
        expr=f'COUNT(*) FILTER (WHERE {x}{token}0)'
    elif op in ('mode','value_counts'):
        ranked=f'SELECT {x} AS value, COUNT(*) AS count FROM source_data WHERE {x} IS NOT NULL GROUP BY 1'
        if op=='mode':
            return f'SELECT value FROM ({ranked}) AS ranked QUALIFY DENSE_RANK() OVER (ORDER BY count DESC)=1 ORDER BY value LIMIT 10000'
        return ranked+' ORDER BY count DESC,value LIMIT 10000'
    elif op in ('top','bottom'):
        return f"SELECT {x} AS value FROM source_data WHERE {x} IS NOT NULL ORDER BY 1 {'DESC' if op=='top' else 'ASC'} LIMIT 5"
    else: raise ValueError('Unknown operation')
    return f'SELECT {expr} AS value FROM source_data'

def ask_sql(path, question, *, max_results=None):
    # No user SQL reaches DuckDB. External access/extensions are disabled too.
    if re.search(r'\b(?:where|filtered|excluding|except|versus|vs)\b',question,re.I):
        raise ValueError('Filtered or comparative query not supported')
    with duckdb.connect(str(path),read_only=True,config={'threads':1,'memory_limit':'512MB',
                        'enable_external_access':False,'autoinstall_known_extensions':False,
                        'autoload_known_extensions':False}) as db:
        columns=[x[0] for x in db.execute('DESCRIBE source_data').fetchall()]
        plan=parse(question,columns)
        sql=compile_plan(plan,columns)
        if max_results is not None:
            if type(max_results) is not int or not 1<=max_results<=10000:
                raise ValueError('Invalid result limit')
            result=db.execute(f'SELECT * FROM ({sql}) AS bounded LIMIT {max_results+1}')
        else:
            result=db.execute(sql)
        names=[c[0] for c in result.description]
        rows=result.fetchall()
        evidence={'plan':plan,'sql':sql,'columns':names,'rows':rows}
        if max_results is not None:
            evidence.update(rows=rows[:max_results],truncated=len(rows)>max_results)
        return evidence
