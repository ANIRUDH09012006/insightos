from __future__ import annotations
import pandas as pd


def preview_recipe(df: pd.DataFrame, recipe: dict) -> tuple[dict, pd.DataFrame]:
    """Return per-rule changes and a copy; the caller's data is untouched."""
    if set(recipe) - {'drop_columns', 'trim_strings'}:
        raise ValueError('Unknown cleaning rule')
    out=df.copy()
    rules=[]
    for c in recipe.get('drop_columns',[]):
        if c not in out: raise ValueError(f'unknown column: {c}')
        rules.append({'rule':'drop_column','column':c,'changed_cells':int(out[c].notna().sum())})
        out=out.drop(columns=[c])
    for c in recipe.get('trim_strings',[]):
        if c not in out: raise ValueError(f'unknown column: {c}')
        trimmed=out[c].map(lambda x:x.strip() if isinstance(x,str) else x)
        changed=int(sum(isinstance(a,str) and a!=b for a,b in zip(out[c],trimmed)))
        rules.append({'rule':'trim_strings','column':c,'changed_cells':changed})
        out[c]=trimmed
    return {'rows':len(df),'before_columns':list(df.columns),
            'after_columns':list(out.columns),'rules':rules},out


def apply_recipe(df:pd.DataFrame,recipe:dict)->pd.DataFrame:
    return preview_recipe(df,recipe)[1]
