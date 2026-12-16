from __future__ import annotations
import argparse,json
from pathlib import Path
from .ingest import ingest_csv
from .schema import infer_schema
from .quality import profile
def main():
    p=argparse.ArgumentParser(); p.add_argument('input',type=Path); p.add_argument('--out',type=Path,default=Path('outputs/runs/fixture')); a=p.parse_args(); df,meta=ingest_csv(a.input); a.out.mkdir(parents=True,exist_ok=True); payload={**meta,'schema':infer_schema(df),'quality':profile(df)}; (a.out/'manifest.json').write_text(json.dumps(payload,indent=2)); print(payload)
if __name__=='__main__': main()
