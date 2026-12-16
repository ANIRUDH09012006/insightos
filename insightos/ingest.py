from __future__ import annotations
from pathlib import Path
import hashlib,pandas as pd
def ingest_csv(path:Path,max_rows:int=1_000_000)->tuple[pd.DataFrame,dict]:
    if path.stat().st_size>250*1024*1024: raise ValueError('CSV exceeds 250MB limit')
    df=pd.read_csv(path,nrows=max_rows); df.insert(0,'_row_id',range(len(df))); return df,{'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'rows':len(df),'source':path.name}
