# Maintenance guide

Before updating HealthTrack, stop the server, back up the SQLite database and any associated WAL files, and record the current commit and migration revision. Test recovery using a separate copy of the database.

## Updates

Make changes in a separate branch and virtual environment. After updating dependencies or application components, run `pip check` and `pytest` and review the results before deployment. Record the version and validation results for any replacement risk model.

## Database changes

Update the SQLAlchemy models before creating a migration:

```sh
python -m alembic revision --autogenerate -m "description"
python -m alembic current
python -m alembic heads
```

Review the generated migration and test it on disposable data before applying it to the main database with `python -m alembic upgrade head`. Restore from a verified backup if a destructive change fails.

## Troubleshooting and monitoring

| Problem | Check |
|---|---|
| 401 | Renew the login session |
| 403 | Check role, assignment and consent |
| 409 | Check for duplicate records or an invalid alert state |
| Missing tables | Check the database URL and migration revision |
| Stale dashboard | Check the WebSocket and polling fallback |

Check the health endpoint and server logs. Use X-Correlation-ID to trace requests without logging chart data or credentials. Monitor latency, errors, CPU, memory and database size. Run `python -m scripts.performance_check` using fictional data. Local benchmarks do not establish production capacity.
