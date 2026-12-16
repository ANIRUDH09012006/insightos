from __future__ import annotations
import pandas as pd
def missing_findings(df:pd.DataFrame,threshold:float=.1)->list[dict]:
    out=[]
    for c,r in df.isna().mean().items():
        if r>=threshold: out.append({'kind':'missingness','columns':[str(c)],'value':float(r),'support':int(len(df)),'text':f'investigate missingness in {c}'})
    return out[:10]
