# Public data and reproducibility

These AI-assisted portfolio experiments are distinct from previous academic work and private company systems. Raw datasets are fetched at execution time, not committed. CI artifacts contain aggregate results and download manifests (SHA-256, URL, size); do not infer official benchmark rankings or commercial deployment from these experiments.

| Project | Source | Terms and protocol |
|---|---|---|
| Tracking | [OpenCV sample video and tutorial](https://docs.opencv.org/4.x/d1/dc5/tutorial_background_subtraction.html) | Download the public sample from the upstream 4.11.0 tag; only anonymous aggregate moving-region diagnostics, no video redistribution. No annotated detection accuracy. |
| Optional tracking | [KITTI Tracking](https://www.cvlibs.net/datasets/kitti/eval_tracking_overview.php) | Registration and academic/noncommercial terms, CC BY-NC-SA 3.0. User obtains labels through the official portal. No automatic download or publication. Geiger, Lenz and Urtasun, CVPR 2012. |
| Visual search | [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist) | Zalando SE, MIT. Publisher MD5 verified for all four archives. Xiao, Rasul and Vollgraf (2017), Fashion-MNIST. Class-level relevance, independent train gallery and test queries. |
| Ranking | [MovieLens 100K](https://grouplens.org/datasets/movielens/100k/) | GroupLens research dataset; consult included README for terms, no redistribution. Harper and Konstan (2015), The MovieLens Datasets: History and Context, ACM TIIS. Official u1 split plus separate global chronological and train-observed-catalog analyses. |
| Analytics | [UCI Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail) | Chen, D. (2015), UCI, DOI 10.24432/C5BW33, CC BY 4.0. Aggregate data quality, monthly revenue and observed purchase cohorts; no customer-level output. |

Spiking learning: [scikit-learn load_digits](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html), 1,797 samples derived from [UCI Optical Recognition](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits). Bundled data, fixed stratified holdouts, aggregate results and trained demo only; raw test fixtures are not published.

Use the pinned direct dependencies in `requirements-benchmarks.txt`. Results are CPU measurements on the stated runner, not production SLAs. All benchmark methods and metrics have explicit limitations in the project READMEs.

Semantic search extension: frozen [OpenAI CLIP ViT-B/32](https://huggingface.co/openai/clip-vit-base-patch32) at revision `be35e1cf6ab51bb4daa2b1db53e9f543d4544b47`, safetensors only; research evaluation, no model weight redistribution. Fixed Fashion-MNIST subset separate from CNN benchmark.
