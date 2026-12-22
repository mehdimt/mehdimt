# Multi-Object Tracking Lab

**OpenCV · Kalman filtering · Data association**

A reproducible AI-assisted tracking study comparing anonymous moving-region association, local video rendering and MOT-format export.

[Verified interactive release](https://github.com/mehdimt/mehdimt/actions/runs/49796801544) · [Evaluation](../../EVALUATION.md) · [Data sources](../../DATA_SOURCES.md) · [All projects](../../README.md)

## Measured evidence

250 real video frames and 1,306 detected moving regions. Synthetic identity-agreement F1: greedy 0.8481, velocity 0.6597, Kalman **0.8747**. Real video is unlabeled; this synthetic diagnostic is not official IDF1, HOTA or MOTA.

## Architecture and evaluation

Video → MOG2 foreground regions → identical detections → greedy IoU, velocity or Kalman assignment → lifecycle and timing diagnostics. Motion-aware methods use gated global assignment; Kalman uses Joseph covariance updates. Known-identity synthetic stress tests include missing observations, false regions and location noise, with 0/15/30% dropout sensitivity.

## Reproduce from the repository root

Python 3.12; see [shared setup](../../REPRODUCE.md).

```sh
python -m pip install -r requirements-benchmarks.txt
python tools/dataio.py video --out data/video
python projects/tracking-lab/video_benchmark.py data/video/vtest.avi --out results/tracking.json
python projects/tracking-lab/stress_test.py --report results/tracking.json
python projects/tracking-lab/diagnostics.py results/tracking.json --out results/tracking-diagnostics.csv
python projects/tracking-lab/visualize.py data/video/vtest.avi --out results/preview.avi --frames 60
python -m unittest discover -s projects/tracking-lab -v
```

## Try the project

The local renderer reads the resulting MJPEG clip back and verifies frame count. Use authorized video only. CI deletes its preview and publishes aggregate evidence, not the footage. For authorized MOT detections run `python projects/tracking-lab/mot_export.py /path/to/det.txt --frames 600 --method kalman --out results/MOT17-XX.txt` (set actual length). Optional KITTI oracle-box diagnostic: `python projects/tracking-lab/kitti_association.py /path/to/label_02 --category Car`.

## Annotated evaluation (TrackEval integration)

Install the isolated evaluation dependency in a new virtual environment, then use locally authorized sequences:

```sh
python -m venv .venv-trackeval
.venv-trackeval/bin/python -m pip install -r projects/tracking-lab/requirements-trackeval.txt
.venv-trackeval/bin/python projects/tracking-lab/evaluate_mot.py /path/to/authorized/sequences --benchmark MOT17 --out results/annotated-mot.json
```

Each sequence directory must contain `seqinfo.ini`, `gt/gt.txt` and `det/det.txt`; the actual sequence length comes from its metadata. Greedy, velocity and Kalman methods receive identical detections. TrackEval calculates HOTA, DetA, AssA, CLEAR MOTA, IDF1 and identity switches. Outputs contain aggregate scores, configuration and source hashes, not raw annotations. Local subsets are unofficial evaluations. The CI fixture checks perfect tracking and a purposely missing detection with the real metric engine; **synthetic fixture outcomes are not official MOTChallenge results**. Official annotated results remain pending authorized data.

## Implementation

| File | Role |
| :--- | :--- |
| [tracker.py](tracker.py) | Greedy association |
| [motion_tracker.py](motion_tracker.py) | Velocity prediction |
| [kalman_tracker.py](kalman_tracker.py) | Kalman association |
| [video_benchmark.py](video_benchmark.py) | Public-video experiment |
| [stress_test.py](stress_test.py) | Synthetic diagnostics |
| [lifecycle.py](lifecycle.py) | Track lifetimes and gaps |
| [visualize.py](visualize.py) | Local overlay |
| [mot_export.py](mot_export.py) | MOT predictions |
| [evaluate_mot.py](evaluate_mot.py) | Annotated TrackEval adapter |
| [check_trackeval.py](check_trackeval.py) | Synthetic integration acceptance |

## Limitations and attribution

Not a trained person/vehicle detector. Region counts, latency and track lifetimes cannot establish identity accuracy. Obtain authorized KITTI/MOT data independently and run [TrackEval](https://github.com/JonathonLuiten/TrackEval) against corresponding annotations. Official annotated scores have not been measured. No original thesis implementation is claimed.
