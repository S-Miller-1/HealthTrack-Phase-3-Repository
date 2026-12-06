"""Repeatable synthetic HealthTrack benchmark. Run from repository root.
Usage: python healthtrack_performance_baseline.py --label before
Requires project requirements and psutil. No existing database is modified.
"""
import argparse
import concurrent.futures as cf
import json
import math
import os
from pathlib import Path
import platform
import socket
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from datetime import date, datetime, timedelta, timezone

import httpx
import psutil


def summary(values):
    values = sorted(values)
    return {'median_ms': round(statistics.median(values), 3),
            'p95_ms': round(values[math.ceil(.95 * len(values)) - 1], 3),
            'max_ms': round(values[-1], 3)} if values else {}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--label', choices=['before', 'after'], required=True)
    args = parser.parse_args()
    root = Path.cwd()
    if not (root / 'app' / 'main.py').is_file():
        raise SystemExit('Run this script from the HealthTrack repository root.')
    sys.path.insert(0, str(root))
    with tempfile.TemporaryDirectory(prefix='healthtrack_bench_') as temp:
        db_path = Path(temp) / 'synthetic.sqlite'
        os.environ['DATABASE_URL'] = 'sqlite:///' + db_path.as_posix()
        os.environ['JWT_SECRET_KEY'] = 'benchmark-only-not-a-production-secret-1234567890'
        from sqlalchemy import insert
        from app.database import Base, engine, SessionLocal
        from app.models import User, Patient, PatientAssignment, VitalSigns, ActivityData
        from app.risk_models import RiskAssessment  # register current schema
        from app.security import make_token, hash_password
        Base.metadata.create_all(engine)
        start = datetime(2026, 1, 1, tzinfo=timezone.utc)
        with SessionLocal() as db:
            nurse = User(username='synthetic_benchmark', password_hash=hash_password('Benchmark-only-123!'), role='nurse')
            db.add(nurse); db.flush()
            ids = []
            for p in range(10):
                patient = Patient(full_name=f'Synthetic {p}', date_of_birth=date(1980, 1, 1), monitoring_consent=True)
                db.add(patient); db.flush(); ids.append(patient.id)
                db.add(PatientAssignment(staff_user_id=nurse.id, patient_id=patient.id))
                db.execute(insert(VitalSigns), [dict(patient_id=patient.id, systolic=120+i%20, diastolic=75+i%10,
                    pulse=65+i%15, measured_at=start+timedelta(minutes=i), source='manual') for i in range(5000)])
                db.execute(insert(ActivityData), [dict(patient_id=patient.id, steps=3000+i, active_minutes=30,
                    activity_date=date(2024, 1, 1)+timedelta(days=i)) for i in range(500)])
            db.commit()
            token = make_token(nurse)
        engine.dispose()
        headers = {'Authorization': 'Bearer '+token}
        with socket.socket() as s:
            s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]
        base = f'http://127.0.0.1:{port}'
        log_path = Path(temp) / 'server.log'
        env = os.environ.copy()
        with log_path.open('w', encoding='utf-8') as log:
            server = subprocess.Popen([sys.executable, '-m', 'uvicorn', 'dashboard.run:app', '--host', '127.0.0.1',
                '--port', str(port), '--no-access-log', '--log-level', 'warning'], cwd=root, env=env, stdout=log, stderr=subprocess.STDOUT)
            try:
                with httpx.Client(base_url=base, timeout=30) as client:
                    for _ in range(120):
                        if server.poll() is not None:
                            raise RuntimeError('Server exited; see diagnostic below.')
                        try:
                            if client.get('/health', timeout=1).status_code == 200: break
                        except httpx.HTTPError: pass
                        time.sleep(.5)
                    else: raise RuntimeError('Server did not start.')
                process = psutil.Process(server.pid)
                def run_case(name, concurrency, count, path_fn, protected):
                    lat, first, sizes, failures, rss = [], [], [], [], []
                    stop = threading.Event()
                    def sample():
                        while not stop.is_set():
                            try: rss.append(process.memory_info().rss)
                            except psutil.Error: break
                            stop.wait(.025)
                    monitor = threading.Thread(target=sample, daemon=True)
                    cpu0 = process.cpu_times(); t0 = time.perf_counter(); monitor.start()
                    try:
                        with httpx.Client(base_url=base, timeout=30, headers=headers if protected else {},
                                          limits=httpx.Limits(max_connections=concurrency, max_keepalive_connections=concurrency)) as client:
                            def request(i):
                                t = time.perf_counter()
                                try:
                                    with client.stream('GET', path_fn(i)) as r:
                                        head = (time.perf_counter()-t)*1000
                                        body = r.read(); elapsed = (time.perf_counter()-t)*1000
                                        if r.status_code != 200: return (None, None, None, str(r.status_code))
                                        return (elapsed, head, len(body), None)
                                except httpx.HTTPError as e: return (None, None, None, type(e).__name__)
                            with cf.ThreadPoolExecutor(max_workers=concurrency) as pool:
                                for elapsed, head, size, error in pool.map(request, range(count)):
                                    if error: failures.append(error)
                                    else: lat.append(elapsed); first.append(head); sizes.append(size)
                    finally:
                        stop.set(); monitor.join()
                    wall = time.perf_counter()-t0; cpu1 = process.cpu_times()
                    cpu = (cpu1.user+cpu1.system)-(cpu0.user+cpu0.system)
                    result = {'case': name, 'concurrency': concurrency, 'requests': count,
                              'successful': len(lat), 'errors': len(failures), 'error_types': sorted(set(failures)),
                              'response': summary(lat), 'headers_received_ttfb_proxy': summary(first),
                              'median_decoded_body_bytes': statistics.median(sizes) if sizes else None,
                              'successful_requests_per_second': round(len(lat)/wall, 2),
                              'server_cpu_seconds': round(cpu, 3), 'server_mean_cpu_percent_one_core': round(cpu/wall*100, 2),
                              'server_peak_sampled_rss_mib': round(max(rss)/1024**2, 2) if rss else None}
                    print(json.dumps(result), flush=True); return result
                def vital_path(i):
                    return f'/patients/{ids[i%len(ids)]}/vitals?limit=50&skip=0'
                def activity_path(i):
                    return f'/patients/{ids[i%len(ids)]}/activities?limit=50&skip=0'
                with httpx.Client(base_url=base, headers=headers, timeout=30) as warm:
                    for i in range(10):
                        warm.get(vital_path(i)).raise_for_status(); warm.get(activity_path(i)).raise_for_status()
                    for path in ['/dashboard/', '/dashboard/_dash-layout', '/dashboard/assets/style.css', '/dashboard/assets/live.js']:
                        warm.get(path).raise_for_status()
                results = []
                for name, fn in [('vitals', vital_path), ('activities', activity_path)]:
                    for concurrency in [1, 12]:
                        results.append(run_case(name, concurrency, 120, fn, True))
                for name, path in [('dashboard_html','/dashboard/'),('dashboard_layout','/dashboard/_dash-layout'),
                                   ('dashboard_css','/dashboard/assets/style.css'),('dashboard_js','/dashboard/assets/live.js')]:
                    for concurrency in [1,12]:
                        results.append(run_case(name, concurrency, 60, lambda i,p=path:p, False))
                try: commit = subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()
                except (OSError,subprocess.CalledProcessError): commit = None
                output = {'label':args.label,'git_head':commit,'platform':platform.platform(),'python':platform.python_version(),
                          'patients':10,'vital_rows':50000,'activity_rows':5000,'results':results,
                          'limits':'Synthetic local single-worker HTTP tests; headers received is a TTFB proxy; dashboard HTML/layout/assets are not full browser rendering. CPU/RSS cover server process only. Warmed endpoints, not cold starts. Audit writes retained.'}
                target = root / 'docs' / f'performance_{args.label}_http.json'
                target.parent.mkdir(exist_ok=True); target.write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
                print(f'\nSaved: {target}')
            except Exception:
                log.flush(); print(log_path.read_text(encoding='utf-8',errors='replace')[-8000:],file=sys.stderr); raise
            finally:
                server.terminate()
                try: server.wait(timeout=10)
                except subprocess.TimeoutExpired: server.kill(); server.wait()


if __name__ == '__main__':
    main()
