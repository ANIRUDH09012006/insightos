"""Run a separate, fixed regression fixture for explicit filters and refusals."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
from fastapi.testclient import TestClient

from insightos.service import make_app

CASES = [
    ('How many rows where channel = "direct"?', [[3]]),
    ('Average revenue by region where channel = "direct"', [['North', 10], ['South', 30]]),
    ('How many rows where revenue >= 20?', [[4]]),
    ('Median revenue where shipped = "yes"', [[20]]),
    ('Missing revenue where channel = "direct"', [[1]]),
    ('How many rows where revenue < -100?', [[0]]),
    ('Total revenue by region where channel != "direct"', [['North', 20], ['South', 60]]),
    ('How many rows by region where revenue > 1000?', []),
    ('Upper quartile for revenue?', [[30]]),
    ('Average revenue by region for direct sales', None),
    ('Average revenue where cost > 2', None),
    ('Average revenue where revenue >= 20 and shipped = "yes"', None),
    ('Average revenue where revenue >= 20 or shipped = "yes"', None),
    ('Average revenue only', None),
    ('Forecast revenue by region', None),
]


def evaluate():
    details = []
    with TemporaryDirectory() as directory:
        path = Path(directory) / 'filter-holdout.duckdb'
        with duckdb.connect(str(path)) as db:
            db.execute("""CREATE TABLE source_data AS SELECT * FROM (VALUES
                ('North', 10, 'direct', 'yes'), ('North', 20, 'retail', 'yes'),
                ('North', NULL, 'direct', 'no'), ('South', 30, 'direct', 'yes'),
                ('South', 40, 'retail', 'no'), ('South', 20, 'partner', 'no')
                ) t(region,revenue,channel,shipped)""")
        with TestClient(make_app(path)) as client:
            for question, expected in CASES:
                response = client.post('/query', json={'question': question})
                actual = response.json().get('rows')
                matched = response.status_code == 422 if expected is None else (
                    response.status_code == 200 and expected == actual)
                details.append({'question':question, 'expected':expected, 'actual':actual,
                                'status':response.status_code, 'matched':matched})
    return {'cases':len(details), 'correct':sum(r['matched'] for r in details), 'details':details}


if __name__ == '__main__':
    result = evaluate()
    print(json.dumps(result, indent=2))
    raise SystemExit(result['correct'] != result['cases'])
