# InsightOS — CV pointers

**Title:** InsightOS Local End-to-End Data Analytics Platform

**Description:** Built a local analytics foundation combining ingestion, profiling, EDA, safe NLQ, statistics, ML and validated Ollama query plans.

- Implemented and tested CSV ingestion, schema inference, quality profiling, cleaning, EDA summaries, pattern findings and chart validation with 4 passing tests.
- Integrated Ollama `llama3.2:latest` through a loopback-only structured JSON contract and rejected invalid/unknown-column plans before execution.
- Added deterministic Pearson/Welch tests, baseline regression metrics and report artifacts; full DuckDB/ML/chart benchmark capacity remains pending.

**Stack:** Python 3.11, pandas, NumPy, SciPy, scikit-learn, Ollama, local LLM, Streamlit/Plotly, Pydantic target, DuckDB target.
