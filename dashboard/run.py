"""Combined API, WebSocket and Dash application."""
from starlette.middleware.wsgi import WSGIMiddleware
from dashboard.socket import app
from dashboard.ui import dashboard
app.mount("/dashboard", WSGIMiddleware(dashboard.server))
