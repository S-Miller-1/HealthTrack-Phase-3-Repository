# Performance optimization and evidence

Earlier controlled synthetic benchmarks restored with the integrated source; not new measurements of the final patched build.

| Metric | Before | After | Change |
|---|---:|---:|---:|
| Model loading mean | 0.10428 ms | 0.006309 ms | 93.95% reduction |
| Dashboard query median | 1.40205 ms | 1.18360 ms | 15.58% reduction |
| Risk report service median | 3.3265 ms | 0.99315 ms | 70.14% reduction |
| Risk report API median | 16.4121 ms | 13.6344 ms | 16.92% reduction |
| Public asset transfer size | 3744 bytes | 1584 bytes | 57.69% reduction |
| Single-concurrency vitals HTTP median | 11.386 ms | 5.773 ms | 49.30% reduction |

Implementation: SQLite WAL and busy timeout, bounded model cache, selective risk JSON decoding, public-asset-only compression/cache headers, no-store for other responses, deferred monitoring graphs. Twelve additional optimization tests passed in the 66-test Windows run. Benchmark JSON, scripts and browser screenshots are retained. Benchmarks use fictional data and local hardware; concurrent latency remains variable and results do not establish production scalability. Browser benchmarks preceded alert integration and are not evidence of final-build speed. See performance_* JSON files for trial details and workload definitions.
