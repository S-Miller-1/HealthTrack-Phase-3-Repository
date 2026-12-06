# Performance results

The following results compare local benchmarks taken before and after performance changes.

| Metric | Before | After | Reduction |
|---|---:|---:|---:|
| Model loading mean | 0.10428 ms | 0.006309 ms | 93.95% |
| Dashboard query median | 1.40205 ms | 1.18360 ms | 15.58% |
| Risk report service median | 3.3265 ms | 0.99315 ms | 70.14% |
| Risk report API median | 16.4121 ms | 13.6344 ms | 16.92% |
| Public asset size | 3744 bytes | 1584 bytes | 57.69% |
| Single-concurrency vitals HTTP median | 11.386 ms | 5.773 ms | 49.30% |

The changes included SQLite WAL mode and a busy timeout, bounded model caching, selective JSON decoding, compression of public assets and deferred chart rendering. Other responses use the no-store cache policy. All 12 performance tests passed.

These benchmarks used local synthetic data and were recorded before the final patched build. The browser measurements also preceded alert integration. They show improvements under the tested conditions, but do not establish production capacity or scalability. The raw benchmark results are saved in the performance_*.json files in this folder.
