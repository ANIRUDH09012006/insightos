from __future__ import annotations
import pandas as pd

def profile(df:pd.DataFrame)->dict:
    source=df.drop(columns=['_row_id'],errors='ignore')
    return {'rows':len(df),'columns':len(df.columns),
            'missing':{str(c):int(v) for c,v in df.isna().sum().items()},
            'duplicates':int(source.duplicated().sum())}
