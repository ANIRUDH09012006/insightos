import json,resource,time,tempfile
from pathlib import Path
import duckdb
from insightos.workflow import lazy_profile

with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'fixture.parquet'
    with duckdb.connect(config={'threads':1}) as c:
        c.execute(f"COPY (SELECT i AS row_id, i%13 AS units, CASE WHEN i%11=0 THEN NULL ELSE i*0.5 END AS sales FROM range(1000000) t(i)) TO '{p}' (FORMAT PARQUET)")
    a=time.perf_counter()
    result=lazy_profile(p)
    elapsed=time.perf_counter()-a
    assert result=={'rows':1000000,'row_id_nulls':0,'units_nulls':0,'sales_nulls':90910}
    result.update(wall_seconds=elapsed, peak_process_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,
        parquet_bytes=p.stat().st_size, rss_scope='whole benchmark process including synthetic Parquet generation')
    Path('benchmarks/polars_profile_run.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)
