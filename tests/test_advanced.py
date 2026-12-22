import duckdb
import pandas as pd
import pytest
from fastapi.testclient import TestClient
from insightos.advanced import ask_sql,compile_plan,load_frame
from insightos.service import make_app

@pytest.fixture
def database(tmp_path):
    path=tmp_path/'test.duckdb'
    with duckdb.connect(str(path)) as c:
        c.execute("CREATE TABLE source_data AS SELECT * FROM (VALUES (1, 'a'),(3,'a'),(5,'b'),(NULL,'b')) t(sales,region)")
    return path

@pytest.mark.parametrize('suffix',['json','jsonl','parquet'])
def test_formats(tmp_path,suffix):
    p=tmp_path/f'input.{suffix}'; df=pd.DataFrame({'sales':[1,3,5,7]})
    if suffix=='parquet':
        with duckdb.connect() as c:
                c.register('frame',df)
                # DuckDB 1.1.3 does not allow parameters in COPY's target
                # clause; escape the temporary test path as a SQL literal.
                target = str(p).replace("'", "''")
                c.execute(f"COPY frame TO '{target}' (FORMAT PARQUET)")
    else: df.to_json(p,orient='records',lines=suffix=='jsonl')
    assert load_frame(p,maximum=2).sales.tolist()==[1,3]

def test_read_only_sql(database):
    assert ask_sql(database,'How many rows?')['rows']==[(4,)]
    assert ask_sql(database,'Average sales by region')['rows']==[('a',2.0),('b',5.0)]
    assert ask_sql(database,'Missing sales')['rows']==[(1,)]
    assert ask_sql(database,'Upper quartile for sales?')['rows']==[(4.0,)]
    for q in ['how many rows; drop table source_data','total sales by region where cost=1','SELECT * FROM read_csv("/etc/passwd")']:
        with pytest.raises(ValueError): ask_sql(database,q)
    with pytest.raises(ValueError): compile_plan({'intent':'drop','column_id':'sales'},['sales'])
    assert ask_sql(database,'How many rows?')['rows']==[(4,)]

def test_api(database):
    api=TestClient(make_app(database))
    assert api.get('/health').json()=={'ready':True}
    assert api.post('/query',json={'question':'What is the total sales?'}).json()['rows']==[[9]]
    assert api.post('/query',json={'question':'DROP TABLE source_data'}).status_code==422

def test_batch_pipeline(tmp_path):
    from insightos.workflow import append_batch,lazy_profile
    file=tmp_path/'source.csv'
    pd.DataFrame({'sales':[1,None,3]}).to_csv(file,index=False)
    assert lazy_profile(file)=={'rows':3,'sales_nulls':1}
    with pytest.raises(ValueError, match='row profiling limit'):
        lazy_profile(file, max_rows=2)
    path=tmp_path/'warehouse.duckdb'
    assert append_batch(path,file)=={'appended':3,'duplicate_batch':False}
    assert append_batch(path,file)=={'appended':0,'duplicate_batch':True}
    assert ask_sql(path,'How many rows?')['rows']==[(3,)]

def test_ml_stat_workflow():
    import numpy as np
    from insightos.workflow import select_model,statistical_insight,unsupervised
    a=np.arange(100); f=pd.DataFrame({'a':a,'b':(a%11)*a,'value':2*a+5,'class':a%2})
    assert sum(select_model(f.drop(columns='class'),'value','regression')['split_rows'])==100
    assert len(select_model(f.drop(columns='value'),'class','classification')['test_permutation_importance'])==2
    assert unsupervised(f)['components']==[100,2]
    assert statistical_insight(f,'a','value')['statistic']==pytest.approx(1)

def test_session_reports(database):
    api=TestClient(make_app(database))
    sid=api.post('/sessions').json()['session_id']
    other=api.post('/sessions').json()['session_id']
    assert api.get('/sessions/bad/report').status_code==404
    path=f'/sessions/{sid}'
    assert api.post(path+'/query',json={'question':'DROP TABLE source_data'}).status_code==422
    assert api.get(path+'/report').json()=={'queries':0,'evidence':[]}
    for _ in range(11):
        assert api.post(path+'/query',json={'question':'How many rows?'}).json()['rows']==[[4]]
    report=api.get(path+'/report').json()
    assert report['queries']==10 and {r['question'] for r in report['evidence']}=={'How many rows?'}
    assert api.get(f'/sessions/{other}/report').json()['queries']==0

def test_session_result_cap(tmp_path):
    db=tmp_path/'many.duckdb'
    with duckdb.connect(str(db)) as c:
        c.execute('CREATE TABLE source_data AS SELECT i AS region, i AS sales FROM range(99) t(i)')
    api=TestClient(make_app(db))
    sid=api.post('/sessions').json()['session_id']
    result=api.post(f'/sessions/{sid}/query',json={'question':'How many rows by region?'}).json()
    assert result['truncated'] and len(result['rows'])==50


def test_explicit_filter_is_applied_before_grouping(tmp_path):
    database = tmp_path/'orders.duckdb'
    with duckdb.connect(str(database)) as con:
        con.execute("""CREATE TABLE source_data AS SELECT * FROM (VALUES
            ('East', 10, 'paid'), ('East', 90, 'unpaid'),
            ('West', 20, 'paid'), ('East', 30, 'paid')
            ) t(region, revenue, status)""")
    with TestClient(make_app(database)) as client:
        session = client.post('/sessions').json()['session_id']
        endpoint = f'/sessions/{session}/query'
        result = client.post(endpoint, json={'question': 'average revenue by region where status = "paid"'})
        assert result.json()['rows'] == [['East', 20], ['West', 20]]
        numeric = client.post(endpoint, json={'question': 'average revenue where revenue <= 20'})
        assert numeric.json()['rows'] == [[15]]
        for question in ['average revenue by region for paid orders',
                         'average revenue where status = "paid" and revenue > 20',
                         'average revenue where missing_column = 3']:
            assert client.post(endpoint, json={'question': question}).status_code == 422


def test_local_route_requires_agreement_with_supported_question(database, monkeypatch):
    import insightos.service as service

    with TestClient(make_app(database)) as client:
        assert client.post('/query', json={'question': 'How many rows?', 'planner': 'local'}).status_code == 503

    def agree(question, columns, model):
        assert 'sales' in columns and model == 'fixture'
        return {'intent': 'count', 'column_id': None, 'group_id': None}

    monkeypatch.setattr(service, 'analytics_plan', agree)
    with TestClient(make_app(database, local_model='fixture')) as client:
        sid = client.post('/sessions').json()['session_id']
        result = client.post(f'/sessions/{sid}/query', json={'question': 'How many rows?', 'planner': 'local'})
        assert result.json()['rows'] == [[4]]
        assert result.json()['planner'] == 'local_ollama'
        wrong = client.post('/query', json={'question': 'Missing sales', 'planner': 'local'})
        assert wrong.status_code == 422


def test_cleaning_preview_is_reversible_and_counts_changed_cells(tmp_path):
    from insightos.clean import preview_recipe
    source = pd.DataFrame({'region':[' East ', 'East', None], 'sales':[10,20,30]})
    summary, cleaned = preview_recipe(source, {'trim_strings':['region'], 'drop_columns':['sales']})
    assert source.region.iloc[0] == ' East '
    assert cleaned.region.tolist()[:2] == ['East','East']
    assert summary['rules'] == [
        {'rule':'drop_column','column':'sales','changed_cells':3},
        {'rule':'trim_strings','column':'region','changed_cells':1}]
    database = tmp_path/'preview.duckdb'
    with duckdb.connect(str(database)) as db:
        db.register('source', source)
        db.execute('CREATE TABLE source_data AS SELECT * FROM source')
    with TestClient(make_app(database)) as client:
        result = client.post('/cleaning/preview', json={'trim_strings':['region']})
        assert result.status_code == 200
        assert result.json()['rules'][0]['changed_cells'] == 1
        assert result.json()['applied'] is False
        assert client.post('/cleaning/preview', json={'trim_strings':['wrong']}).status_code == 422
        assert client.post('/cleaning/preview', json={'delete_rows':True}).status_code == 422
    with duckdb.connect(str(database), read_only=True) as db:
        assert db.execute('SELECT region FROM source_data LIMIT 1').fetchone()[0] == ' East '


def test_cleaning_preview_labels_bounded_sample(tmp_path):
    database = tmp_path/'large.duckdb'
    with duckdb.connect(str(database)) as db:
        db.execute("CREATE TABLE source_data AS SELECT ' x '::VARCHAR AS region FROM range(10001)")
    with TestClient(make_app(database)) as client:
        result = client.post('/cleaning/preview', json={'trim_strings':['region']})
    assert result.status_code == 200
    assert result.json()['rows'] == 10000
    assert result.json()['total_rows'] == 10001
    assert result.json()['sampled'] is True
    assert result.json()['rules'][0]['changed_cells'] == 10000
