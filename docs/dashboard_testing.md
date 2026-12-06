# Dashboard testing

November 15, 2026: 44 automated tests passed in 42.77 seconds. Browser checks confirmed five summary cards, three charts, WebSocket connection, warning/critical banners and live updates after a fictional 185/122 reading. Uvicorn WebSocket support was added after an initial connection issue.

A local-offset timestamp affected latest-reading selection; UTC input displayed the expected record. Controlled fallback timing and concurrent browser load were not verified. Earlier browser performance measurements are recorded separately.

Final regression and acceptance results are in [Final_Testing_Results.md](Final_Testing_Results.md). To repeat dashboard tests, run python -m pytest tests/test_dashboard_monitor.py tests/test_dashboard_socket.py -v.

Use fictional data only.
