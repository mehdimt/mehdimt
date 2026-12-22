# Changelog

## Unreleased

- Add an isolated TrackEval adapter for authorized MOT annotations, aggregate provenance, strict summary parsing, and CI acceptance using perfect and deliberately degraded synthetic observations. Keep official real-data results explicitly pending.
- Point profile and evidence documentation to the verified PR #7 main checkpoint.

- Export five independently importable project source snapshots with SHA-256 manifests, project-specific unit-check workflows and exact reproduction instructions.

- Build a static portfolio landing page from verified evidence; test its navigation and offline demos; add an explicit, main-only Pages deployment workflow.

- Add research-only frozen CLIP image/text retrieval and exact/HNSW FAISS evaluation, index unit tests, fixed-subset provenance and dashboard text-query examples.

- Add a local real-MovieLens recommendation API and responsive catalog/preference interface, strict request validation, unit tests, real-data HTTP/browser parity checks, and direct demo navigation in the profile.

- Consolidate all five project READMEs into consistent case-study guides, remove stale baseline-only descriptions, and add a reviewer quickstart.

- Streamline the profile around five projects, measured evidence and verified demos. Add a portable evidence archive with source revision, run identity, hash manifest and exact allowlist checks.

## Verified interactive release — 3df3f05

[PR #3 CI](https://github.com/mehdimt/mehdimt/actions/runs/49796801544) passed seven jobs; the merge tree is identical. Actual CNN browser inference and Python/JavaScript parity on 450 held-out examples are verified.

- Add an actual-model browser search interface and portable offline LIF digit inference with Python/JavaScript parity and Chromium acceptance.

- Add track lifecycle diagnostics, paired per-class retrieval bootstrap, recommendation novelty/exposure/diversity, LIF simulation-budget sensitivity, and aggregate RFM analysis. Expose reports in the observatory and extend acceptance checks.

- Exercise real trained image inference over HTTP, render and decode a local tracking clip, validate cold/warm recommendation profiles, add local digit inference, and expose purchase cohorts and noise robustness in the browser.
- Keep the verified main checkpoint intact until pull-request checks pass.

## Verified baseline — ad8e2d0

All seven jobs passed on 2026-12-16, including 15 browser combinations and Docker runtime. See [CI evidence](https://github.com/mehdimt/mehdimt/actions/runs/49792709070).


- Add local image inference HTTP API, train-only new-profile recommendation CLI, spiking noise/dropout evaluation, tracking aggregate CSV and cohort CSV, with automated tests.

- Pin Ubuntu 24.04 for Playwright compatibility; preserve browser acceptance.
- Add a minimal versioned profile identity asset and integrate all five studies in the observatory.
- Export and reload a numerical CNN model bundle; verify inference using a held-out query.
- Add BPR as the sixth recommendation method and a LIF-only spiking ablation.
- Improve metric selector accessibility and test real interactions at three viewport widths.
- Expose tracking dropout sensitivity and retail forecast comparisons in the report.
- Build and run the Docker image, checking the health endpoint and all five reports.

See [evaluation evidence](EVALUATION.md) and [CI history](https://github.com/mehdimt/mehdimt/actions). Unreleased changes do not imply a verified release.
