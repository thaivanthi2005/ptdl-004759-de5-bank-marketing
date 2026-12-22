# Member C - Mock Predictions

WARNING: MOCK DATA ONLY. NOT FOR FINAL REPORT.

## Dataset

- Source: data/sample/mock_bank_clean.csv
- Train rows: 240
- Test rows: 60
- Duration: excluded from model features.

## Selected configuration

- Strategy: keep_unknown
- Model: random_forest
- Threshold: 0.2200
- CV Average Precision: 0.2876
- OOF F1: 0.2857

## Prediction schema

row_id, y_true, y_pred, y_proba

Only test rows are exported.

## Files

- mock_pred_logistic.csv
- mock_pred_decision_tree.csv
- mock_pred_random_forest.csv
- mock_pred_final.csv
- mock_model_comparison.csv
- mock_threshold_comparison.csv
- mock_metrics.json

## Important

These outputs are generated from mock data for parallel development.
Regenerate official predictions after B provides
data/processed/bank_clean_v1.parquet and completes
src/preprocess.py.
