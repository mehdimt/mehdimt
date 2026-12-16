# Spiking & Broad Learning Lab

**Neuromorphic-inspired computing · LIF dynamics · Offline inference**

A reproducible AI-assisted comparison of fixed spike-rate and random-feature models, with a portable trained digit classifier running in a browser.

[Verified interactive release](https://github.com/mehdimt/mehdimt/actions/runs/49796801544) · [Evaluation](../../EVALUATION.md) · [Data sources](../../DATA_SOURCES.md) · [All projects](../../README.md)

## Measured evidence

Historical five-holdout means: raw ridge 94.40%, broad random features 96.93%, LIF hybrid 96.71%. Gaussian noise accuracy: broad 92.36%, hybrid 93.42%; pixel dropout: broad 83.87%, hybrid 81.47%. These are condition-specific results, not universal superiority.

## Architecture and evaluation

8 × 8 pixels → fixed random projection → leaky integrate-and-fire simulation → spike rates and nonlinear enhancement → ridge readout. 1,797 real digits, five fixed stratified 75/25 holdouts, 128 LIF units. Includes LIF-only ablation, Gaussian noise and 20% pixel dropout, 4/8/16/24/48-step budget analysis. Reports accuracy, macro-F1, confusion matrices, firing rates and CPU time.

## Reproduce from the repository root

Python 3.12; see [shared setup](../../REPRODUCE.md).

```sh
python -m pip install -r projects/spiking-learning-lab/requirements.txt
python projects/spiking-learning-lab/experiment.py --out results/spiking.json
python projects/spiking-learning-lab/robustness.py --report results/spiking.json
python projects/spiking-learning-lab/step_sensitivity.py --report results/spiking.json
python projects/spiking-learning-lab/inference.py --method hybrid
python projects/spiking-learning-lab/export_portable.py --out results/digit-demo.html --fixtures results/digit-fixtures.json
node projects/spiking-learning-lab/check_portable.mjs results/digit-fixtures.json
python -m unittest discover -s projects/spiking-learning-lab -v
```

## Try the project

Open generated digit-demo.html locally and toggle pixels; no Python or internet needed at inference time. Do not publish digit-fixtures.json. CI verified JavaScript/Python predictions and decision scores on all 450 held-out queries and Chromium interaction.

## Implementation

| File | Role |
| :--- | :--- |
| [experiment.py](experiment.py) | Fixed-feature comparisons |
| [robustness.py](robustness.py) | Held-out perturbations |
| [step_sensitivity.py](step_sensitivity.py) | Simulation budget |
| [inference.py](inference.py) | Local digit inference |
| [export_portable.py](export_portable.py) | Trained offline HTML export |
| [portable.mjs](portable.mjs) | Browser inference |

## Limitations and attribution

The [scikit-learn digits subset](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html) derives from [UCI Optical Recognition](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits). Overlapping splits are descriptive, not independent samples. This is not the original BLS algorithm, thesis reproduction, spike-timing training or neuromorphic hardware. Binary drawings differ from grayscale training; decision scores are not probabilities.
