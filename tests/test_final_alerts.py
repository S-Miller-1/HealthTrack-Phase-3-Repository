from datetime import datetime, timezone

def test_alert_workflow(demo, auth):
    c, pid = demo["client"], demo["patient_id"]
    r = c.post(f"/patients/{pid}/vitals", headers=auth("patient"), json={
        "systolic": 185, "diastolic": 110, "pulse": 80,
        "measured_at": datetime.now(timezone.utc).isoformat(), "source": "manual"})
    assert r.status_code == 201, r.text
    url = f"/patients/{pid}/alerts"
    assert c.get(url, headers=auth("other")).status_code == 403
    assert c.get(url, headers=auth("admin")).status_code == 403
    alerts = c.get(url, headers=auth("nurse")).json()
    assert len(alerts) == 1 and alerts[0]["severity"] == "critical"
    aid = alerts[0]["id"]
    assert c.post(f"/alerts/{aid}/acknowledge", headers=auth("patient")).status_code == 403
    for action, state in [("acknowledge", "acknowledged"), ("escalate", "escalated"), ("resolve", "resolved")]:
        r = c.post(f"/alerts/{aid}/{action}", headers=auth("nurse"))
        assert r.status_code == 200 and r.json()["status"] == state
    assert c.post(f"/alerts/{aid}/resolve", headers=auth("nurse")).status_code == 409
