# Data access

Users link to patients; patients own vitals, activities, risks and alerts. Staff assignments link users to patients. Audit events record actors, actions and resource details.

app/crud.py handles create, get, list, update, delete and commit. API handlers check role, ownership, assignment and consent first. Integrity conflicts roll back and return 409.

| Validation | Rule |
|---|---|
| Patient | Adult, nonempty name up to 150 characters |
| Vitals | Systolic 50–300, diastolic 30–200, systolic > diastolic, pulse 30–250 |
| Timestamp | Timezone-aware, at most five minutes ahead |
| Activity | 0–100,000 steps, 0–1,440 minutes, one entry per day, no future dates |

Device input is blocked without validation. Database checks, unique keys and foreign keys reinforce schemas. Measurement and receive times are stored separately.

Patient/date indexes, pagination (100 maximum), SQLite WAL and busy timeout support common queries. See [performance results](Final_Performance_Report.md). PostgreSQL load testing and unified audit/request correlation remain future work.
