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
