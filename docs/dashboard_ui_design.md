# Dashboard design

The Dash page shares FastAPI authentication and SQLAlchemy data. It includes sign-in, patient selection, connection status, alert banner, five summary cards and Plotly charts for pressure, pulse and activity. Risk history, CSV reports and alert controls are integrated.

Colors are paired with text. Responsive cards stack on small screens. Graphs are deferred until data is available. The server checks for changes every two seconds, sends changed snapshots through WebSockets and uses a ten-second polling fallback. History is limited to 60 vital readings and 14 activity days.

Only authorized, enrolled patients with consent appear. The interface uses fictional data and illustrative thresholds, not validated medical devices or clinical protocols.
