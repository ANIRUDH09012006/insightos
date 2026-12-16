# Upgrade backlog

- **NLQ:** Add schema synonyms, reject unsupported qualifiers more reliably, and support explicit filtered/grouped and multi-operation plans. Evaluate improvements against a new independent holdout rather than tuning and rebranding the current set.
- **Optional local model:** The pre-existing Ollama planning client still supports only row-count and missingness plans. Connect a separately validated extended plan format before exposing it as a fallback; no local model call was executed in this benchmark.
- **Scale:** Repeat on representative real datasets and a specified consumer laptop. Current measurement is a synthetic workload, one Linux process run for the CLI path, not a throughput SLA. Stream large input, define graceful behavior on limits, and test larger-than-one-million-row data.
- **Model evaluation:** Current sklearn regressors/classifiers are fit/predict smoke-tested on a synthetic split. Add domain-specific data and baseline comparisons, hyperparameter selection, cross-validation, and drift checks before making predictive performance claims.
- **UI and API:** Add a usable chart explorer, workflow/report UI, and export management. The current MVP is a CLI plus Python APIs; visualizations are rendered Matplotlib charts, not an integrated dashboard.
- **Inference:** Add the statistical assumptions, sample-size diagnostics, effect sizes, and optional multiple-comparison correction to result reports. Current calls expose statistic and p-value.

## Advanced pass

- Complete a React frontend, interactive Plotly views, multi-session and authenticated dataset controls, and Docker deployment; not executed in this pass.
- Add advanced automated cleaning policies beyond existing recipes and local SQLite support for additional database engines. Batch deduplication hashes whole files; it does not implement source-system change-data capture.
- Add MLflow and validated SHAP explainability, a broader assumption-aware statistical recommendation layer and full reports. Current test recommendations are relationship-driven and conclusions report test statistics/p-values, not causal answers.
- Ollama, LangChain/LlamaIndex, semantic schema embeddings, LLM tool calling and multi-agent orchestration are not part of the verified advanced pipeline. No claim of agent completion or independent general insight-generation accuracy. Improve deterministic SQL coverage on a fresh holdout without retuning the 36-case fixture.

The process-local session/report API is implemented and tested; durable authenticated multi-user/multi-dataset session management and browser UI remain deferred.
