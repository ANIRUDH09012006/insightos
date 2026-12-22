# InsightOS status

- 2026-12-22 Windows verification: fixed Polars 1.x streaming invocation in `insightos/workflow.py`; focused regression tests passed (2/2). Full suite: 93 passed, 1 failed because the existing DuckDB parquet fixture uses a parameterized `COPY ... TO ?` path rejected by DuckDB 1.1.3.

- Implemented: local CSV/XLSX/SQLite intake, schema and missingness/duplicate profiling, DuckDB persistence, allowlisted analytics, machine learning, statistics, visualization and NLQ plan execution.
- Verified: 1 million synthetic rows, 32 operations, 10 algorithms, 11 tests, 15 rendered chart types, and 100 independently specified NLQ questions. See VALIDATION_REPORT.md and machine-readable evidence.
- Not claimed: production-data timing, production ML quality, unrestricted NLQ, a graphical dashboard, or live local-model benchmark. See UPGRADE_BACKLOG.md.
