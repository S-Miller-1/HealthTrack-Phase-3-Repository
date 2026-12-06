# Final testing results

December 5, 2026 | Windows | Python 3.12.10

The final Windows run passed all 66 tests in 49.49 seconds with three dependency warnings and no failures. Four fresh database migrations completed successfully. The dashboard and its layout endpoint both returned HTTP 200. The integrated build also passed [GitHub Actions validation](https://github.com/S-Miller-1/HealthTrack-Repository/actions/runs/47663227117).

The [JUnit results](final-test-results-local.xml) contain the individual test results and timings. The local computer hostname has been redacted for privacy.

| Manual check | Result | Evidence |
|---|---|---|
| Login, patient selection, charts and WebSocket | Pass | [Dashboard](../evidence/final_acceptance/01_dashboard.png) |
| Critical alert and risk update | Pass | [Critical alert](../evidence/final_acceptance/02_critical_alert.png) |
| Acknowledge, escalate and resolve | Pass | [Alert screenshots](../evidence/final_acceptance/) |
| Assessment and CSV export | Pass | [Risk export](../evidence/final_acceptance/09_risk_export.csv) |
| Logout and disconnection | Pass | [Logout](../evidence/final_acceptance/06_logout.png) |
| Restart persistence | Pass | [Restart](../evidence/final_acceptance/07_restart_persistence.png) |
| Final password and message cleanup | Pass | Follow-up browser check on December 5 |

Most manual checks took place before the performance merge. The final logout check was completed afterward. Role and consent restrictions were tested automatically rather than through a separate manual review. No independent clinical acceptance is claimed.

Earlier regression runs passed 66 tests in 51.02 seconds and 54 tests in 47.34 seconds. The reported 94% coverage applies only to the original 33-test suite.
