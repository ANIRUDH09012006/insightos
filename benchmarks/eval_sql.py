import hashlib,json,tempfile,time,statistics
from pathlib import Path
import duckdb
import pandas as pd
import numpy as np
from fastapi.testclient import TestClient
from insightos.operations import execute
from insightos.service import make_app

def norm(v):
    if v is None or pd.isna(v): return None
    return v.item() if hasattr(v,'item') else v

def parity(op, reference, rows):
    if op.startswith('group_'):
        out={norm(k):norm(v) for k,v in rows}
        return set(reference.index)==set(out) and all(eq(out[k],v) for k,v in reference.items())
    if op=='value_counts':
        return dict(rows)==reference.to_dict()
    if op in {'top','bottom','mode'}:
        return [r[0] for r in rows]==reference.tolist()
    return len(rows)==1 and eq(rows[0][0],reference)

def eq(x,y):
    x,y=norm(x),norm(y)
    return x==y if x is None or y is None else bool(np.isclose(x,y,rtol=1e-7,atol=1e-7))

raw=Path('benchmarks/nl2sql_holdout36.json').read_bytes()
cases=json.loads(raw); assert len(cases)==len({c['question'] for c in cases})==36
rng=np.random.default_rng(8146); n=5000
frame=pd.DataFrame({'sales':rng.integers(1,250,n),'cost':rng.integers(1,110,n),
    'units':rng.integers(1,17,n),'profit':rng.normal(size=n),'region':rng.choice(['NE','SW','NW'],n),
    'category':rng.choice(['A','B','C','D'],n),'month':rng.integers(1,13,n)})
frame.loc[::19,'profit']=np.nan
with tempfile.TemporaryDirectory() as d:
    path=Path(d)/'test.duckdb'
    with duckdb.connect(str(path)) as c:
        c.register('incoming',frame); c.execute('CREATE TABLE source_data AS SELECT * FROM incoming')
    client=TestClient(make_app(path))
    scores=[]; latencies=[]
    for case in cases:
        expected=case['expected']; op=expected['intent']; wanted={'column_id':None,**expected}
        started=time.perf_counter(); reply=client.post('/query',json={'question':case['question']}); latencies.append(1000*(time.perf_counter()-started))
        actual=reply.json() if reply.status_code==200 else None
        exact=actual is None if op=='unsupported' else bool(actual and actual['plan']==wanted)
        parity_ok=None
        if actual and op!='unsupported':
            ref=execute(frame,**wanted)
            parity_ok=exact and parity(op,ref,actual['rows'])
        scores.append({'question':case['question'],'expected':expected,'http_status':reply.status_code,'exact_plan':exact,'result_parity':parity_ok})
    report={'fixture_sha256':hashlib.sha256(raw).hexdigest(),'parser_sha256':hashlib.sha256(Path('insightos/nlq.py').read_bytes()).hexdigest(),
      'questions':len(cases),'exact_plans_or_correct_refusals':sum(r['exact_plan'] for r in scores),
      'supported_cases':sum(r['expected']['intent']!='unsupported' for r in scores),
      'unsupported_cases':sum(r['expected']['intent']=='unsupported' for r in scores),
      'correct_refusals':sum(r['expected']['intent']=='unsupported' and r['exact_plan'] for r in scores),
      'supported_correct_results':sum(r['result_parity'] is True for r in scores),'fixture_rows':n,
      'in_process_api_latency_ms_median':statistics.median(latencies),'in_process_api_latency_ms_p95':float(np.quantile(latencies,.95)),
      'details':scores}
Path('benchmarks/nl2sql_advanced_run.json').write_text(json.dumps(report,indent=2)+'\n')
print({k:v for k,v in report.items() if k!='details'})
