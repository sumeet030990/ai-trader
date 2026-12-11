# 5 AI predictions

- **Type:** Epic
- **Story points:** 30 (sum of its tickets)
- **Source:** CryptoPulse_AI_Technical_Specification.docx — section 7.1, 7.2, 7.3, 11 (AI), 13 (Sprint 4)

### Goal
- Train, version and serve calibrated ML predictions for 15, 30 and 60 minute horizons.

### Why it matters
- Spec priority 2: do scores and predictions add measurable value on unseen data?

### In scope
- [5.1 Build the ML feature pipeline](5.1-build-the-ml-feature-pipeline/5.1-task-build-the-ml-feature-pipeline.md) — Task, 5 pts
- [5.2 Research: where to store model files](5.2-research-where-to-store-model-files/5.2-spike-research-where-to-store-model-files.md) — Spike, 1 pts
- [5.3 Build labelled datasets for 15, 30 and 60 minute horizons](5.3-build-labelled-datasets-for-15-30-and-60-minute/5.3-task-build-labelled-datasets-for-15-30-and-60-minute.md) — Task, 5 pts
- [5.4 Team can train and compare baseline models](5.4-team-can-train-and-compare-baseline-models/5.4-story-team-can-train-and-compare-baseline-models.md) — Story, 8 pts
- [5.5 Add the model version registry](5.5-add-the-model-version-registry/5.5-task-add-the-model-version-registry.md) — Task, 3 pts
- [5.6 Trader can see AI predictions with model version](5.6-trader-can-see-ai-predictions-with-model-version/5.6-story-trader-can-see-ai-predictions-with-model-version.md) — Story, 5 pts
- [5.7 Trader can see model status and prediction performance](5.7-trader-can-see-model-status-and-prediction/5.7-story-trader-can-see-model-status-and-prediction.md) — Story, 3 pts

### Out of scope
- LSTM / deep learning (spec: future experiment only).
- Reinforcement learning and model self-modification.

### How we'll measure success
- Models beat the simple technical and buy-and-hold baselines on the untouched out-of-sample period, after fees and slippage.
- Stated probabilities match observed frequencies on unseen data.
