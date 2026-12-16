# Reproduce the engineering portfolio

**Verified interactive release:** [PR #3, all seven CI jobs passed](https://github.com/mehdimt/mehdimt/actions/runs/49796801544). Main merge 3df3f05 has identical source content.

## Setup

Clone the repository and use Python 3.12 and Node.js 24. From the repository root:

```sh
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements-benchmarks.txt -r projects/spiking-learning-lab/requirements.txt
python -m pip install torch==2.7.1 --index-url https://download.pytorch.org/whl/cpu
```

All input sources and terms are in [DATA_SOURCES.md](DATA_SOURCES.md). Download the datasets via tools/dataio.py. Dataset archives, trained model bundles and raw video are deliberately kept out of Git. For the exact per-project commands, see their individual READMEs.

| Project | Start here | Practical workflow |
| :--- | :--- | :--- |
| Tracking | [README](projects/tracking-lab/) | Real video benchmark; local annotated region preview; MOT export |
| Visual search | [README](projects/visual-search-lab/) | Train, export model, local image inference and HTTP API |
| Recommendation | [README](projects/ranking-lab/) | Compare ranking models and recommend movies for a new profile |
| Spiking learning | [README](projects/spiking-learning-lab/) | Clean/noise evaluation and local digit inference |
| Retail | [README](projects/business-analytics-lab/) | Reconcile sales, export monthly/cohort CSV, analyze forecasts |

## Tests and reports

Run Python unittest separately for each directory under projects (their local modules are not installed as one package). Use `node --test projects/ranking-lab/ranking.test.mjs` for JavaScript, and `python -m unittest discover -s dashboard -v` for the shared server/export. CI executes all actual experiments, browser acceptance and Docker runtime. See the [workflow](.github/workflows/portfolio.yml) for exact commands. Download the generated HTML, model bundle and aggregate reports from the latest successful run's Artifacts section while available; downloading may require a GitHub login. They are not a hosted public demo.

## Portable evidence pack

The observatory job generates `portfolio-evidence.zip` with five aggregate reports, standalone report HTML, offline digit demo and a manifest of SHA-256 hashes and CI revision. No raw test fixtures, video, individual ratings or customer IDs are included. Verify the run conclusion before using a pack as release evidence. Download from the `benchmark-observatory` artifact when available.

## Release boundary

Only merge a development branch after its required checks succeed. The last verified main revision remains usable while a proposed revision is tested. No official KITTI/MOTChallenge score, general-purpose CLIP search, production SLA, or commercial customer data is claimed.
