# Design continuity

The original proposal described a 50-patient, 16-week clinic pilot with 17 tables, 43 operations and 29 paths. Phase 3 implemented patients, vitals, activity, users, assignments and audit events. Later work added the dashboard, risk assessments and persistent alerts.

Implemented: adult enrollment, consent, patient relationships, measurement/receive timestamps, assigned access, date filters and indexes.

Not fully implemented: validated devices, clinician-approved individual thresholds, immutable corrections, caregiver grants, external OIDC/MFA, clinic isolation, complete audit coverage, retention controls, notifications and clinical security requirements.

The project is a limited educational prototype rather than the complete clinical proposal.
