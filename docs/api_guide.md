# API guide

Open http://127.0.0.1:8000/docs for current routes and schemas. POST /auth/token with form fields username and password. Use the returned bearer token (30-minute lifetime).

| Route | Purpose |
|---|---|
| /health | Service status |
| /patients | Enrollment and scoped patient access |
| /assignments | Admin care-team assignments |
| /patients/{id}/vitals | Create/list vitals |
| /vitals/{id} | Read, correct or delete a reading |
| /patients/{id}/activities | Create/list activity |
| /activities/{id} | Read, edit or delete activity |
| /patients/{id}/risks | Risk history and reports (see risk_integration.md) |
| /patients/{id}/alerts | List alerts |
| /alerts/{id}/{action} | Staff acknowledge, escalate or resolve |

Admins manage enrollment, not clinical charts. Patients access their own records; staff access assigned charts. Only owning patients can correct/delete manual readings or activity. Enrollment and consent restrictions apply.

Lists support skip/limit (maximum 100); measurement lists accept inclusive start/end filters. Vitals require timezone-aware timestamps; activity dates use YYYY-MM-DD. Never use future activity dates or readings more than five minutes ahead.

Example POST /patients/1/vitals:
```json
{"systolic":122,"diastolic":79,"pulse":68,"measured_at":"2026-11-08T09:00:00Z","source":"manual"}
```
Use fictional values and a valid measurement date. Successful creation returns 201.

Errors: 401 invalid credentials; 403 access denied; 404 missing record; 409 conflict; 422 invalid input; 503 audit unavailable. Import the Postman collection from ../postman/ for examples. Checked-in OpenAPI snapshots are historical; live Swagger is authoritative.
