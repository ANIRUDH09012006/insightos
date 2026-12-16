from __future__ import annotations
import pandas as pd
def numeric_summary(df:pd.DataFrame)->pd.DataFrame:
    n=df.select_dtypes(include='number'); return n.describe().T.reset_index(names='column')
def grouped_mean(df:pd.DataFrame,group:str,measure:str,min_n:int=2)->pd.DataFrame:
    out=df.groupby(group,dropna=False)[measure].agg(['count','mean','median','std']).reset_index(); return out[out['count']>=min_n].sort_values(['mean',group],ascending=[False,True])
