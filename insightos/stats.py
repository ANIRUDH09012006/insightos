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
        mask=np.isfinite(x)&np.isfinite(y)
        arrays=[x[mask], y[mask]]
    elif name == 'chi_square_independence':
        arrays=[np.asarray(samples[0])]
        if len(samples)!=1 or arrays[0].ndim!=2 or (arrays[0]<0).any() or not np.isfinite(arrays[0]).all():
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
