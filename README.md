# Visualizations for ClickBench#3571

Exploration for https://github.com/ClickHouse/ClickBench/issues/3571 (radar charts of the per-query results, history as an animation and as a cylinder).

Data: the ClickBench repository at commit dbf9d4de (versions/results, hardware/results, clickhouse-cloud/results, data.generated.js). Times are hot runs (the minimum of the runs after the first) unless a file says otherwise; a ratio is (0.01 + t) / (0.01 + best), as on the ClickBench pages.

| File | What it is |
|---|---|
| hardware-radar.png | Four generations of AMD EPYC on AWS relative to c5a.24xlarge, and percentile bands over all machines |
| clickhouse-history-radar.mp4 / .gif | 207 ClickHouse releases, 2012 to 2026, as an animated radar of the 43 hits queries |
| clickhouse-history-vase.mp4 / .gif / .png | The same releases stacked as a cylinder (height: release date) |
| clickhouse-history-fabric.png | All 349 queries of the versions benchmark on all releases |
| clickhouse-cloud-spirals.mp4 / .gif / .png | ClickHouse Cloud, daily runs on AWS, GCP and Azure, as climate-spiral-style plots |
| interactive/history3d.html | Interactive 3D cylinder, all 11 datasets of the versions benchmark: https://pastila.nl/?cafebabe/0d4badfcb203d5592dd85ea184bfaeb0.html.gz |
| interactive/radar.html | Interactive radar with percentile bands and a PCA map, hardware and systems: https://pastila.nl/?cafebabe/07315aa252fe731e91ef5be42832c490.html.gz |
| scripts/ | The scripts that make all of the above (Python with matplotlib, plain JavaScript) |
