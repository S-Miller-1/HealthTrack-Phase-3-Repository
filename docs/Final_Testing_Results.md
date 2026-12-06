# Final testing results

## Automated tests

December 5, 2026 | Windows, Python 3.12.10

- 66 passed, 0 failed, 3 dependency warnings in 49.49 seconds.
- All four migrations passed on a fresh SQLite database.
- Dashboard root and layout returned HTTP 200.
- GitHub Actions passed for implementation commit `cd78451`.

The suite covers database integrity, authentication, authorization, API behavior, WebSockets, alerts, risk assessment, reporting and performance. See [JUnit results](final-test-results-local.xml). Earlier 94% coverage applies only to the original 33-test suite.

## Manual acceptance

| Scenario | Result | Evidence |
|---|---|---|
| Nurse login, patient selection, charts and socket | Passed | 01_dashboard.png |
| Fictional reading creates critical alert and risk update | Passed | 02_critical_alert.png |
| Acknowledge, escalate and resolve | Passed | 03–05 screenshots |
| Generate assessment and export CSV | Passed | 09_risk_export.csv |
| Logout clears chart data and disconnects socket | Passed | 06_logout.png |
| Restart retains readings, risk history and alert states | Passed | 07_restart_persistence.png |
| Final logout cleanup clears password and stale message | Passed | Follow-up browser check, December 5 |

The screenshots and CSV are in `evidence/final_acceptance/`. Most manual scenarios preceded the performance merge; the final logout check followed it. The final integrated build passed automated regression and dashboard smoke tests. Role denial and consent checks passed automated tests but were not separately observed in a manual browser session. No clinical acceptance or validation is claimed.

Earlier integrated regression: 66 passed in 51.02 seconds. Earlier Windows run: 54 passed in 47.34 seconds. All data used was fictional.
