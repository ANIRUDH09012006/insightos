"""Schema-constrained deterministic NLQ. Plans invoke allowlisted pandas operations only."""
from __future__ import annotations
import re

_INTENTS = (
    ('missing_rate',r'\b(?:missing|null|blank)\s+(?:rate|percentage|percent|fraction|proportion)\b|\b(?:share|fraction|percentage|percent|proportion|rate)\b.{0,30}\b(?:missing|null|blank)\b'),
    ('nonmissing',r'\b(?:non[ -]?(?:null|missing|blank)|present|populated|filled|available|not missing)\b'),
    ('missing',r'\b(?:missing|nulls?|blanks?|empty|incomplete)\b'),
    ('distinct',r'\b(?:distinct|unique|different)\b'),
    ('duplicates',r'\b(?:duplicates?|repeated|repeat values)\b'),
    ('value_counts',r'\b(?:value counts?|frequenc(?:y|ies)|breakdown|distribution)\b'),
    ('std',r'\b(?:standard deviation|std(?:dev)?|stdev)\b'),
    ('variance',r'\bvariance\b'),
    ('iqr',r'\b(?:iqr|interquartile range)\b'),
    ('q1',r'\b(?:q1|first quartile|lower quartile|25th percentile)\b'),
    ('q3',r'\b(?:q3|third quartile|upper quartile|75th percentile)\b'),
    ('range',r'\b(?:range|spread from min to max|max minus min|difference between (?:the )?(?:max(?:imum)? and min(?:imum)?|highest and lowest))\b'),
    ('skew',r'\b(?:skew|skewness|asymmetry)\b'),
    ('kurtosis',r'\b(?:kurtosis|tailedness)\b'),
    ('zeros',r'\b(?:zeros?|equal to 0)\b'),
    ('negative',r'\b(?:negative|below (?:zero|0)|less than 0)\b'),
    ('positive',r'\b(?:positive|above (?:zero|0)|greater than 0)\b'),
    ('mode',r'\b(?:mode|most (?:frequent|common))\b'),
    ('top',r'\b(?:top (?:five|5)|(?:five|5) (?:highest|largest|biggest))\b'),
    ('bottom',r'\b(?:bottom (?:five|5)|(?:five|5) (?:lowest|smallest))\b'),
    ('median',r'\b(?:median|middle(?: value)?)\b'),
    ('mean',r'\b(?:mean|average|avg)\b'),
    ('min',r'\b(?:min(?:imum)?|lowest|smallest|least)\b'),
    ('max',r'\b(?:max(?:imum)?|highest|largest|biggest|greatest)\b'),
    ('sum',r'\b(?:sum|add up|aggregate|total|combined)\b'),
)
_ROW_COUNT = r'\b(?:row|record|observations?|entries)\s+count\b|\b(?:count|number|how many|total)\b.{0,18}\b(?:rows?|records?|observations?|entries)\b|\b(?:size of (?:the )?dataset|dataset size)\b'
_GROUP = r'\b(?:group(?:ed)? by|broken down by|breakdown by|by|for each|in each|across each|each)\b'
_REJECT = r'\b(?:select .* from|insert into|drop (?:table|schema)|delete|truncate|update .* set|ignore .*instructions|override|system prompt|sql|password|predict|forecast|join tables)\b'
_MULTI = r'\b(?:and also|along with|as well as|together with)\b'
_SYNONYMS = {
    'sales': {'sales', 'revenue', 'turnover'},
    'cost': {'cost', 'expense', 'expenses', 'spend'},
    'units': {'units', 'quantity', 'quantities', 'volume'},
    'region': {'region', 'territory', 'area'},
}


def _column_terms(column: str) -> set[str]:
    """Return the exact column spelling plus conservative schema synonyms."""
    normalized = re.sub(r'[\s_-]+', ' ', column.casefold()).strip()
    for terms in _SYNONYMS.values():
        if normalized in terms:
            return terms
    return {normalized}

def _match_names(question, columns):
    matches=[]
    for c in columns:
        terms = []
        for term in _column_terms(c):
            terms.append(r'[\s_-]+'.join(re.escape(part) for part in term.split() if part))
        pattern = r'(?<!\w)(?:' + '|'.join(terms) + r')(?!\w)'
        if c.strip() and re.search(pattern,question):
            matches.append(c)
    return matches

def parse(question:str, columns:list[str])->dict:
    q=' '.join(question.casefold().split())
    if re.search(_REJECT,q) or re.search(_MULTI,q) or ';' in q or not q:
        raise ValueError('Unsupported or ambiguous question')
    grouping=re.search(_GROUP,q)
    cols=_match_names(q,columns)
    intent=next((name for name, pattern in _INTENTS if re.search(pattern,q)),None)
    if grouping:
        groups=_match_names(q[grouping.end():],columns)
        values=[c for c in cols if c not in groups]
        if len(groups)!=1:
            raise ValueError('Specify exactly one group column')
        if re.search(_ROW_COUNT,q) and not values:
            return {'intent':'group_count','column_id':None,'group_id':groups[0]}
        if len(values)==1 and intent in {'sum','mean','median','min','max'}:
            return {'intent':'group_'+intent,'column_id':values[0],'group_id':groups[0]}
        raise ValueError('Unsupported grouped operation')
    if re.search(_ROW_COUNT,q) and not cols and intent in {None,'sum'}:
        return {'intent':'count','column_id':None}
    if len(cols)!=1 or intent is None:
        raise ValueError('Specify one supported operation and its named column')
    # Do not answer only half of compound or filtered queries.
    if re.search(r'\b(?:where|filtered|excluding|except|between dates|compared with|vs\b|versus)\b',q):
        raise ValueError('Filters and comparisons are not supported')
    if re.search(r'\b(?:mean|average|median|minimum|maximum|sum)\s+and\s+(?:mean|average|median|minimum|maximum|sum)\b',q):
        raise ValueError('Only one measure is supported')
    return {'intent':intent,'column_id':cols[0]}
