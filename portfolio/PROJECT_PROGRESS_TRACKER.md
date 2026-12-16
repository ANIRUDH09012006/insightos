# Advanced portfolio progress tracker

Updated December 16, 2026 (IST). Each linked commit passed the recorded verification. Main is unchanged for Vehicle Pricing to preserve concurrent Codex work.

| Repository | Feature milestone | Push status | Commit | Verified results | Blockers and remaining work |
| --- | --- | --- | --- | --- | --- |
| manufacturing-pca | Sensor representation/classification; FastAPI inference | Main | [423bc25](https://github.com/ANIRUDH09012006/manufacturing-pca/commit/423bc257a51eb790a7f856bcd3c85d734b2548d0) | 8 tests; 12 classifier comparisons; 100/100 inference requests | SHAP, MLflow, Docker. |
| taxi-dispatch | Early routing, A*, bidirectional, spatial index, traffic simulation, OSM and local API | Main | [f4cd7a3](https://github.com/ANIRUDH09012006/taxi-dispatch/commit/f4cd7a3c44975c3aadf54b260ef4061c7d6cc6f0) | 360/360 synthetic matches; 11.01× nominal vs cached search; 60/60 OSM algorithm agreement | Production traffic/ETA, HTTP serving and browser usability. |
| vehicle-price-engine | Full training, bounded features, temporal model selection and ablation | Isolated branch; main unchanged | [a9cafe0](https://github.com/ANIRUDH09012006/vehicle-price-engine/commit/a9cafe002de08b4802a4fa90bb9fbeb9caa0fb8b) | 404,286 train; $1,770.58 MAE on 101,257 test; 4 tests | Serving and interpretability integrations; separate branch preserves concurrent Codex. |
| financial-news-engine | CPU FinBERT adaptation, NER/topics, incremental intake, FAISS and local RAG experiment | Main | [d38bd35](https://github.com/ANIRUDH09012006/financial-news-engine/commit/d38bd35b59ad2a927aedeab49213e78819dac3cf) | 80.44% known-target F1; 78.75% FiQA Recall@10; 12 tests | RAG scored 0/30 exact; end-to-end company sentiment, stock-price link and remote scheduling unverified. |
| insurance-bi | PostgreSQL star/ETL, segmentation, claims forecast and BI exports | Main | [3c70000](https://github.com/ANIRUDH09012006/insurance-bi/commit/3c70000d7751e64a0e02470095afa99ccb266998) | 847,261 claim segments; 6 exact controls; 40.89 s publish; 9 tests | Native Power BI, BigQuery execution, Delta/CDC. |
| insightos | Additional formats, Polars, guarded SQL, model workflows, session reports | Main | [7b039f8](https://github.com/ANIRUDH09012006/insightos/commit/7b039f8c2935f4635b6e5c810a3f1905f0821193) | 1M Parquet profile in 40.37 ms; 21/36 SQL cases; 88 tests | React/Plotly, Docker and live LLM/multi-agent integrations. |

See `FINAL_CV_PROJECTS.md` for validated CV bullets, workflow and reproduction references.
