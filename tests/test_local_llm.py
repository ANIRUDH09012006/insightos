import json
from insightos.local_llm import query_plan
def test_local_llm_rejects_unavailable_endpoint():
    try: query_plan('rows',[],base_url='http://127.0.0.1:1')
    except Exception: return
    assert False
