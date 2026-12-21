from __future__ import annotations
import numpy as np
from scipy import stats
def pearson(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); mask=np.isfinite(x)&np.isfinite(y)
    if mask.sum()<3 or np.std(x[mask])==0 or np.std(y[mask])==0: return {'statistic':None,'p_value':None,'n':int(mask.sum())}
    r,p=stats.pearsonr(x[mask],y[mask]); return {'statistic':float(r),'p_value':float(p),'n':int(mask.sum())}
def welch_t(a,b):
    a=np.asarray(a,float); b=np.asarray(b,float); a=a[np.isfinite(a)]; b=b[np.isfinite(b)]
    if len(a)<2 or len(b)<2:return {'statistic':None,'p_value':None,'n1':len(a),'n2':len(b)}
    t,p=stats.ttest_ind(a,b,equal_var=False); return {'statistic':float(t),'p_value':float(p),'n1':len(a),'n2':len(b)}

TESTS = {
    'pearson':stats.pearsonr, 'welch_t':lambda a,b:stats.ttest_ind(a,b,equal_var=False),
    'spearman':stats.spearmanr, 'kendall':stats.kendalltau, 'mann_whitney_u':stats.mannwhitneyu,
    'kruskal':stats.kruskal, 'oneway_anova':stats.f_oneway, 'levene':stats.levene,
    'shapiro':stats.shapiro, 'ks_2samp':stats.ks_2samp,
    'chi_square_independence':stats.chi2_contingency,
}

def run_test(name, *samples):
    if name not in TESTS:
        raise ValueError('Unknown statistical test')
    if name in {'pearson','spearman','kendall'}:
        if len(samples) != 2:
            raise ValueError('Paired correlation requires exactly two arrays')
        x,y=(np.asarray(s,dtype=float) for s in samples)
        if x.ndim != 1 or x.shape != y.shape:
            raise ValueError('Correlation samples must be aligned one-dimensional arrays')
        mask=np.isfinite(x)&np.isfinite(y)
        arrays=[x[mask], y[mask]]
    elif name == 'chi_square_independence':
        if len(samples) != 1:
            raise ValueError('Expected exactly one contingency table')
        arrays=[np.asarray(samples[0])]
        if arrays[0].ndim!=2 or (arrays[0]<0).any() or not np.isfinite(arrays[0]).all():
            raise ValueError('Expected a finite nonnegative contingency table')
    else:
        arrays=[]
        for sample in samples:
            arr=np.asarray(sample,dtype=float)
            arrays.append(arr[np.isfinite(arr)])
    if name == 'shapiro' and len(arrays[0])>5000:
        raise ValueError('Limit Shapiro-Wilk to at most 5000 observations')
    result=TESTS[name](*arrays)
    statistic,p_value=float(result[0]),float(result[1])
    if not np.isfinite(statistic) or not np.isfinite(p_value):
        raise ValueError('Result undefined for the supplied samples')
    return {'statistic':statistic,'p_value':p_value}


def holm_adjust(p_values):
    """Adjust a predefined family of p-values in the caller's order."""
    p = np.asarray(p_values, dtype=float)
    if p.ndim != 1 or not np.isfinite(p).all() or ((p < 0) | (p > 1)).any():
        raise ValueError('Expected finite p-values between zero and one')
    order = np.argsort(p, kind='stable')
    corrected = np.empty_like(p)
    corrected[order] = np.minimum(1, np.maximum.accumulate((len(p) - np.arange(len(p))) * p[order]))
    return corrected.tolist()


def describe_test(name, *samples):
    """Attach diagnostics for the three tests suggested by the workflow."""
    result = run_test(name, *samples)
    if name == 'spearman':
        x, y = (np.asarray(sample, dtype=float) for sample in samples)
        pairs = int((np.isfinite(x) & np.isfinite(y)).sum())
        result.update(sample_sizes={'pairs': pairs}, excluded_rows=len(x) - pairs,
                      effect={'name': 'Spearman rho', 'value': result['statistic']},
                      assumptions=['Aligned pairs', 'Independent observations', 'Rank association'])
        if pairs <= 500:
            result['diagnostic'] = 'Asymptotic p-value. Consider a permutation test for small samples.'
    elif name == 'welch_t':
        raw = [np.asarray(sample, dtype=float) for sample in samples]
        a, b = (values[np.isfinite(values)] for values in raw)
        diff = stats.ttest_ind(a, b, equal_var=False)
        interval = diff.confidence_interval(confidence_level=.95)
        result.update(sample_sizes={'first': len(a), 'second': len(b)},
                      excluded_samples=[len(raw[0]) - len(a), len(raw[1]) - len(b)],
                      effect={'name': 'Mean difference', 'value': float(a.mean() - b.mean()),
                              'interval_95': [float(interval.low), float(interval.high)]},
                      assumptions=['Independent groups and observations', 'Numeric measurement',
                                   'Approximate normality or adequate sample sizes'])
    elif name == 'chi_square_independence':
        table = np.asarray(samples[0])
        chi2, _, _, expected = stats.chi2_contingency(table, correction=False)
        count = int(table.sum())
        df = min(table.shape) - 1
        result.update(sample_sizes={'observations': count, 'cells': table.size},
                      effect={'name': "Cramér's V", 'value': float(np.sqrt(chi2 / (count * df)))
                              if df > 0 and count else None},
                      assumptions=['Independent counts in mutually exclusive categories'],
                      expected_cells_below_five=int((expected < 5).sum()))
    return result
