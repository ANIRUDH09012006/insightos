from __future__ import annotations
import pandas as pd
def infer_schema(df:pd.DataFrame)->list[dict]:
    out=[]; seen={}
    for i,c in enumerate(df.columns):
        base=str(c); seen[base]=seen.get(base,0)+1; display=base if seen[base]==1 else f'{base} ({seen[base]})'; s=df[c]
        typ='numeric' if pd.api.types.is_numeric_dtype(s) else 'categorical' if s.nunique(dropna=True)<=50 else 'text'
        out.append({'id':f'c{i:03d}','original_name':base,'display_name':display,'logical_type':typ,'nullable':bool(s.isna().any())})
    return out
