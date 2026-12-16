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
