# Multi-object Tracking Lab

**Computer vision · Data association · Python**

A newly built, AI-assisted educational baseline inspired by the multi-object tracking and autonomous-driving interests described on [Mehdi's website](https://mehditalebi.com/). It is not the original SNN/BLS research implementation, a detector, or a KITTI benchmark result.

## Method

The tracker associates supplied bounding boxes (xyxy) to prior tracks using intersection over union (IoU), a deterministic greedy one-to-one assignment, and bounded missed-frame retention.

```mermaid
flowchart LR
  A[Frame detections] --> B[IoU candidate scores]
  C[Active tracks] --> B
  B --> D[Greedy assignment]
  D --> E[Update or create tracks]
  D --> F[Age unmatched tracks]
```

## Reproduce

From this directory, using Python 3.12 or later:

```sh
python tracker.py
python -m unittest -v
```

The example shows two synthetic moving objects, a changed detection order and a one-frame gap. The tests verify identity continuity in these simple cases, expiration, exclusivity and invalid input handling.

## Limitations

This deliberately transparent baseline uses no motion prediction, appearance features, trained detector, real video, Hungarian optimization, or external dataset. Fast motion and overlapping trajectories can cause identity switches. MOTA, IDF1 and HOTA are not reported because no annotated benchmark has been run. A research extension would compare this baseline with motion-aware association on an appropriately licensed dataset.

## Public-video experiment and improved tracker

The motion tracker uses constant-velocity box prediction and globally optimal gated assignment via SciPy. Compare it against the original greedy baseline on exactly the same detections from OpenCV's MOG2 foreground segmentation. This is moving-region tracking, not a learned person/vehicle detector; no accuracy claims on unlabeled footage.

From the repository root:

```sh
python -m pip install -r requirements-benchmarks.txt
python tools/dataio.py video --out data/video
python projects/tracking-lab/video_benchmark.py data/video/vtest.avi --out results/tracking.json
```

The report records decoded frames, moving-region detections, track IDs, association time and pipeline FPS. Fewer tracks does not necessarily mean better accuracy. No video or track-level records are published. To run optional KITTI association-only diagnostics, obtain training labels via the official registered KITTI portal and run:

```sh
python projects/tracking-lab/kitti_association.py /path/to/label_02 --category Car
```

Ground-truth boxes are supplied as oracle detections in randomized order; ground-truth IDs are used only for scoring. The identity agreement uses a global one-to-one assignment per sequence. Switch counts include reappearances. This is not official HOTA, MOTA or IDF1; see [TrackEval](https://github.com/JonathonLuiten/TrackEval) for official evaluation.

[Data sources and reproducibility](../../DATA_SOURCES.md)

## Extended experiment

The extended experiment adds a center/velocity Kalman filter with Joseph-form covariance update and IoU-gated global assignment. All three trackers receive identical foreground regions. No labels are available for the OpenCV sample; do not rank tracker quality by number of IDs or FPS alone.

See the [Benchmark Observatory](../../dashboard/) for interactive reports.

## Tracking protocol extensions

The reproducible seeded synthetic stress test (20 seeds) includes missed observations, false regions and location noise with known identities. Its identity-agreement F1 is a global matching diagnostic penalizing misses and false observations; it is not an official MOTChallenge metric. The real-video experiment remains unlabeled and does not establish accuracy.

```sh
python projects/tracking-lab/stress_test.py --report results/tracking.json
```

For an independently acquired, authorized MOTChallenge detection file, export predictions in standard MOT format (one-based frame, track ID, x/y/width/height, confidence and placeholders):

```sh
python projects/tracking-lab/mot_export.py /path/to/det.txt --frames 600 --method kalman --out results/MOT17-XX.txt
```

Set the actual frame count and detection confidence threshold for your sequence. Run [TrackEval's official evaluator](https://github.com/JonathonLuiten/TrackEval/blob/master/docs/MOTChallenge-Official/Readme.md) with the appropriate ground truth and dataset configuration. Neither official MOTChallenge nor KITTI scores have been measured by this repository's automated workflow.

## Additional evaluation

The stress test additionally reports sensitivity at 0%, 15% and 30% observation dropout using ten separate fixed seeds per condition (20–29), with mean and sample SD. These are synthetic diagnostics, not official MOT accuracy.

## Practical workflow

Run `python projects/tracking-lab/diagnostics.py results/tracking.json --out results/tracking-diagnostics.csv` for aggregate method comparisons. Reject reports where methods have unequal detection counts; report association latency per region without publishing video or track-level records. This is not a detection-accuracy benchmark.

## Release acceptance extensions

For a local, non-published motion-region visualization: `python projects/tracking-lab/visualize.py data/video/vtest.avi --out results/preview.avi --frames 60`. The program reads back the MJPEG output and checks the frame count. Use only video you are authorized to process. CI deletes its rendered clip and retains only aggregate validation metadata.

## Deeper evaluation

The real-video report now includes aggregate track lifetimes, observed-frame counts, singleton share and internal gaps. These describe the tracker output, not accuracy or ground-truth identity continuity.
