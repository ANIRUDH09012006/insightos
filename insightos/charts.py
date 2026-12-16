from __future__ import annotations
def validate_chart(spec:dict,columns:set[str])->dict:
    allowed={'histogram','bar','line','scatter','heatmap'}
    if spec.get('kind') not in allowed: raise ValueError('unsupported chart kind')
    for key in ('x_id','y_id'):
        if spec.get(key) is not None and spec[key] not in columns: raise ValueError('unknown chart column')
    return spec
