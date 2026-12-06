import json
from app.risk_ml import (
    MODEL_FILE,
    load_model,
    get_cached_model,
    _cached_model,
)


def test_cached_model_matches_original():
    assert get_cached_model() == load_model()


def test_repeated_model_requests_use_cache():
    _cached_model.cache_clear()
    get_cached_model()
    get_cached_model()

    assert _cached_model.cache_info().hits == 1
    assert _cached_model.cache_info().misses == 1


def test_cache_invalidates_modified_model(tmp_path):
    path = tmp_path / "model.json"
    path.write_bytes(MODEL_FILE.read_bytes())

    original = get_cached_model(path)

    updated = json.loads(path.read_text())
    updated["model_version"] = "updated-test-version"
    path.write_text(json.dumps(updated))

    refreshed = get_cached_model(path)

    assert refreshed != original
    assert refreshed["model_version"] == "updated-test-version"


def test_missing_model_returns_none(tmp_path):
    assert get_cached_model(tmp_path / "missing.json") is None


def test_deleted_model_is_not_served_from_cache(tmp_path):
    path = tmp_path / "model.json"
    path.write_bytes(MODEL_FILE.read_bytes())

    assert get_cached_model(path) is not None
    path.unlink()

    assert get_cached_model(path) is None


def test_cache_has_bounded_capacity():
    assert _cached_model.cache_info().maxsize == 4


def test_public_asset_compression_and_caching(demo):
    import dashboard.run

    client = demo["client"]

    for path in (
        "/dashboard/assets/style.css",
        "/dashboard/assets/live.js"
    ):
        original = client.get(
            path, headers={"Accept-Encoding": "identity"}
        )
        compressed = client.get(
            path, headers={"Accept-Encoding": "gzip"}
        )

        assert original.status_code == 200
        assert compressed.status_code == 200
        assert compressed.headers["Content-Encoding"] == "gzip"
        assert compressed.headers["Cache-Control"] == "public, max-age=300"
        assert "accept-encoding" in compressed.headers["Vary"].lower()
        assert original.content == compressed.content


def test_sensitive_responses_are_not_cached(demo, auth):
    client = demo["client"]
    patient_id = demo["patient_id"]

    response = client.get(
        f"/patients/{patient_id}/vitals",
        headers=auth("patient")
    )

    assert response.status_code == 200
    assert response.headers["Cache-Control"] == "no-store"
    assert "Content-Encoding" not in response.headers


def test_unauthorized_responses_are_not_cached(demo):
    response = demo["client"].get("/patients")

    assert response.status_code == 401
    assert response.headers["Cache-Control"] == "no-store"


def test_monitoring_graphs_deferred_initially(demo):
    import dashboard.run

    response = demo["client"].get("/dashboard/_dash-layout")

    assert response.status_code == 200
    assert "monitor-charts" in response.text
    assert '"pressure-graph"' not in response.text
    assert '"pulse-graph"' not in response.text
    assert '"activity-graph"' not in response.text


def test_monitoring_graphs_render_with_data():
    from dashboard.ui import render

    vital = {
        "systolic": 125,
        "diastolic": 80,
        "pulse": 72,
        "measured_at": "2026-11-27T10:00:00"
    }

    data = {
        "patient_id": 1,
        "enrolled": True,
        "consent": True,
        "vitals": [vital],
        "activities": [],
        "latest": vital,
        "severity": "normal",
        "updated_at": "2026-11-27T10:00:00"
    }

    result = render(data, 1, {"token": "test"})
    charts = result[7]

    assert len(result) == 9
    assert len(charts) == 3
    assert charts[0].id == "pressure-graph"
    assert charts[1].id == "pulse-graph"
    assert charts[2].id == "activity-graph"
    assert len(charts[0].figure.data) == 2


def test_monitoring_graphs_removed_on_logout():
    from dashboard.ui import render
    from dash import html

    result = render(None, None, None)

    assert len(result) == 9
    assert isinstance(result[7], html.P)
    assert result[0] == chr(8212)
