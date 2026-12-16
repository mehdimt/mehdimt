# Spiking & Broad Learning Lab

**Neuromorphic-inspired computing · Random-feature learning · Reproducible ML**

A new AI-assisted experiment motivated by Mehdi Talebi's interest in SNN and broad learning. It is not a reproduction of his thesis, a published paper, or the original BLS algorithm.

## Experiment
Compare three fixed feature maps: raw pixels with ridge classification; broad random features with nonlinear enhancement nodes; and a leaky integrate-and-fire (LIF) reservoir with spike-rate and enhancement features. All maps feed the same ridge classifier. We use 1,797 real 8×8 handwritten digit images bundled with scikit-learn, derived from the UCI Optical Recognition dataset. Five fixed stratified 75/25 splits, no test-set tuning. Report accuracy, macro-F1, confusion matrices, mean and sample SD, runtime and firing rates. Splits overlap, so SD is descriptive rather than an independent-sample confidence interval.

```mermaid
flowchart LR
 A[64 normalized pixels] --> B[Random projection]
 B --> C[LIF dynamics: 24 steps]
 C --> D[Spike rates]
 D --> E[Nonlinear enhancement]
 A --> F[Concatenate features]
 D --> F
 E --> F
 F --> G[Ridge classifier]
```

## Run
From repository root, Python 3.12:

```sh
python -m pip install -r projects/spiking-learning-lab/requirements.txt
python -m unittest discover -s projects/spiking-learning-lab -v
python projects/spiking-learning-lab/experiment.py --out results/spiking.json
```

Dataset and reference: [scikit-learn load_digits](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html), [UCI Optical Recognition](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits). No raw data redistribution. The bundled subset is resplit for this study; not the original UCI train/test protocol. No spike-timing learning, event camera, neuromorphic hardware, energy measurements, or original BLS reproduction. Accuracy is only reported after execution. Results are available in the CI artifact.

## Reusable engineering and evaluation

An additional LIF-only ablation uses the 128 spike-rate features without raw pixels or nonlinear enhancement nodes. Compare all four methods on identical splits to assess the contribution of the hybrid feature composition. Earlier three-method results are preserved as historical evidence.

## Practical workflow

Run `python projects/spiking-learning-lab/robustness.py --report results/spiking.json` for held-out Gaussian noise (sigma 0.15) and 20% random pixel dropout. Fit on clean training data only, compare all four methods on identical perturbed samples over the same five fixed splits. Descriptive robustness results, not hardware or energy evidence.

## Release acceptance extensions

`python projects/spiking-learning-lab/inference.py --method hybrid` runs the classifier on the first held-out digit; pass `--image` with a JSON 8×8 pixel array in [0,16] for a local query. Decision scores are not probabilities. This retrains a fixed-seed baseline on the training subset.

## Deeper evaluation

A fixed 4/8/16/24/48-step LIF budget comparison refits the same classifier at each budget on five identical splits; reports accuracy, spike rates and CPU feature time. No selection using test results and no energy claims.

## Portable offline inference

Run `python projects/spiking-learning-lab/export_portable.py --out results/digit-demo.html --fixtures /tmp/digit-fixtures.json`, then `node projects/spiking-learning-lab/check_portable.mjs /tmp/digit-fixtures.json`. The test compares Python and JavaScript predictions and decision scores on 450 held-out examples. Open the generated HTML offline to draw binary digits. Its example is synthetic; raw test fixtures stay local and must not be published. CI uploads the standalone HTML and aggregate reports, and tests the demo in Chromium.
