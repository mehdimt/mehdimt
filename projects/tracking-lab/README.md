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
