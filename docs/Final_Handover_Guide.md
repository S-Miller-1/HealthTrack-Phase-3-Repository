# Handover guide
Shawn Miller | MSCS-699-B01 | University of the Cumberlands
Instructor: Michael Solomon

HealthTrack tracks fictional vital signs and activity, calculates risk scores and manages alerts. See the README and deployment guide.

Mock administrator: demo_admin / Demo-admin-ChangeMe! Admins manage enrollment; assigned staff and patients view authorized charts. Never reuse demo credentials.

All 66 final automated tests passed. Manual demonstration checks covered charts, alerts, exports, logout and persistence.

The prototype uses SQLite, local authentication and a synthetic model. It lacks clinical validation, validated devices, external notifications, automatic escalation and production retention controls. Next steps: improve identity, backups, monitoring and privacy safeguards; complete independent security and clinical review.

Contact the author through course communication or repository issues. Never post patient data.
