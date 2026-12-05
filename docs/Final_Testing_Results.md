# Final testing and acceptance record
Historical checked-in results: 33 passing tests in 9.73 s and 94% coverage of the earlier app modules (docs/test_results_raw.txt). This is not final-release coverage. Earlier risk model results: held-out synthetic patients, accuracy 81.15%, F1 82.39%, ROC-AUC 0.8943 (artifacts/validation_metrics.json). SQLite retrieval benchmark: 0.624 ms median and 1.06 ms p95 (docs/performance_results.json); not HTTP or production throughput.

Final validation workflow runs migrations and pytest and uploads JUnit XML. Local execution on December 5, 2026: 54 tests passed in 13.95 seconds; all four migrations applied to a fresh SQLite database. See final-test-output.txt, final-test-results.xml and final-migration-output.txt. The WebSocket tests import the actual socket module independently of Dash. Dash is unavailable in this environment and installation failed because network access is restricted; browser rendering and callback execution remain unverified. New alert workflow test covers creation, authorization, acknowledge, escalate, resolve and invalid transitions.

## Manual acceptance protocol (not executed)
Record actual outcome, date, tester and evidence for each case:
- UAT-01: seed fictional data, log in as admin and inspect enrollment; expected success.
- UAT-02: log in as patient, submit valid vital and verify dashboard refresh; expected updated chart.
- UAT-03: submit abnormal fictional vital and inspect alert list in Swagger; expected persisted alert.
- UAT-04: assigned nurse acknowledges, escalates and resolves; expected valid state transitions.
- UAT-05: unrelated account denied access; expected 403.
- UAT-06: inspect risk history and export; expected authorized report.
- UAT-07: revoke consent and verify monitoring socket closes; expected access denied.
- UAT-08: restart server and verify persisted records; expected retention.
All eight are pending human execution; no participant sign-off is claimed.
