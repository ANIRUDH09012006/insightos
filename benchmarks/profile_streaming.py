import argparse
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from statistics import median

import duckdb
from insightos.workflow import lazy_profile

try:
    import resource
except ImportError:
    resource = None


def profile(row_count, repetitions):
    if not 1 <= row_count <= 5_000_000 or repetitions < 1:
        raise ValueError('Expected up to five million rows and at least one run')
    times = []
    with TemporaryDirectory() as directory:
        path = Path(directory) / 'fixture.parquet'
        with duckdb.connect(config={'threads': 1}) as db:
            db.execute("""COPY (
                SELECT i AS row_id, i%13 AS units,
                    CASE WHEN i%11=0 THEN NULL ELSE i*0.5 END AS sales
                FROM range(?) t(i)
            ) TO ? (FORMAT PARQUET)""", [row_count, str(path)])
        for index in range(repetitions + 1):
            started = perf_counter()
            result = lazy_profile(path, max_rows=row_count)
            wall = perf_counter() - started
            assert result == {'rows': row_count, 'row_id_nulls': 0, 'units_nulls': 0,
                              'sales_nulls': (row_count + 10) // 11}
            if index:
                times.append(wall)
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss if resource else None
        return dict(**result, wall_seconds=median(times), individual_seconds=times,
                    peak_process_rss_mib=peak / (1048576 if sys.platform == 'darwin' else 1024)
                    if peak is not None else None,
                    parquet_bytes=path.stat().st_size,
                    rss_scope='whole benchmark process including synthetic Parquet generation')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--rows', type=int, default=1_000_000)
    parser.add_argument('--repetitions', type=int, default=5)
    parser.add_argument('--out', type=Path, default=Path('benchmarks/polars_profile_run.json'))
    args = parser.parse_args()
    result = profile(args.rows, args.repetitions)
    args.out.write_text(json.dumps(result, indent=2) + '\n')
    print(result)
