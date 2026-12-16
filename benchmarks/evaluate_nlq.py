"""Score exact plans on the separately authored, fixed test set."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import time
from insightos import nlq

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--fixture',type=Path,default=Path('benchmarks/nlq_100_independent.json'))
    p.add_argument('--out',type=Path,default=Path('benchmarks/nlq_results.json'))
    a=p.parse_args()
    cols=['sales','cost','units','profit','region','category','month']
    raw=a.fixture.read_bytes(); cases=json.loads(raw)
    if len(cases)!=100 or len({c['question'] for c in cases})!=len(cases):
        raise ValueError('Expected exactly 100 distinct questions')
    rows=[]; counts=Counter(); started=time.perf_counter()
    for case in cases:
        expected=case['expected']
        try: actual=nlq.parse(case['question'],cols)
        except ValueError: actual={'intent':'unsupported'}
        if expected['intent']!='unsupported':
            expected={'column_id':None,**expected}
        ok=actual==expected
        counts['total']+=ok
        key='unsupported' if expected['intent']=='unsupported' else 'supported'
        counts[key+'_total']+=1; counts[key+'_correct']+=ok
        if actual['intent']=='unsupported' and key=='supported': counts['false_refusals']+=1
        if actual['intent']!='unsupported' and key=='unsupported': counts['false_accepts']+=1
        rows.append({'question':case['question'],'expected':expected,'actual':actual,'exact_match':ok})
    duration=(time.perf_counter()-started)*1000
    result={'parser_sha256':hashlib.sha256(Path(nlq.__file__).read_bytes()).hexdigest(),
        'fixture_sha256':hashlib.sha256(raw).hexdigest(),'cases':len(rows),'correct':counts['total'],
        'plan_exact_match':counts['total']/len(rows),'counts':dict(counts),'wall_ms':duration,'questions':rows}
    a.out.write_text(json.dumps(result,indent=2)+'\n')
    print({k:v for k,v in result.items() if k!='questions'})
if __name__=='__main__': main()
