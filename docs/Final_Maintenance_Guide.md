# Maintenance guide

Stop the server before updating. Back up the database, record the commit and migration revision, and test recovery separately.

## Updates
Use a separate branch and virtual environment. Update dependencies or replace components, run pip check and pytest, and review results before deployment. Version and validate replacement risk models.

## Database changes
Update SQLAlchemy models, then run:
```sh
python -m alembic revision --autogenerate -m "description"
python -m alembic current
python -m alembic heads
python -m alembic upgrade head
```
Review the generated migration and test it on disposable data before upgrading the main database. Restore a backup if a destructive change fails.

## Troubleshooting and monitoring
| Problem | Check |
|---|---|
| 401 | Renew login |
| 403 | Role, assignment and consent |
| 409 | Duplicate record or alert state |
| Missing tables | Database URL and migration revision |
| Stale dashboard | WebSocket and polling fallback |

Check /health and server logs. Use X-Correlation-ID without logging chart data or credentials. Track latency, errors, CPU, memory and database size. Run python -m scripts.performance_check on fictional data. Local benchmarks do not establish production capacity.
