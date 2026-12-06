# Final verification record

## Automated regression, December 5, 2026
Windows 11, Python 3.12.10, pytest 9.2.0: **66 passed, 3 warnings in 51.02 seconds**. All four migrations applied to a fresh database; dashboard root and layout returned HTTP 200. Evidence: `final-test-results-local.xml` and `../evidence/final_acceptance/08_regression_tests.png`. This is the integrated performance branch before the final logout cleanup. Earlier Windows run: 54 passed in 47.34 seconds; earlier Linux run: 54 passed in 13.95 seconds. Earlier 94% coverage applies only to the original 33-test suite. No new coverage percentage is claimed.

## Observed acceptance testing (pre-performance merge)
| Scenario | Result | Evidence |
|---|---|---|
| Nurse login, patient selection, charts, connected socket | Pass | 01_dashboard.png |
| New fictional reading, critical banner, risk score and alert | Pass | 02_critical_alert.png |
| Acknowledge, escalate, resolve | Pass | 03–05 screenshots |
| Risk assessment and CSV download | Pass | 09_risk_export.csv |
| Logout clears patient data and disconnects socket | Pass with minor UI issue | 06_logout.png |
| Restart preserves readings, history and both alert states | Pass | 07_restart_persistence.png |

Evidence files are under `evidence/final_acceptance/`. Logout retained a masked password and stale assessment message; source cleanup clears both. The cleanup and integrated browser workflows require a fresh local validation and focused browser retest. Role denial and consent checks passed automated tests; no independent human clinical acceptance is claimed. Manual administrator and consent-revocation scenarios were not separately observed. All measurements are fictional.
