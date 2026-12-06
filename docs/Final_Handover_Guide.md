# Handover guide

Shawn Miller | MSCS-699-B01 | University of the Cumberlands  
Instructor: Michael Solomon

HealthTrack tracks fictional vital signs and activity, calculates risk scores and manages alerts. Start with the [README](../README.md) and [deployment guide](Final_Deployment_Guide.md) to set up the application.

The mock administrator account is `demo_admin` with the training password `Demo-admin-ChangeMe!`. Administrators manage enrollment, while assigned staff and patients can view authorized charts. These accounts are for demonstration only and should never be reused in production.

All 66 final automated tests passed. Manual demonstration checks covered charts, alerts, exports, logout and persistence. The [testing results](Final_Testing_Results.md) explain which checks took place before and after the performance merge.

The prototype uses SQLite, local authentication and a synthetic risk model. It does not support validated devices, external notifications, automatic alert escalation or production retention controls. Clinical validation has not been completed. Future work should improve identity management, backups, monitoring and privacy safeguards, followed by independent security and clinical review.

Contact the author through course communication or the repository's issue tracker. Do not post patient data in the repository.
