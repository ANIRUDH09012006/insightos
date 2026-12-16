"""Explicit allowlist of auditable pandas operations, independent of NLQ."""
from __future__ import annotations

NUMERIC = frozenset(('sum','mean','median','min','max','std','variance','q1','q3','iqr','range','skew','kurtosis','zeros','negative','positive'))
COLUMN = NUMERIC | frozenset(('missing','nonmissing','distinct','mode','duplicates','value_counts','top','bottom','missing_rate'))
GROUP = frozenset(('group_count','group_sum','group_mean','group_median','group_min','group_max'))
OPERATIONS = frozenset(('count',)) | COLUMN | GROUP

def execute(df, intent, column_id=None, group_id=None):
    if intent not in OPERATIONS:
        raise ValueError('Unsupported operation')
    if intent == 'count':
        return len(df)
    if intent in GROUP:
        names = {'group_count':'size','group_sum':'sum','group_mean':'mean',
                 'group_median':'median','group_min':'min','group_max':'max'}
        if intent == 'group_count':
            return df.groupby(group_id, dropna=False, observed=True).size()
        groups = df.groupby(group_id, dropna=False, observed=True)[column_id]
        if intent == 'group_sum':
            return groups.sum(min_count=1)
        return groups.agg(names[intent])
    s = df[column_id]
    if intent in NUMERIC and not s.empty and not __import__('pandas').api.types.is_numeric_dtype(s):
        raise ValueError('Operation requires a numeric column')
    funcs = {
        'sum':lambda: s.sum(min_count=1), 'mean':s.mean, 'median':s.median, 'min':s.min, 'max':s.max,
        'std':s.std, 'variance':s.var, 'q1':lambda:s.quantile(.25), 'q3':lambda:s.quantile(.75),
        'iqr':lambda:s.quantile(.75)-s.quantile(.25), 'range':lambda:s.max()-s.min(),
        'skew':s.skew, 'kurtosis':s.kurt, 'zeros':lambda:(s==0).sum(),
        'negative':lambda:(s<0).sum(), 'positive':lambda:(s>0).sum(),
        'missing':lambda:s.isna().sum(),'nonmissing':s.count,'distinct':s.nunique,'mode':s.mode,
        'duplicates':lambda:s.dropna().duplicated().sum(),'value_counts':s.value_counts,
        'top':lambda:s.sort_values(ascending=False).dropna().head(5),
        'bottom':lambda:s.sort_values().dropna().head(5),'missing_rate':lambda:s.isna().mean()
    }
    return funcs[intent]()
