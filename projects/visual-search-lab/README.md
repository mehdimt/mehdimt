# Deep Visual Search

**PyTorch · Computer vision · Image retrieval · Local REST API**

A reproducible, AI-assisted Fashion-MNIST category retrieval system with trained CNN embeddings, reusable model files and an actual image-upload interface.

[Verified interactive release](https://github.com/mehdimt/mehdimt/actions/runs/49796801544) · [Evaluation](../../EVALUATION.md) · [Data sources](../../DATA_SOURCES.md) · [All projects](../../README.md)

## Measured evidence

CNN precision@10 **83.37%**, compared with pixels 77.10%, ridge 77.35% and gradient 73.53%. Paired bootstrap difference 6.27 percentage points (approximately 5.16–7.51). Query classification accuracy 85.8%.

## Architecture and evaluation

Independent train / validation images → two convolutional blocks → 64-dimensional normalized embedding → cosine top-k against a fixed gallery → local API and browser. The split uses 18,000 training, 2,000 validation, 10,000 gallery and 1,000 test images. Five fixed AdamW epochs; choose checkpoint by validation loss, not test labels.

## Reproduce from the repository root

Python 3.12; see [shared setup](../../REPRODUCE.md).

```sh
python -m pip install -r requirements-benchmarks.txt
python -m pip install -r projects/visual-search-lab/requirements-semantic.txt
python -m pip install torch==2.7.1 --index-url https://download.pytorch.org/whl/cpu
python tools/dataio.py fashion --out data/fashion
python projects/visual-search-lab/fashion_benchmark.py data/fashion --out results/fashion.json
python projects/visual-search-lab/deep_retrieval.py data/fashion --report results/fashion.json --bundle vision-model
python projects/visual-search-lab/retrieval_analysis.py data/fashion vision-model --report results/fashion.json
python projects/visual-search-lab/inference_api.py vision-model
python -m unittest discover -s projects/visual-search-lab -v
```

## Try the project

Open http://127.0.0.1:8001/ and upload a 28 × 28 PNG. CLI: `python projects/visual-search-lab/search_image.py vision-model query.png --k 5`. POST `/v1/search` accepts 784 grayscale integers and optional k; GET `/healthz`. Local loopback-only service. CI checks the actual reloaded model through HTTP and Chromium on desktop and mobile, and passed 19 unit tests in the verified interactive release.

## Implementation

| File | Role |
| :--- | :--- |
| [fashion_benchmark.py](fashion_benchmark.py) | Pixel, gradient and ridge baselines |
| [deep_retrieval.py](deep_retrieval.py) | Training, validation and embeddings |
| [model_bundle.py](model_bundle.py) | Numeric NPZ model export and inference |
| [inference_api.py](inference_api.py) | Local inference API |
| [search_ui.html](search_ui.html) | Image-upload interface |
| [retrieval_analysis.py](retrieval_analysis.py) | Per-class analysis and paired bootstrap |
| [MODEL_CARD.md](MODEL_CARD.md) | Model scope and limitations |

## Limitations and attribution

Fashion-MNIST (Zalando SE, 2017, MIT). Category relevance is not exact SKU matching. The 28 × 28 grayscale domain does not validate arbitrary photos or production search. The paired interval is conditional on the fixed model and gallery. Only load trusted CI bundles; hashes detect corruption, not malicious authorship. The original [synthetic color baseline](search.py) remains available; [its illustration](example.svg) is not a CNN output. No private catalog is used.

## CLIP and FAISS research extension

Install `requirements-semantic.txt` after the existing CPU PyTorch environment. Run `python projects/visual-search-lab/clip_benchmark.py data/fashion --report results/fashion.json`. Frozen OpenAI CLIP ViT-B/32 is loaded from a pinned safetensors revision, no remote code. A distinct balanced 1,000-image gallery and 200 independent test queries compare pixel cosine, exact FAISS inner-product and HNSW approximate retrieval; 10 fixed English prompts test text-to-image retrieval. Report precision and exact-neighbor overlap, exact cosine parity and runner-specific latency. No new scores are claimed before CI. [Model card](https://huggingface.co/openai/clip-vit-base-patch32), [pinned revision](https://huggingface.co/openai/clip-vit-base-patch32/tree/be35e1cf6ab51bb4daa2b1db53e9f543d4544b47). Research-only benchmark, not public CLIP inference or generic product search.
