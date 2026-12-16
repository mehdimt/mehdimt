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

## Limitations and attribution

Not a trained person/vehicle detector. Region counts, latency and track lifetimes cannot establish identity accuracy. Obtain authorized KITTI/MOT data independently and run [TrackEval](https://github.com/JonathonLuiten/TrackEval) against corresponding annotations. Official annotated scores have not been measured. No original thesis implementation is claimed.
