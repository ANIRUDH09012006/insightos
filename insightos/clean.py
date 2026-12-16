from __future__ import annotations
import pandas as pd
def apply_recipe(df:pd.DataFrame,recipe:dict)->pd.DataFrame:
    out=df.copy()
    for c in recipe.get('drop_columns',[]):
        if c not in out: raise ValueError(f'unknown column: {c}')
        out=out.drop(columns=[c])
    for c in recipe.get('trim_strings',[]):
        if c in out: out[c]=out[c].map(lambda x:x.strip() if isinstance(x,str) else x)
    return out
