"""Reproducible CPU workload; no services, downloaded data, or remote inference."""
import argparse,json,platform,resource,subprocess,sys,tempfile,time
from pathlib import Path
import duckdb
import numpy as np
import pandas as pd
import scipy
import sklearn
from insightos.operations import OPERATIONS,execute
from insightos.charts import CHARTS
from insightos.ml import ALGORITHMS
from insightos.stats import TESTS

def benchmark(rows):
    with tempfile.TemporaryDirectory(prefix='insightos_bench_') as temp:
        temp=Path(temp); path=temp/'synthetic.csv'; started=time.perf_counter()
        with duckdb.connect() as con:
            con.execute(f"""COPY (SELECT i AS transaction_id, 10.0+((i*197)%10000)/100.0 AS sales,
                3.0+((i*97)%7000)/100.0 AS cost, (i % 23)+1 AS units,
                CASE WHEN i%17=0 THEN NULL ELSE (i % 113)-37 END AS profit,
                ('region_' || i%8) AS region, ('category_' || i%12) AS category,
                DATE '2025-01-01' + (i%365)::INTEGER AS sale_date
                FROM range({rows}) t(i)) TO '{path.as_posix()}' (FORMAT CSV, HEADER TRUE)""")
        gen_s=time.perf_counter()-started
        command=[sys.executable,'-m','insightos.cli',str(path),'--out',str(temp/'out'),'--duckdb',
                 '--ask','How many rows?','--ask','What is the total sales by region?']
        started=time.perf_counter()
        subprocess.run(command,check=True,capture_output=True,text=True)
        wall_s=time.perf_counter()-started
        peak_mib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss/1024
        payload=json.loads((temp/'out'/'manifest.json').read_text())
        with duckdb.connect(str(temp/'out'/'source.duckdb'),read_only=True) as con:
            expected=con.execute('SELECT region, sum(sales) FROM source_data GROUP BY region').fetchall()
            count,missing=con.execute('SELECT count(*),count(*)-count(profit) FROM source_data').fetchone()
        assert payload['rows']==payload['duckdb_rows']==payload['answers'][0]['result']==count==rows
        got={record['key']:record['value'] for record in payload['answers'][1]['result']}
        assert set(got)=={k for k,_ in expected}
        assert all(np.isclose(got[k],v,rtol=1e-10) for k,v in expected)
        df=pd.read_csv(path)
        started=time.perf_counter()
        for op in sorted(OPERATIONS):
            execute(df,op,'profit','region')
        operations_s=time.perf_counter()-started
        return {'synthetic_rows':rows,'data_columns_excluding_row_id':8,'source_csv_bytes':path.stat().st_size,
            'source_sha256':payload['sha256'],'synthetic_generation_seconds_excluded':gen_s,
            'cli_ingest_profile_duckdb_two_queries_seconds':wall_s,
            'cli_peak_process_rss_mib':peak_mib,
            'full_memory_workload':{'operations_executed':len(OPERATIONS),'seconds_excludes_csv_read':operations_s},
            'independent_duckdb_crosscheck':{'rows':count,'missing_profit':missing,'sales_group_totals_matched':len(got)},
            'registered_capabilities':{'analytical_operations':len(OPERATIONS),'ml_algorithms':len(ALGORITHMS),
                'statistical_tests':len(TESTS),'chart_renderers':len(CHARTS)}}

def main():
    p=argparse.ArgumentParser(); p.add_argument('--rows',type=int,default=1_000_000)
    p.add_argument('--out',type=Path,default=Path('metrics.json')); a=p.parse_args()
    if not 1<=a.rows<=1_000_000: p.error('rows must be in [1, 1,000,000]')
    output=benchmark(a.rows)
    output['environment']={'platform':platform.platform(),'python':platform.python_version(),
       'pandas':pd.__version__,'scipy':scipy.__version__,'sklearn':sklearn.__version__,'duckdb':duckdb.__version__}
    a.out.write_text(json.dumps(output,indent=2)+'\n')
    print(a.out.read_text())
if __name__=='__main__': main()
