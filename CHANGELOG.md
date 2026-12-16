# Changelog

## Unreleased

- Add local image inference HTTP API, train-only new-profile recommendation CLI, spiking noise/dropout evaluation, tracking aggregate CSV and cohort CSV, with automated tests.

- Pin Ubuntu 24.04 for Playwright compatibility; preserve browser acceptance.
- Add a minimal versioned profile identity asset and integrate all five studies in the observatory.
- Export and reload a numerical CNN model bundle; verify inference using a held-out query.
- Add BPR as the sixth recommendation method and a LIF-only spiking ablation.
- Improve metric selector accessibility and test real interactions at three viewport widths.
- Expose tracking dropout sensitivity and retail forecast comparisons in the report.
- Build and run the Docker image, checking the health endpoint and all five reports.

See [evaluation evidence](EVALUATION.md) and [CI history](https://github.com/mehdimt/mehdimt/actions). Unreleased changes do not imply a verified release.
