# Final testing results

December 5, 2026 | Windows | Python 3.12.10

66 passed, 0 failed, 3 dependency warnings in 49.49 seconds. Four fresh migrations passed; dashboard root and layout returned HTTP 200. GitHub Actions passed for commit cd78451. See [JUnit results](final-test-results-local.xml).

| Manual check | Result | Evidence |
|---|---|---|
| Login, patient selection, charts and socket | Pass | 01_dashboard.png |
| Critical alert and risk update | Pass | 02_critical_alert.png |
| Acknowledge, escalate, resolve | Pass | 03–05 screenshots |
| Assessment and CSV export | Pass | 09_risk_export.csv |
| Logout and disconnection | Pass | 06_logout.png |
| Restart persistence | Pass | 07_restart_persistence.png |
| Final password and message cleanup | Pass | Follow-up browser check, December 5 |

Evidence is in ../evidence/final_acceptance/. Most manual checks preceded the performance merge; the final logout check followed it. Role and consent restrictions passed automated tests, not separate manual checks. No clinical acceptance is claimed.

Earlier runs: 66 passed in 51.02 s; 54 passed in 47.34 s. The earlier 94% coverage applies only to the original 33-test suite.
