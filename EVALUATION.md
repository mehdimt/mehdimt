# Evaluation and evidence

This portfolio distinguishes runnable AI-assisted experiments from previous academic and professional work. Methods are not described as better without comparative evidence. All four public-data experiments, report export, HTTP tests and Docker build passed at [checkpoint 3d056de](https://github.com/mehdimt/mehdimt/actions/runs/49786249286).

## Verified prior baseline (checkpoint 3d056de)

| Task | Protocol | Result |
| :--- | :--- | :--- |
| Visual search | Fashion-MNIST, 1,000 test queries | Pixel P@10 0.7710 / AP@10 0.7208; gradient P@10 0.7353; ridge P@10 0.7735 / AP@10 0.7147 |
| Recommendation | Official MovieLens u1 split, 456 users | Hybrid nDCG@10 0.4101, item-CF 0.4085, SVD 0.4046, popularity 0.2606 |
| Recommendation | Global chronological split, 290 users, full metadata catalog | Popularity nDCG@10 0.2706, hybrid 0.2670, SVD 0.1274, item-CF 0.1176 |
| Tracking | Unlabeled OpenCV video | 250 decoded frames, 1,306 detected regions; no MOT accuracy claim |
| Retail | UCI Online Retail | 541,909 input rows; 541,907 accepted; 4,339 observed buyers with IDs; 2,704 buyers active in multiple months |

The CNN, adaptive ranking, stress test, forecasting and browser acceptance are subsequent experiments. See the latest commit-specific Actions run for their actual outcomes. The previous checkpoint's figures remain fixed historical evidence.

## Reproduction and interpretation

- Fixed splits/seeds and pinned direct dependencies; manifests hash downloaded inputs.
- Report validation and test outcomes separately from model quality.
- Runtime measurements are hardware dependent; no production SLA.
- Do not use the test split to select hyperparameters or compare results across incompatible protocols.
- No source video or customer-level records in public artifacts. Fashion-MNIST example images are small, attributed samples from the MIT-licensed dataset.
- Official MOTChallenge/KITTI evaluation is not claimed. Aggregate retail revenue is not profit; observed activity is not a validated churn model.

## Partial validation at c745aa7

[Run 49787360872](https://github.com/mehdimt/mehdimt/actions/runs/49787360872): CNN P@10 0.8337, AP@10 0.7897, query classification accuracy 0.858; synthetic Kalman identity-agreement F1 0.8747; retail backtest last-month WAPE 0.1815. MovieLens failed at certificate verification; combined browser acceptance was skipped. The new checkpoint retains certificate verification and adds tests, but requires fresh CI evidence.

## Checkpoint c0a6d45

[CI run 49789598635](https://github.com/mehdimt/mehdimt/actions/runs/49789598635): five data projects and JavaScript checks passed. Observatory failed at Chromium installation on Ubuntu 26.04, not at model evaluation. Ubuntu 24.04 is now pinned. Spiking mean accuracy across five overlapping holdouts: raw ridge 94.40%, broad random features 96.93%, LIF hybrid 96.71%. No original BLS or hardware-energy claim.

## Checkpoint 994775f

[CI run 49792145639](https://github.com/mehdimt/mehdimt/actions/runs/49792145639): all five public-data jobs and JavaScript checks passed, including the trained model bundle. Chromium passed 15 project/viewport combinations and real image rendering. Docker built successfully, but the first health request received a connection reset during startup; the runtime smoke test did not pass. The follow-up adds bounded readiness retries and container logs. The full workflow must pass before a release is verified.

## Verified checkpoint ad8e2d0 (2026-12-16)

[Run 49792709070](https://github.com/mehdimt/mehdimt/actions/runs/49792709070) passed all seven jobs, including the five real-data experiments, JavaScript checks, 15 Chromium project/viewport combinations and the running Docker container's health and five-report API checks. No failed test was removed. CNN precision@10 was 0.8337. On overlapping digit holdouts, broad features achieved 0.96933 clean / 0.92356 noisy / 0.83867 pixel-dropout accuracy, and the LIF hybrid achieved 0.96711 / 0.93422 / 0.81467 respectively. These are condition-specific results, not evidence of universal superiority or hardware efficiency.

## Verified interactive release — PR #3

[CI run 49796801544](https://github.com/mehdimt/mehdimt/actions/runs/49796801544) passed all seven jobs. Main merge 3df3f05 has the identical source tree. The actual trained CNN handled browser uploads at 390 and 1440 pixels; 19 visual-search unit tests passed. The exported LIF hybrid matched Python predictions and decision scores on 450 held-out images, and its offline browser interface passed acceptance. Previous evaluation [run 49795835821](https://github.com/mehdimt/mehdimt/actions/runs/49795835821) established a CNN precision improvement of 0.0627 with conditional paired bootstrap interval [0.0515975, 0.0751]. These are fixed-protocol results, not external-validation or hardware-energy claims.

## Verified semantic retrieval release — 7333b53

[Main CI run 49807014237](https://github.com/mehdimt/mehdimt/actions/runs/49807014237) passed all seven jobs after PR #7. The source now includes frozen CLIP image/text retrieval, FAISS exact and approximate indices, a static portfolio site build, and five independent source packs. This verifies the implementation and its checks; it does not establish a public Pages deployment or an official MOT benchmark. The new TrackEval adapter prepares local annotated evaluation and checks its metric integration against labeled synthetic fixtures. Results should be read from the exact successful run; authorized real annotated sequences are still required.
