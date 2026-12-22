import pandas as pd
from insightos.schema import infer_schema
from insightos.quality import profile
from insightos.clean import apply_recipe
from insightos.nlq import parse
def test_core_fixture():
    df=pd.DataFrame({'sales':[1,2,None],'region':[' A ','B','B']})
    assert profile(df)['rows']==3 and infer_schema(df)[0]['id']=='c000'
    assert apply_recipe(df,{'trim_strings':['region']}).region.iloc[0]=='A'
    assert parse('how many rows',list(df.columns))['intent']=='count'


def test_per_observation_is_not_grouping():
    columns = ['units', 'region']
    assert parse('Find the average number of units per observation.', columns) == {
        'intent': 'mean', 'column_id': 'units'}
    assert parse('How many observations does each region have?', columns) == {
        'intent': 'group_count', 'column_id': None, 'group_id': 'region'}


def test_conservative_schema_synonyms_resolve_to_actual_columns():
    columns = ['sales', 'cost', 'region']
    assert parse('What is the average revenue?', columns) == {
        'intent': 'mean', 'column_id': 'sales'}
    assert parse('How many records are in each territory?', columns) == {
        'intent': 'group_count', 'column_id': None, 'group_id': 'region'}
