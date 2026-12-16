# Benchmark Observatory

A read-only responsive dashboard and JSON API for actual benchmark aggregates. It never needs raw dataset files, individual ratings, customer IDs or video frames.

## Run locally

Collect the five result JSON files (`tracking.json`, `fashion.json`, `ranking.json`, `retail.json`, `spiking.json`) from the benchmark jobs or generate them with the commands in the individual project READMEs.

```sh
python dashboard/server.py --results results
# Visit http://127.0.0.1:8000
python -m unittest discover -s dashboard -v
```

API: `GET /healthz`, `GET /api/benchmarks`. Missing reports are shown as missing, not fabricated. Only the five explicitly named JSON files are served. This is a local read-only demo, not an authenticated public service.

## Docker

```sh
docker build -t benchmark-observatory .
docker run --rm -p 127.0.0.1:8000:8000 -v "$PWD/results:/reports:ro" benchmark-observatory
```

## Offline HTML

```sh
python dashboard/export.py --results results --out benchmark-report.html
```

Open the HTML locally; no server or CDN is required. CI assembles and uploads the standalone report after all data experiments succeed. It provides selectable metric charts, exact retail totals in tables, and the complete generated aggregate JSON. Timings depend on runner hardware. This is not a hosted online deployment.

## Acceptance coverage

CI checks real generated reports in Chromium at 1440, 390 and 320 CSS pixels, with light and dark themes. It selects the recommendation metric and spiking macro-F1, checks the actual retrieval images, detects page errors and horizontal overflow, and runs a container HTTP smoke test against all five reports. A passing run is required for verification.

## Portable evidence pack

The CI packages all five reports, standalone HTML and the trained offline digit demo. `manifest.json` identifies the generating source revision and run ID and records size and SHA-256 for each included report and demo. `check_package.py` verifies the exact archive allowlist and hashes. These detect corruption, not untrusted authorship. Confirm the linked CI conclusion. No raw test fixtures, source video, movie ratings or individual customer records are included.
