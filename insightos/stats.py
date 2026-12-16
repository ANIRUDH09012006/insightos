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
