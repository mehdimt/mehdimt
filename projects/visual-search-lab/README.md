# Visual Product Search Lab

**Image retrieval · Feature engineering · Python**

A new AI-assisted educational prototype aligned with visual similarity search and intelligent product discovery on [Mehdi's portfolio](https://mehditalebi.com/). It works directly with small RGB pixel arrays rather than preassigned similarity scores.

## Pipeline

RGB image → 2×2 spatial cells → joint RGB histograms → L2 normalization → cosine ranking → deterministic top-k.

![Synthetic visual-search example](example.svg)

The image illustrates the synthetic demonstration: matching red/blue layout ranks above a partial match and a reversed layout. No product photography or private catalog is used.

## Reproduce

```sh
python search.py
python -m unittest -v
```

Python 3.12+, no external dependencies. The example uses generated color swatches. Tests cover ordering, spatial sensitivity, ties, normalization, top-k and invalid inputs.

## Limitations

Color histograms are not semantic image embeddings. Lighting, background, scale and viewpoint can alter rankings; identical colors do not imply identical products. There is no trained model, image-file decoder, external image corpus or vector index. This is a transparent baseline for future comparison with learned embeddings and retrieval evaluation.

## Real-image retrieval benchmark

Compare raw-pixel cosine retrieval with spatial unsigned gradient histograms on real Fashion-MNIST clothing images. Gallery: 1,000 per class from training (10,000). Queries: 100 per class from test (1,000). Fixed seeds 42/43. No query appears by split index in the gallery, no fitting on query labels. Category relevance, not exact SKU matching. Report precision@10, recall@10, hit rate and truncated AP normalized by min(10, number relevant), averaged across queries.

```sh
python -m pip install -r requirements-benchmarks.txt
python tools/dataio.py fashion --out data/fashion
python projects/visual-search-lab/fashion_benchmark.py data/fashion --out results/fashion.json
```

Run from repository root. This is a classical feature baseline; learned embeddings, product identity datasets, FAISS and a user-facing upload interface remain future extensions.

[Data sources and reproducibility](../../DATA_SOURCES.md)

## Extended experiment

The extended benchmark fits a regularized linear class-score embedding on 20,000 training images (2,000 per class), disjoint from the 10,000 gallery images and 1,000 test queries. Fixed alpha=10, seed 44. It uses training category labels and therefore is a supervised category retrieval baseline, not a generic semantic or deep embedding.

See the [Benchmark Observatory](../../dashboard/) for interactive reports.

## Deep learning: trained CNN and retrieval examples

The CNN is trained from scratch, on CPU, using PyTorch and Fashion-MNIST. It has two convolutional blocks and a 64-dimensional embedding. The 20,000-image fitting pool used in the linear baseline is divided into 18,000 training and 2,000 validation images; the checkpoint with the lowest validation loss is selected. Gallery and held-out queries are unchanged (10,000 / 1,000). The test query labels are used only for evaluation. Five fixed epochs, AdamW, seed 46, CPU deterministic algorithms. The model learns class labels; it is not CLIP, a general-purpose product embedding, or exact-SKU search.

```sh
python -m pip install -r requirements-benchmarks.txt
python -m pip install torch==2.7.1 --index-url https://download.pytorch.org/whl/cpu
python tools/dataio.py fashion --out data/fashion
python projects/visual-search-lab/fashion_benchmark.py data/fashion --out results/fashion.json
python projects/visual-search-lab/deep_retrieval.py data/fashion --report results/fashion.json
```

The report includes validation history, training time, parameter count, held-out classification accuracy and retrieval metrics, plus one preselected query per category with its five actual nearest gallery images. Images: Fashion-MNIST, copyright 2017 Zalando SE, MIT license; [dataset and license](https://github.com/zalandoresearch/fashion-mnist). Image examples are generated into CI artifacts, not checked into Git. Results depend on the tested environment. No claim of superiority until comparison results are measured.

## Additional evaluation

The CNN report additionally includes a ten-class confusion matrix and per-class accuracy for the fixed 1,000-query test set. These are classification diagnostics, not exact-SKU retrieval accuracy.

## Reusable engineering and evaluation

The CI trains the CNN, exports a versioned numeric NPZ model and gallery, reloads it and runs inference on an independent test query. Add `--bundle vision-model` to the training command, then run `python projects/visual-search-lab/search_image.py vision-model query.png --k 5`. Use a 28×28 grayscale image. Only load trusted CI bundles: hashes detect corruption, not malicious authorship. No pickle deserialization. The bundle contains licensed Fashion-MNIST images; attribution is in its manifest. This is not a generic product-photo model.

## Practical workflow

Run `python projects/visual-search-lab/inference_api.py vision-model` for a loopback-only JSON API. POST `/v1/search` with `pixels` (784 integers 0–255) and optional `k` (1–20); GET `/healthz`. The service loads the trusted bundle once, bounds request size and validates pixel types. Tests cover the HTTP contract; model inference is independently verified by the training workflow. Local demo only; not production authentication or arbitrary-photo retrieval.

## Release acceptance extensions

`check_live_api.py vision-model data/fashion --report results/fashion.json` exercises the HTTP API with the actual reloaded model and a real held-out query, verifies the same results as direct inference, and rejects invalid pixels. This complements the mocked HTTP contract tests.

## Deeper evaluation

The CNN-versus-pixel comparison includes per-class precision@10 on the same held-out queries and a paired 1,000-replicate category-stratified bootstrap interval for the precision difference. Conditional on the fixed trained model and gallery, not external-validation uncertainty.

## Interactive local inference

After obtaining the trusted `vision-model` bundle, run `python projects/visual-search-lab/inference_api.py vision-model` and open `http://127.0.0.1:8001/`. Upload a 28 × 28 PNG, choose the number of matches, and inspect actual returned images. The service is loopback-only. CI exercises the browser using a held-out test PNG and the actual model at two viewport widths.
