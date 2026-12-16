# Portfolio quickstart

[Profile](README.md) · [Reproduce](REPRODUCE.md) · [Evaluation](EVALUATION.md) · [Data provenance](DATA_SOURCES.md)

## First visit

1. Open the [latest fully verified evidence-pack run](https://github.com/mehdimt/mehdimt/actions/runs/49797649418).
2. Download benchmark-observatory, extract portfolio-evidence.zip, and open index.html for all five reports. Open digit-demo.html to try the trained offline classifier. GitHub login may be required and artifacts expire.
3. For CNN image upload, follow the visual-search guide to load the trusted fashion-model-bundle and run the local API.
4. Try the local [movie recommendation interface](projects/ranking-lab/#interactive-recommendation-demo) using the authorized MovieLens archive; no raw rating data is published.
5. Check manifest.json and the linked CI run for the source revision and hashes. Do not compare results across incompatible protocols.

| Project | What to inspect |
| :--- | :--- |
| [Deep Visual Search](projects/visual-search-lab/) | PyTorch · Computer vision · Image retrieval · Local REST API |
| [Spiking & Broad Learning Lab](projects/spiking-learning-lab/) | Neuromorphic-inspired computing · LIF dynamics · Offline inference |
| [Recommendation & Ranking Lab](projects/ranking-lab/) | Personalization · BPR · Matrix factorization · Offline evaluation |
| [Multi-Object Tracking Lab](projects/tracking-lab/) | OpenCV · Kalman filtering · Data association |
| [Retail Business Intelligence Lab](projects/business-analytics-lab/) | Financial integrity · Customer analytics · RFM · Forecasting · SQL |

Each project guide includes measured evidence, architecture, exact reproduction commands, implementation links and limitations. These are AI-assisted engineering experiments, not prior academic publications or private commercial work.
