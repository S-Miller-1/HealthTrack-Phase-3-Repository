"""Compare original and optimized risk reporting performance."""

import json
import math
import statistics
import tempfile
import time

from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.database import Base, get_db
from app.main import app
from app.models import User, Patient
from app.risk_models import RiskAssessment
from app.risk_service import risk_history, risk_report
from app.risk_engine import Reading, assessment
from app.risk_ml import predictor
from app.security import make_token
from app import risk_router


def original_report(db, patient_id, limit=100):
    reports = risk_history(db, patient_id, limit)

    if not reports:
        return None

    return {
        "latest": reports[0],
        "trend": [
            {
                "created_at": row["created_at"],
                "score": row["score"],
                "level": row["level"]
            }
            for row in reversed(reports)
        ]
    }


def summarize(values):
    ordered = sorted(values)
    return {
        "median_ms": round(statistics.median(values), 6),
        "p95_ms": round(
            ordered[math.ceil(len(values) * 0.95) - 1], 6
        ),
        "average_ms": round(statistics.mean(values), 6)
    }


def compare(before, after):
    return {
        "before": summarize(before),
        "after": summarize(after),
        "median_improvement_percent": round(
            (1 - statistics.median(after)
             / statistics.median(before)) * 100, 2
        ),
        "p95_improvement_percent": round(
            (1 - summarize(after)["p95_ms"]
             / summarize(before)["p95_ms"]) * 100, 2
        )
    }


def run():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "risk_benchmark.db"

        engine = create_engine(
            "sqlite:///" + path.as_posix(),
            connect_args={"check_same_thread": False}
        )

        try:
            Base.metadata.create_all(engine)

            with Session(engine) as db:
                user = User(
                    username="synthetic_patient",
                    password_hash="benchmark-only",
                    role="patient",
                    active=True
                )
                db.add(user)
                db.flush()

                patient = Patient(
                    user_id=user.id,
                    full_name="Synthetic Patient",
                    date_of_birth=date(1980, 1, 1),
                    enrolled=True,
                    monitoring_consent=True
                )
                db.add(patient)
                db.flush()

                patient_id = patient.id
                token = make_token(user)
                start = datetime(2026, 1, 1, tzinfo=timezone.utc)

                readings = [
                    Reading(
                        140 + i % 10,
                        85 + i % 5,
                        70 + i % 8,
                        start + timedelta(days=i)
                    )
                    for i in range(30)
                ]

                result = assessment(readings, predictor=predictor)
                result["patient_id"] = patient_id
                result["source_vital_id"] = None

                for i in range(120):
                    db.add(RiskAssessment(
                        patient_id=patient_id,
                        created_at=start + timedelta(hours=i),
                        score=result["score"],
                        level=result["level"],
                        rules_version=result["rules_version"],
                        result_json=json.dumps(result)
                    ))

                db.commit()

            def measure_service(function):
                with Session(engine) as db:
                    started = time.perf_counter()
                    result = function(db, patient_id)
                    elapsed = (time.perf_counter() - started) * 1000
                    return elapsed, result

            service_before = []
            service_after = []

            for _ in range(10):
                measure_service(original_report)
                measure_service(risk_report)

            for i in range(300):
                if i % 2 == 0:
                    before, old = measure_service(original_report)
                    after, new = measure_service(risk_report)
                else:
                    after, new = measure_service(risk_report)
                    before, old = measure_service(original_report)

                assert old == new

                service_before.append(before)
                service_after.append(after)

            def override_db():
                with Session(engine, expire_on_commit=False) as db:
                    yield db

            app.dependency_overrides[get_db] = override_db

            headers = {"Authorization": "Bearer " + token}
            url = f"/patients/{patient_id}/risks/report"

            api_before = []
            api_after = []

            with TestClient(app) as client:

                def measure_api(function):
                    with patch.object(
                        risk_router, "risk_report", function
                    ):
                        started = time.perf_counter()
                        response = client.get(url, headers=headers)
                        elapsed = (
                            time.perf_counter() - started
                        ) * 1000

                    assert response.status_code == 200, response.text
                    return elapsed, response.json()

                for _ in range(10):
                    measure_api(original_report)
                    measure_api(risk_report)

                for i in range(120):
                    if i % 2 == 0:
                        before, old = measure_api(original_report)
                        after, new = measure_api(risk_report)
                    else:
                        after, new = measure_api(risk_report)
                        before, old = measure_api(original_report)

                    assert old == new

                    api_before.append(before)
                    api_after.append(after)

                assert client.get(url).status_code == 401

            results = {
                "synthetic_assessments": 120,
                "report_history_limit": 100,
                "service_iterations_per_version": 300,
                "api_requests_per_version": 120,
                "equivalent_responses": True,
                "unauthenticated_access_blocked": True,
                "full_json_decodes_before": 100,
                "full_json_decodes_after": 1,
                "service": compare(
                    service_before, service_after
                ),
                "api": compare(
                    api_before, api_after
                )
            }

            print(json.dumps(results, indent=4))

            Path("docs/performance_risk_api_results.json").write_text(
                json.dumps(results, indent=4),
                encoding="utf-8"
            )

        finally:
            app.dependency_overrides.pop(get_db, None)
            engine.dispose()


if __name__ == "__main__":
    run()
