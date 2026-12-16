from __future__ import annotations
import argparse,json
from pathlib import Path
import pandas as pd
from .ingest import ingest,persist_duckdb
from .operations import execute
from .nlq import parse
from .schema import infer_schema
from .quality import profile

def main():
    p=argparse.ArgumentParser()
    p.add_argument('input',type=Path)
    p.add_argument('--out',type=Path,default=Path('outputs/runs/fixture'))
    p.add_argument('--sqlite-table')
    p.add_argument('--duckdb',action='store_true')
    p.add_argument('--ask',action='append',default=[])
    a=p.parse_args()
    df,meta=ingest(a.input,table=a.sqlite_table)
    a.out.mkdir(parents=True,exist_ok=True)
    payload={**meta,'schema':infer_schema(df),'quality':profile(df)}
    if a.duckdb:
        payload['duckdb_rows']=persist_duckdb(df,a.out/'source.duckdb')
    if a.ask:
        answers=[]
        for question in a.ask:
            try:
                plan=parse(question,list(df.columns))
                value=execute(df,**plan)
                if isinstance(value,pd.Series): value=[{'key':str(k),'value':v} for k,v in value.items()]
                elif hasattr(value,'item'): value=value.item()
                if isinstance(value,float) and not __import__('math').isfinite(value): value=None
                answers.append({'question':question,'plan':plan,'result':value})
            except (ValueError,TypeError) as e:
                answers.append({'question':question,'error':str(e)})
        payload['answers']=answers
    (a.out/'manifest.json').write_text(json.dumps(payload,indent=2,default=str)+'\n')
    print(json.dumps(payload,default=str))
if __name__=='__main__': main()
