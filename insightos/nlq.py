from __future__ import annotations
import re
def parse(question:str,columns:list[str])->dict:
    q=question.casefold()
    if re.search(r'\bhow many rows?\b|\brow count\b',q): return {'intent':'count','column_id':None}
    for c in columns:
        if c.casefold() in q and ('missing' in q or 'null' in q): return {'intent':'missing','column_id':c}
    raise ValueError('Unsupported or ambiguous question; use row count or missing values in a named column')
