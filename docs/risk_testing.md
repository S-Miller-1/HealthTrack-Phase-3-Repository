# Risk testing

November 22, 2026: nine risk tests and all 53 regression tests passed. Migration 0004 completed. Browser testing showed moderate risk (45/100), systolic +25, diastolic +20, decreasing trend and an 82.6% synthetic forecast. Two CSV exports confirmed distinct saved assessments with identical scores.

Tests cover missing data, factor explanations, extreme values, score cap, trends, deterministic predictions, minimum history, API exports and consent denial.

Synthetic accuracy was 81.15%, F1 82.39%, AUC 0.8943 and Brier 0.1307. See artifacts/validation_metrics.json and ../evidence/risk_history_verified_2026-11-22.csv.

For the integrated alert and performance release, see Final_Testing_Results.md. No clinical validation is claimed.
