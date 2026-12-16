"""Matplotlib figures; no display server or network required."""
from __future__ import annotations
from matplotlib.figure import Figure
import pandas as pd
import numpy as np

CHARTS = frozenset(('histogram','bar','line','scatter','heatmap','box','violin','area','pie','donut','hexbin','ecdf','bubble','density','stacked_bar'))
UNIVARIATE = {'histogram','bar','box','violin','pie','donut','ecdf','density'}
def validate_chart(spec:dict,columns:set[str])->dict:
    if spec.get('kind') not in CHARTS: raise ValueError('unsupported chart kind')
    for key in ('x_id','y_id','size_id'):
        if spec.get(key) is not None and spec[key] not in columns: raise ValueError('unknown chart column')
    return spec

def render_chart(df, spec):
    validate_chart(spec,set(df.columns))
    kind=spec['kind']; x=spec.get('x_id'); y=spec.get('y_id')
    if x is None and kind!='heatmap': raise ValueError('chart requires an x column')
    if kind not in UNIVARIATE|{'heatmap'} and y is None: raise ValueError('chart requires a y column')
    fig=Figure(figsize=(6,4)); ax=fig.subplots()
    if kind=='heatmap':
        data=df.select_dtypes('number').corr()
        if not len(data): raise ValueError('heatmap requires numeric columns')
        fig.colorbar(ax.imshow(data,vmin=-1,vmax=1,cmap='coolwarm'))
        ax.set_xticks(range(len(data)),data.columns,rotation=45,ha='right'); ax.set_yticks(range(len(data)),data.columns)
    else:
        names=list(dict.fromkeys(v for v in (x,y,spec.get('size_id')) if v is not None))
        clean=df[names].dropna()
        if clean.empty: raise ValueError('chart requires nonmissing observations')
        if kind in {'bar','pie','donut'}:
            counts=clean[x].value_counts().head(20)
            if kind=='bar': ax.bar(counts.index.astype(str),counts)
            else: ax.pie(counts,labels=counts.index.astype(str),wedgeprops={'width':.45} if kind=='donut' else None)
        elif kind=='stacked_bar':
            pd.crosstab(clean[x],clean[y]).plot.bar(stacked=True,ax=ax)
        elif kind=='histogram': ax.hist(clean[x],bins=25)
        elif kind=='box': ax.boxplot(clean[x])
        elif kind=='violin': ax.violinplot(clean[x])
        elif kind=='ecdf':
            values=np.sort(clean[x].to_numpy()); ax.step(values,np.arange(1,len(values)+1)/len(values),where='post')
        elif kind=='density':
            from scipy.stats import gaussian_kde
            values=clean[x].to_numpy(); xs=np.linspace(values.min(),values.max(),100); ax.plot(xs,gaussian_kde(values)(xs))
        elif kind in {'line','area'}:
            clean=clean.sort_values(x)
            if kind=='line': ax.plot(clean[x],clean[y])
            else: ax.fill_between(clean[x],0,clean[y],alpha=.5)
        elif kind=='hexbin': fig.colorbar(ax.hexbin(clean[x],clean[y],gridsize=20))
        elif kind=='bubble':
            size=spec.get('size_id')
            if size is None: raise ValueError('bubble requires a size column')
            s=clean[size].abs()
            ax.scatter(clean[x],clean[y],s=15+150*s/max(float(s.max()),1e-9),alpha=.55)
        else: ax.scatter(clean[x],clean[y],alpha=.55)
        ax.set_xlabel(x)
        if y is not None: ax.set_ylabel(y)
    ax.set_title(kind.replace('_',' ').title())
    return fig
