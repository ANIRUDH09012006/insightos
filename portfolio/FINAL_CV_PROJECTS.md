# Advanced GitHub portfolio: verified CV evidence

This report supersedes the earlier numerical CV handoff where results have changed. Comparisons are tied to their test populations and named baselines. Synthetic workloads, local-only verification and holdout limits are called out. A pushed branch is not a merge to `main`.

Use only the bullets you can explain and defend, including your own contribution. See each repository's validation report and backlog for exact reproduction commands, machine context and unfinished integrations.

## 1. Industrial Sensor Compression & Failure Prediction | Python, pandas, SciPy, scikit-learn, PyTorch CPU, FastAPI

[Repository](https://github.com/ANIRUDH09012006/manufacturing-pca) · [Validated commit](https://github.com/ANIRUDH09012006/manufacturing-pca/blob/423bc257a51eb790a7f856bcd3c85d734b2548d0/VALIDATION_REPORT.md)

**Workflow:** UCI SECOM sensor records → training-only preprocessing → linear/Kernel PCA, CPU autoencoder or feature selection → logistic regression and random forest comparisons → validated prediction API.

- Reduced 468 cleaned sensor features to 163 true PCA components, retaining 95.07% of training variance with a training-fitted projection.
- Benchmarked 12 representation–classifier pairs across 314 held-out SECOM records using a shared independent split.
- Raised held-out random-forest average precision from 0.1383 to 0.2694 by selecting 40 of 468 features with a training-fitted tree ranking.
- Verified 100/100 local FastAPI prediction requests with 18.52 ms median latency by exercising the trained inference path in-process.

**Reproduce:** Download the attributed UCI dataset as documented, run `python -m pytest -q`, `python -m src.cli run --mode public_data --data data/raw`, and `python -m src.advanced --torch --data data/raw --out advanced_metrics.json`. Eight tests passed. Corrected classification uses genuine PCA-transformed data; balanced accuracy was 54.40% vs 56.79% for the full representation, not an improvement. The tree-selected RF gain was for average precision only; operating-point balanced accuracy remained 0.50. SHAP, MLflow and Docker remain unverified or deferred.

## 2. Directed Taxi Routing & Dispatch Optimization | C++17, STL, Python, OpenStreetMap, SVG/HTML

[Repository](https://github.com/ANIRUDH09012006/taxi-dispatch) · [Synthetic benchmark](https://github.com/ANIRUDH09012006/taxi-dispatch/blob/e4b40b2d6851a454e1aca42c3dce121bb3d8feba/ADVANCED_ROUTING.md) · [OSM benchmark and API](https://github.com/ANIRUDH09012006/taxi-dispatch/blob/f4cd7a3c44975c3aadf54b260ef4061c7d6cc6f0/OSM_DEMO.md)

**Workflow:** Directed road graph → traffic-weight snapshot and available fleet → exact early reverse assignment; early Dijkstra, admissible A*, or bidirectional point routing → JSON lines interface and offline route viewer.

- Matched 360/360 taxi assignments and ETAs across two traffic simulations by checking early reverse search against exhaustive and cached reference routes.
- Cut nominal synthetic dispatch time from 35.07 ms to 3.19 ms (11.01×) by stopping reverse Dijkstra once no closer available taxi could remain.
- Matched 1,080/1,080 reference point ETAs and 360/360 spatial queries using three shortest-path variants and an indexed taxi lookup.
- Verified agreement on 60/60 requests and exact costs for all 11 reachable paths by routing on a 139-node OpenStreetMap New Delhi extract.

**Reproduce:** Use the GCC/C++17 commands in `ADVANCED_ROUTING.md` and the database-free OSM importer and JSON-lines commands in `OSM_DEMO.md`. The synthetic run used 2,500 nodes, 9,800 directed edges and 250 taxi records; observed congested speedup was 17.01× against cached full reverse search. The OSM extract is truncated and assumes 30 km/h, not real traffic or field ETA accuracy. HTML generation was tested; full browser usability and production HTTP were not.

## 3. Vehicle Auction Valuation & Historical Activity | Python, pandas, NumPy, scikit-learn, LightGBM, CatBoost

[Repository](https://github.com/ANIRUDH09012006/vehicle-price-engine) · [Validated branch](https://github.com/ANIRUDH09012006/vehicle-price-engine/tree/portfolio/full-training-benchmark) · [Full-training evidence](https://github.com/ANIRUDH09012006/vehicle-price-engine/blob/a9cafe002de08b4802a4fa90bb9fbeb9caa0fb8b/VALIDATION_REPORT.md)

**Workflow:** Public auction cleaning → chronological partition → training-only categorical encoding and historical transaction features → expanding-fold tuning within training → locked holdout evaluation and matched feature ablation.

- Trained on all 404,286 chronological training records by bounding feature cardinality and using training-only categorical encoding.
- Reduced holdout MAE 75.88%, from $7,340.94 to $1,770.58 across 101,257 sales, using LightGBM against the training-median baseline.
- Measured a 1.20% holdout MAE reduction from four prior-activity features by comparing matched LightGBM models with and without them.
- Benchmarked seven pricing configurations in 72.99 seconds at 918.06 MiB peak process RSS by running a one-thread evaluation.

**Reproduce:** Use the data acquisition and full-training commands in the pinned report; four tests passed. 558,837 public rows became 558,799 usable records. The 53,256-row chronological validation partition was reserved; model tuning used two expanding folds within training only. The LightGBM result also had R² 0.8997, RMSE $3,298.80 and MAPE 16.78%. History did not help every model or every metric. The verified branch preserves concurrent Codex work and was not merged into main. SHAP, MLflow, API, dashboard and Docker remain deferred.

## 4. Financial News Intelligence, Entity Sentiment & Retrieval | Python, SQLite, scikit-learn, PyTorch CPU, Transformers, FinBERT, FAISS, LangChain, FLAN-T5, Streamlit

[Repository](https://github.com/ANIRUDH09012006/financial-news-engine) · [Advanced reproduction and evidence](https://github.com/ANIRUDH09012006/financial-news-engine/blob/d38bd35b59ad2a927aedeab49213e78819dac3cf/ADVANCED_REPRODUCTION.md) · [Original corpus benchmark](https://github.com/ANIRUDH09012006/financial-news-engine/blob/67b97d9f6e6320f5df0dc3279a6021b67397cc81/VALIDATION_REPORT.md)

**Workflow:** Incremental deduplicated news intake → organization spans and known-target sentiment → headline topic classification → semantic indexing and independently judged retrieval → local generation experiment and exploration dashboard.

- Achieved 73.24% exact-span NER F1 on 194 held-out FinEntity paragraphs by training a token-feature BIO tagger.
- Raised known-target sentiment macro F1 from 67.21% to 80.44% on 407 held-out mentions by adapting FinBERT’s final layers on CPU.
- Achieved 79.86% macro F1 on 386 held-out English headlines by training and testing a six-class MultiFin classifier with cross-split deduplication.
- Raised Recall@10 from 50.54% to 78.75% across 100 FiQA questions using MiniLM embeddings and FAISS against a TF-IDF baseline.

**Reproduce:** Follow the pinned FinEntity, MultiFin, FiQA and incremental ingestion commands. FAISS reported 0.7736 MRR@10 and 0.7105 nDCG@10 on a reduced 2,777-document candidate corpus with judged positives and fixed distractors, not full-corpus BEIR. Replayed 15,000 source rows without adding duplicates after the first pass inserted 13,797 unique rows. The earlier 80,000-record processing run and the separate SEntFiN headline benchmark remain valid for their original workloads. FinBERT adapted 7.68 million parameters on 640 training mentions for two CPU epochs. Known-span sentiment is not end-to-end company sentiment. The local FinanceBench RAG test hit judged evidence in the top two for 76.67% of 30 questions, but neither variant achieved an exact answer match. RAG token F1 was 5.40% versus 7.71% without context. This verifies a working experiment, not an answer-quality improvement. Twelve regression tests passed. No claim of trading results.

## 5. Medicare Claims Warehouse, BI & Forecasting | Python, SQL, SQLite, PostgreSQL, pandas, Streamlit, Plotly

[Repository](https://github.com/ANIRUDH09012006/insurance-bi) · [Advanced evidence](https://github.com/ANIRUDH09012006/insurance-bi/tree/3c70000d7751e64a0e02470095afa99ccb266998) · [Original CMS benchmark](https://github.com/ANIRUDH09012006/insurance-bi/blob/578a3f621c71f0fb64ce88211162890a1e32c57d/VALIDATION_REPORT.md)

**Workflow:** Official CMS synthetic archives → audited SQL staging → transactional PostgreSQL fact/dimension publish and reconciliation → utilization segmentation, forecasts and dashboard → BI-compatible CSV exports.

- Published 847,261 accepted claim segments and 343,858 beneficiary-years in 40.89 seconds using PostgreSQL bulk COPY and transactional controls.
- Matched all six year-by-claim-type cells on counts and exact cents by reconciling the PostgreSQL star with the independently checked source staging totals.
- Segmented 343,858 beneficiary-years into four utilization groups using SQL-derived claim activity and verified export keys.
- Achieved 20.00% inpatient and 17.45% outpatient claim-volume WAPE over 24 rolling holdout predictions by comparing a seasonal-level model with two naive baselines.

**Reproduce:** Follow the database, forecast and analytics steps in the advanced commit; use the original validation report for official download and SQL source recreation. Nine regression tests passed. Identical-source replay took 0.384 s and inserted nothing. The PostgreSQL time covers publish and controls, not download or initial SQLite ETL. Forecasts and three anomaly flags came from synthetic historical CMS data; the anomalies have no ground-truth labels. Power BI Desktop and BigQuery cloud execution are unverified. Delta Lake remains deferred.

## 6. InsightOS: Local Analytics & Guarded NL-to-SQL | Python, pandas, DuckDB, Polars, SQLite, SciPy, scikit-learn, Matplotlib, FastAPI

[Repository](https://github.com/ANIRUDH09012006/insightos) · [Advanced validation](https://github.com/ANIRUDH09012006/insightos/blob/4d8856ffa224a3fae25a24371568aa982f570352/VALIDATION_REPORT.md) · [Session/report integration](https://github.com/ANIRUDH09012006/insightos/commit/7b039f8c2935f4635b6e5c810a3f1905f0821193)

**Workflow:** Local source adapters → DuckDB storage and transactional deduplication → analytics, model selection and statistics → allowlisted, read-only SQL compilation → local FastAPI sessions and bounded JSON evidence reports.

- Counted rows and three null fields across one million synthetic Parquet records in 40.37 ms using a bounded Polars streaming profile.
- Matched exact plans and pandas results on 15/30 supported questions and refused 6/6 unsupported questions with a frozen, guarded SQL compiler.
- Measured 22.58 ms median and 26.23 ms p95 in-process API latency across a 36-question independent synthetic workload.
- Passed 88 regression tests covering local data adapters, analytics, guarded SQL and isolated query sessions with evidence report limits.

**Reproduce:** `PYTHONPATH=. python -m pytest -q`, `PYTHONPATH=. POLARS_MAX_THREADS=1 python benchmarks/profile_streaming.py`, `PYTHONPATH=. python benchmarks/eval_sql.py`. The Polars timing excludes fixture generation and is not comparable to the full CSV ingest/profile/persist workload (2.558 s). The NL-to-SQL benchmark is one schema and 21/36 total when counting correct refusals, not general LLM accuracy. React, Plotly, Docker, MLflow, SHAP and local-model integrations remain deferred.
