"""Compare real Chromium dashboard loading on the original and optimized builds."""
import json
import os
import secrets
import socket
import statistics
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile
from contextlib import contextmanager
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BASELINE = '54a9299'
TRIALS = 5


def free_port():
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]


@contextmanager
def server(source, temporary, label):
    port = free_port()
    env = os.environ.copy()
    env.update(DATABASE_URL='sqlite:///' + (temporary / f'{label}.sqlite').as_posix(),
               JWT_SECRET_KEY=secrets.token_hex(32))
    # Do not use an existing application database or inherited project imports.
    env.pop('PYTHONPATH', None)
    for args in [
        ['-c', 'from app.database import Base, engine; import app.models, app.risk_models; Base.metadata.create_all(engine)'],
        ['-m', 'scripts.seed_demo'],
        ['-m', 'scripts.seed_dashboard'],
    ]:
        subprocess.run([sys.executable, *args], cwd=source, env=env, check=True)
    base = f'http://127.0.0.1:{port}'
    log_path = temporary / f'{label}_server.log'
    with log_path.open('w', encoding='utf-8') as log:
        proc = subprocess.Popen(
            [sys.executable, '-m', 'uvicorn', 'dashboard.run:app',
             '--host', '127.0.0.1', '--port', str(port), '--log-level', 'warning'],
            cwd=source, env=env, stdout=log, stderr=subprocess.STDOUT)
        try:
            deadline = time.monotonic() + 45
            while time.monotonic() < deadline:
                if proc.poll() is not None:
                    raise RuntimeError(f'{label} server exited early')
                try:
                    with urllib.request.urlopen(base + '/health', timeout=2) as response:
                        if response.status == 200:
                            break
                except OSError:
                    time.sleep(0.2)
            else:
                raise RuntimeError(f'{label} server did not start')
            yield base
        except Exception:
            log.flush()
            print(log_path.read_text(encoding='utf-8', errors='replace')[-6000:])
            raise
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()


def trial(browser, base, label, index, evidence):
    context = browser.new_context(viewport={'width': 1440, 'height': 1000})
    try:
        page = context.new_page()
        page.set_default_timeout(45000)
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        start = time.perf_counter()
        response = page.goto(base + '/dashboard/', wait_until='load')
        assert response is not None and response.ok
        page.locator('#login').wait_for(state='visible')
        ready_ms = (time.perf_counter() - start) * 1000
        page.wait_for_function('performance.getEntriesByType("navigation")[0].loadEventEnd > 0')
        nav = page.evaluate('''() => {
            const n = performance.getEntriesByType('navigation')[0];
            return {ttfb_ms: n.responseStart - n.requestStart,
                    dom_content_loaded_ms: n.domContentLoadedEventEnd,
                    load_event_ms: n.loadEventEnd};
        }''')
        deferred_initially = page.locator('#pressure-graph').count() == 0
        assert deferred_initially == (label == 'after')
        page.locator('#username').fill('demo_nurse')
        page.locator('#password').fill('Demo-nurse-ChangeMe!')
        start = time.perf_counter()
        page.locator('#login').click()
        page.wait_for_function('''() => {
            const vital = document.querySelector('#systolic');
            const pressure = document.querySelector('#pressure-graph .js-plotly-plot');
            const pulse = document.querySelector('#pulse-graph .js-plotly-plot');
            const activity = document.querySelector('#activity-graph .js-plotly-plot');
            return vital && vital.textContent.trim() === '151' &&
                pressure && pressure.data && pressure.data.length === 2 &&
                pulse && pulse.data && pulse.data.length === 1 &&
                activity && activity.data && activity.data.length === 1;
        }''')
        charts_ms = (time.perf_counter() - start) * 1000
        if index == TRIALS:
            page.screenshot(path=str(evidence / f'performance_browser_{label}.png'), full_page=True)
            page.locator('#risk-generate').click()
            page.wait_for_function('''() => {
                const status = document.querySelector('#risk-status');
                return status && status.textContent.includes('Assessment saved');
            }''')
            page.wait_for_function('''() => {
                const graph = document.querySelector('#risk-trend .js-plotly-plot');
                return graph && graph.data && graph.data.length === 1;
            }''')
        page.locator('#logout').click()
        page.wait_for_function('''() => {
            const vital = document.querySelector('#systolic');
            const message = document.querySelector('#login-message');
            return vital && vital.textContent.trim() === String.fromCharCode(8212) &&
                message && message.textContent.includes('Signed out');
        }''')
        if label == 'after':
            page.locator('#pressure-graph').wait_for(state='detached')
        result = {**nav, 'login_controls_ready_ms': ready_ms,
                  'login_to_rendered_charts_ms': charts_ms,
                  'initial_graphs_deferred': deferred_initially,
                  'monitoring_charts_verified': True, 'logout_verified': True,
                  'risk_generation_verified': index == TRIALS,
                  'page_errors': errors}
        return result
    finally:
        context.close()


def run():
    evidence = ROOT / 'evidence'
    evidence.mkdir(exist_ok=True)
    results = {}
    metrics = ('ttfb_ms', 'dom_content_loaded_ms', 'load_event_ms',
               'login_controls_ready_ms', 'login_to_rendered_charts_ms')
    with tempfile.TemporaryDirectory(prefix='healthtrack_browser_') as temp:
        temporary = Path(temp)
        archive = temporary / 'baseline.zip'
        baseline_dir = temporary / 'baseline'
        baseline_dir.mkdir()
        subprocess.run(['git', 'archive', '--format=zip', '--output=' + str(archive), BASELINE],
                       cwd=ROOT, check=True)
        with zipfile.ZipFile(archive) as zipped:
            zipped.extractall(baseline_dir)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            try:
                version = browser.version
                for label, source in [('before', baseline_dir), ('after', ROOT)]:
                    with server(source, temporary, label) as base:
                        samples = []
                        for index in range(1, TRIALS + 1):
                            sample = trial(browser, base, label, index, evidence)
                            samples.append(sample)
                            print(label, index, json.dumps(sample), flush=True)
                        results[label] = {'trials': samples, 'median_ms': {
                            metric: round(statistics.median(s[metric] for s in samples), 3)
                            for metric in metrics}}
            finally:
                browser.close()
    improvement = {metric: round(100 * (1 - results['after']['median_ms'][metric] /
                                          results['before']['median_ms'][metric]), 2)
                   if results['before']['median_ms'][metric] else None for metric in metrics}
    output = {'baseline_commit': BASELINE, 'chromium_version': version,
              'trials_per_build': TRIALS, 'fresh_browser_context_per_trial': True,
              'data': 'Fictional seeded demo records; isolated SQLite database per build',
              'before': results['before'], 'after': results['after'],
              'median_reduction_percent': improvement,
              'caveat': 'Sequential local headless Chromium trials; login includes authentication and live-data arrival, not just graph drawing. Browser cache hit rates and production performance are not measured.'}
    destination = ROOT / 'docs' / 'performance_browser_results.json'
    destination.write_text(json.dumps(output, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'before': results['before']['median_ms'],
                      'after': results['after']['median_ms'],
                      'median_reduction_percent': improvement}, indent=2))
    print('Saved:', destination)


if __name__ == '__main__':
    run()
