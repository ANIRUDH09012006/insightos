from __future__ import annotations
from pathlib import Path
import hashlib,re,sqlite3
import pandas as pd

MAX_BYTES=250*1024**2

def ingest(path:Path,max_rows:int=1_000_000,table:str|None=None)->tuple[pd.DataFrame,dict]:
    path=Path(path)
    if path.stat().st_size>MAX_BYTES: raise ValueError('Input exceeds 250 MiB limit')
    if not 1<=max_rows<=1_000_000: raise ValueError('max_rows must be in 1..1,000,000')
    suffix=path.suffix.lower()
    if suffix=='.csv': df=pd.read_csv(path,nrows=max_rows)
    elif suffix=='.xlsx': df=pd.read_excel(path,nrows=max_rows)
    elif suffix in {'.sqlite','.sqlite3','.db'}:
        if not table or not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*',table):
            raise ValueError('SQLite requires a plain table identifier')
        with sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True) as connection:
            df=pd.read_sql_query(f'SELECT * FROM "{table}" LIMIT ?',connection,params=(max_rows,))
    else: raise ValueError('Expected CSV, XLSX or SQLite')
    if '_row_id' in df: raise ValueError('Input uses reserved _row_id column')
    df.insert(0,'_row_id',range(len(df)))
    with path.open('rb') as f: sha256=hashlib.file_digest(f,'sha256').hexdigest()
    return df,{'sha256':sha256,'rows':len(df),'source':path.name}

def ingest_csv(path:Path,max_rows:int=1_000_000)->tuple[pd.DataFrame,dict]:
    return ingest(path,max_rows)

def persist_duckdb(df,path):
    import duckdb
    with duckdb.connect(str(path)) as con:
        con.register('input_frame',df)
        con.execute('CREATE OR REPLACE TABLE source_data AS SELECT * FROM input_frame')
        return con.execute('SELECT count(*) FROM source_data').fetchone()[0]
