# Upgrade backlog

- **NLQ:** Add schema synonyms, reject unsupported qualifiers more reliably, and support explicit filtered/grouped and multi-operation plans. Evaluate improvements against a new independent holdout rather than tuning and rebranding the current set.
- **Optional local model:** The pre-existing Ollama planning client still supports only row-count and missingness plans. Connect a separately validated extended plan format before exposing it as a fallback; no local model call was executed in this benchmark.
- **Scale:** Repeat on representative real datasets and a specified consumer laptop. Current measurement is a synthetic workload, one Linux process run for the CLI path, not a throughput SLA. Stream large input, define graceful behavior on limits, and test larger-than-one-million-row data.
- **Model evaluation:** Current sklearn regressors/classifiers are fit/predict smoke-tested on a synthetic split. Add domain-specific data and baseline comparisons, hyperparameter selection, cross-validation, and drift checks before making predictive performance claims.
- **UI and API:** Add a usable chart explorer, workflow/report UI, and export management. The current MVP is a CLI plus Python APIs; visualizations are rendered Matplotlib charts, not an integrated dashboard.
- **Inference:** Add the statistical assumptions, sample-size diagnostics, effect sizes, and optional multiple-comparison correction to result reports. Current calls expose statistic and p-value.
