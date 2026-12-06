# Performance results

| Metric | Before | After | Reduction |
|---|---:|---:|---:|
| Model loading mean | 0.10428 ms | 0.006309 ms | 93.95% |
| Dashboard query median | 1.40205 ms | 1.18360 ms | 15.58% |
| Risk report service median | 3.3265 ms | 0.99315 ms | 70.14% |
| Risk report API median | 16.4121 ms | 13.6344 ms | 16.92% |
| Public asset size | 3744 bytes | 1584 bytes | 57.69% |
| Single-concurrency vitals HTTP median | 11.386 ms | 5.773 ms | 49.30% |

Changes include SQLite WAL and busy timeout, bounded model caching, selective JSON decoding, public asset compression and deferred charts. Other responses use no-store. All 12 performance tests passed.

These are earlier local synthetic benchmarks, not measurements of the final patched build. Browser benchmarks preceded alert integration. Concurrent latency varies; production scalability is unverified. Raw results are in performance_*.json.
