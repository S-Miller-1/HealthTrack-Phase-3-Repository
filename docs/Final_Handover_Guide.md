# Handover guide

Author: Shawn Miller | MSCS-699-B01 | University of the Cumberlands  
Instructor: Michael Solomon

HealthTrack monitors fictional vital signs and activity data, generates risk assessments and supports alert management. Start with the README and deployment guide.

## Demo access

Administrator: `demo_admin` / `Demo-admin-ChangeMe!`. Admins manage enrollment; assigned staff and patients access authorized charts. Never reuse demo credentials outside local testing.

## Current status

The final Windows regression passed 66 tests. Manual checks verified dashboard operation, alert transitions, CSV reporting, logout and persistence. The latest implementation passed GitHub Actions.

## Limits and next steps

The model is synthetic and not clinically validated. The prototype uses SQLite and local authentication. It lacks validated devices, external notifications, automatic escalation, production retention controls and independent security review. Before real-world use, improve identity management, backup recovery, monitoring and privacy safeguards, and obtain clinical validation.

For project questions, use course communication or repository issues. Do not post patient data.
