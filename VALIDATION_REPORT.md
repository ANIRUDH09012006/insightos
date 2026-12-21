# InsightOS validation report

## One-million-row synthetic processing

The benchmark deterministically generates eight source columns and 1,000,000 rows using arithmetic patterns in DuckDB, writes CSV and fingerprints it. Profit is missing every 17th row. The generated CSV has 57,104,639 bytes. The benchmark launches a separate CLI process so startup is included. The process reads the CSV, hashes it, infers schema, profiles missingness/duplicates, persists DuckDB and answers dataset size and total sales per region. Dataset creation and correctness checks are not included in the CLI wall time.

| Measured result | Value |
|---|---:|
| Source rows persisted and cross-checked | 1,000,000 |
| CLI wall time | 2.558 s |
| CLI peak process RSS (Linux high-water mark) | 303.11 MiB |
| Region totals checked against independent DuckDB aggregation | 8/8 |
| Allowlisted operations on already-loaded 1M rows | 32 |
| Wall time of those 32 operations excluding CSV read | 0.770 s |

One Linux CPU run, Python 3.12.16, pandas 2.2.3, DuckDB 1.1.3. The exact Linux release and package versions are in metrics.json. No GPU, external model API or model credits were used. These are synthetic scale and correctness results, not real-business deployment data or production SLAs.

## Independent NLQ exact-plan evaluation

A collaborator was given the schema and public endpoint spec and authored the labeled fixture separately. The parser was hashed before accessing the test set, which was not used to tune the parser. Questions are distinct but intentionally span a fixed schema and a limited operation family, not real user transcripts. Success requires an exact intent and column/group selection; refusing an intentionally unsupported question is scored separately. This is **plan** accuracy, not natural-language answer or execution accuracy.

| Metric | Result |
|---|---:|
| Overall exact plan / correct refusal | 68/100 (68%) |
| Exact plans on supported questions | 58/90 (64.4%) |
| Unsupported questions correctly refused | 10/10 |
| False refusals on supported questions | 26/90 |
| Supported cases with incorrect accepted plans | 6/90 |
| All questions parsed, one run excluding startup | 7.51 ms |

The source and fixture SHA-256 hashes and every result appear in `benchmarks/nlq_results.json`. All parsed intents go through a fixed pandas allowlist; do not interpret the 10/10 refusal result as a security proof. Free-form filters, compound questions, ambiguous synonyms and production-scale user language are not covered.

## Feature integration and unit tests

`79 passed` in the final pytest run. These include 32 exercised pandas analytic operations; 10 scikit-learn estimators fit on training rows and predict/transform held-out fixture rows; 11 SciPy statistical methods return finite statistics and valid p-values on deterministic fixtures; 15 chart types each render a PNG; and 3 input adapters round-trip and persist a common fixture. The algorithms were smoke-tested, not compared against real ML baselines, and their tests do not imply high predictive performance.

```bash
export PYTHONPATH=. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MPLBACKEND=Agg
python -m pytest -q
python benchmarks/benchmark_platform.py
python benchmarks/evaluate_nlq.py
```

## Advanced local metrics (separate from the original baseline)

On a newly, independently authored 36-question NL-to-SQL test using 5,000 synthetic rows, the frozen parser and guarded SQL compiler scored **21/36** exact plans or correct refusals. **15/30** supported questions returned the correct plan and matched a direct pandas calculation. All **6/6** unsupported questions were refused. Every correctly planned supported question matched the pandas oracle. In-process FastAPI request median was **22.58 ms**; p95 was **26.23 ms** (includes opening read-only DuckDB and FastAPI serialization, excludes network). This tests the local rules-based SQL path, not an LLM or a production environment.

The compiler accepts named fields and predefined aggregations only. The API does not accept unrestricted SQL or outside paths. DuckDB read-only mode, disabled external access/extension auto-loading and one-thread/512 MB engine settings provide additional controls. This is not a formal security audit; larger grouped outputs are capped and richer SQL syntax is deferred.

Polars streamed row count and three null counts for **1,000,000 synthetic Parquet rows** in **40.37 ms**, excluding fixture generation. Peak RSS was **228.83 MiB** across the whole process, including DuckDB fixture generation. This is a bounded profile, not equivalent to the previous full CSV ingest-plus-persist benchmark. Final automated suite: **86 passed**. Reproduce with `PYTHONPATH=. POLARS_MAX_THREADS=1 python benchmarks/profile_streaming.py` and `PYTHONPATH=. python benchmarks/eval_sql.py`.

The local session/report integration was then tested through FastAPI: isolated session histories; refused queries not recorded; 10-query history cap; 50-row result cap with truncation flag; unknown tokens rejected. **88 tests passed** after these additions. The pre-existing `/query` held-out run and timings remain pinned to the earlier commit, not rerun against the same holdout.

## Cloud CV replay and browser session

The original synthetic CSV workload reproduced 1,000,000 persisted rows,
57,104,639 CSV bytes, 58,824 missing profit values and all eight independently
checked region totals. The source digest matched the original. Startup,
ingestion, profiling, persistence and two queries took 4.608 seconds on this
host (Python 3.12.14, DuckDB 1.1.3). The original 2.558 seconds is historical.
The benchmark exercised 32 operations on the loaded frame and counted
10 registered model algorithms and 11 registered statistical tests.

The React frontend was built with Vite and exercised in headless Chromium
against the actual loopback FastAPI service. The synthetic paid-orders
filter returned East 20 and West 20 in the table and rendered a Plotly chart.
Downloading the session retained the bound predicate in the JSON report.
The implicit paid-orders qualifier returned a rejection. All 89 Python
tests passed with the advanced dependency set. Local model routing and
LangChain were not verified in this replay.

### Local model route follow-up

A separate Chromium check sent a row-count question through the React
session UI, FastAPI, LangChain and local Ollama 0.40.25 running
`qwen2.5:0.5b`. The approved plan counted four rows in DuckDB, displayed
`local_ollama` in the interpreted query and exported the session result.
The focused API suite passed five tests, including agreement checks and
unavailable-model behavior. Model routing currently requires the same
query meaning to be recognized by the rules planner. The 2.558-second
historical workload used deterministic routing.

### Parser regression checks

The unchanged 36-question holdout kept 21 exact plans or correct refusals.
All six unsupported cases were rejected and 15 supported cases returned
the expected result. The distinct 15-case filter regression fixture passed
all cases, including explicit predicates, empty results, invalid fields,
compound filter refusals and the legacy “quartile for revenue” phrasing.
Run it with `PYTHONPATH=. python benchmarks/eval_filters.py`.

A two-million-row Parquet profile used a single Polars thread and emitted
all 2,000,000 rows and 181,819 null sales values. Across five runs after
warm-up, the median profiling time was 47.90 ms. The process peak was
336.63 MiB including fixture generation. This workload scans Parquet
row and null counts. It is separate from CSV read, fingerprint, profile,
persistence and query execution. Over-limit input now returns an explicit
error instead of a partial count.

### Read-only cleaning preview

The new `/cleaning/preview` route reports per-rule changed-cell counts and
schema changes for up to 10,000 rows of the provisioned DuckDB dataset. The
response names the sampled status and never writes a cleaned table. A fixture
test checked whitespace changes, dropping a column, refusal of unknown rules
and columns, unchanged source data, and the 10,000-row sample boundary.
Five focused API and cleaning tests passed locally. The
[clean GitHub Actions run](https://github.com/ANIRUDH09012006/insightos/actions/runs/50926776158)
installed the pinned advanced dependencies and passed all 93 tests. A local
Polars install had filled the 7.9 GB cloud disk, so its incomplete files
were removed. No production persistence or user authentication is claimed
for the preview.
