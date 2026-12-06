"""Compare original and optimized dashboard queries."""

import json
import math
import statistics
import subprocess
import tempfile
import time

from datetime import date, datetime, timedelta
from pathlib import Path

from sqlalchemy import create_engine, insert
from sqlalchemy.orm import Session

from app.database import Base
from app.models import User, Patient, VitalSigns, ActivityData
from dashboard.monitor import snapshot


def original_snapshot():
    source = subprocess.check_output(
        ["git", "show", "54a9299:dashboard/monitor.py"],
        text=True
    )
    namespace = {"__name__": "original_monitor"}
    exec(compile(source, "original_monitor.py", "exec"), namespace)
    return namespace["snapshot"]


def summarize(values):
    ordered = sorted(values)
    return {
        "median_ms": round(statistics.median(values), 6),
        "p95_ms": round(
            ordered[math.ceil(len(values) * 0.95) - 1], 6
        ),
        "average_ms": round(statistics.mean(values), 6)
    }


def run():
    original = original_snapshot()
    iterations = 500

    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "benchmark.db"
        engine = create_engine("sqlite:///" + path.as_posix())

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
                    monitoring_consent=True,
                    enrolled=True
                )
                db.add(patient)
                db.flush()

                patient_id = patient.id
                user_id = user.id

                db.execute(insert(VitalSigns), [
                    {
                        "patient_id": patient_id,
                        "systolic": 120 + i % 10,
                        "diastolic": 75 + i % 5,
                        "pulse": 65 + i % 10,
                        "measured_at": datetime(2026, 1, 1)
                            + timedelta(minutes=i),
                        "source": "manual"
                    }
                    for i in range(5000)
                ])

                db.execute(insert(ActivityData), [
                    {
                        "patient_id": patient_id,
                        "steps": 3000 + i,
                        "active_minutes": 30,
                        "activity_date": date(2025, 1, 1)
                            + timedelta(days=i)
                    }
                    for i in range(500)
                ])

                db.commit()

            def measure(function):
                with Session(engine) as db:
                    user = db.get(User, user_id)
                    start = time.perf_counter()
                    result = function(db, user, patient_id)
                    elapsed = (time.perf_counter() - start) * 1000
                    result.pop("updated_at", None)
                    return elapsed, result

            before_times = []
            after_times = []

            # Warm up both implementations.
            for _ in range(20):
                measure(original)
                measure(snapshot)

            # Alternate execution order to reduce timing bias.
            for i in range(iterations):
                if i % 2 == 0:
                    before, old_result = measure(original)
                    after, new_result = measure(snapshot)
                else:
                    after, new_result = measure(snapshot)
                    before, old_result = measure(original)

                assert old_result == new_result

                before_times.append(before)
                after_times.append(after)

            results = {
                "baseline_commit": "54a9299",
                "iterations_per_version": iterations,
                "synthetic_vital_records": 5000,
                "synthetic_activity_records": 500,
                "equivalent_responses": True,
                "before": summarize(before_times),
                "after": summarize(after_times),
                "median_improvement_percent": round(
                    (1 - statistics.median(after_times)
                     / statistics.median(before_times)) * 100, 2
                ),
                "p95_improvement_percent": round(
                    (1 - summarize(after_times)["p95_ms"]
                     / summarize(before_times)["p95_ms"]) * 100, 2
                )
            }

            print(json.dumps(results, indent=4))

            Path("docs/performance_query_results.json").write_text(
                json.dumps(results, indent=4),
                encoding="utf-8"
            )

        finally:
            engine.dispose()


if __name__ == "__main__":
    run()
