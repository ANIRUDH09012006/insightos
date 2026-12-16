# InsightOS | Python, pandas, DuckDB, SciPy, scikit-learn, Matplotlib, SQLite

- Profiled and persisted **1,000,000 synthetic records in 2.56 s** at **303.11 MiB peak RSS** using pandas and DuckDB.
- Executed **32 analytics operations in 0.77 s** on one million in-memory rows, cross-checking **8/8** regional sales totals against SQL.
- Achieved **68/100 exact NLQ evaluations**, including **10/10 unsupported-query refusals**, through schema-constrained intent and column selection.
- Verified **10 ML algorithms, 11 statistical tests and 15 chart types** with held-out fixture inference, validity checks and PNG render tests.

The timings describe single CPU runs on a synthetic data fixture; the NLQ metric evaluates exact query plans on an independently authored fixed test set, not answer accuracy. See [validation report](VALIDATION_REPORT.md).

## Optional advanced replacement

- Compiled plain-English questions into read-only DuckDB queries through FastAPI, matching pandas on **15/30** supported independent cases and rejecting **6/6** unsupported cases.
