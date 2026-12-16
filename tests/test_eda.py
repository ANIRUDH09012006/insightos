import pandas as pd
from insightos.eda import grouped_mean,numeric_summary
from insightos.patterns import missing_findings
from insightos.charts import validate_chart
def test_eda_patterns_charts():
    df=pd.DataFrame({'region':['a','a','b'],'sales':[1,3,None]})
    assert len(numeric_summary(df))==1 and grouped_mean(df,'region','sales').shape[0]==1
    assert missing_findings(df)[0]['columns']==['sales']
    assert validate_chart({'kind':'bar','x_id':'region','y_id':'sales'},{'region','sales'})['kind']=='bar'
