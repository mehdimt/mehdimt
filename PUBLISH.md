# Publish a verified static portfolio

The Portfolio checks workflow builds a static site from the actual aggregate evidence ZIP and tests its navigation and offline inference in Chromium. It does not expose a server or publish individual customer records, MovieLens ratings, raw test fixtures, video, or CLIP weights.

## Enable GitHub Pages (repository administrator)

1. Open [repository Pages settings](https://github.com/mehdimt/mehdimt/settings/pages).
2. Under Build and deployment → Source, select GitHub Actions.
3. Once the changes are merged and a main-branch Portfolio checks run succeeds, copy its numeric run ID.
4. Open Actions → Publish verified portfolio site → Run workflow on main, and enter the run ID.
5. The deployment job will report the actual public URL after success.

The manual workflow validates that the source run succeeded on main for portfolio.yml, checks the evidence manifest against its SHA and run ID, and deploys only the static allowlist. It requires the GitHub Pages setting to be enabled first; no public URL is claimed before deployment succeeds. GitHub may require an environment approval. The existing CI remains independent of optional publication.

[Official Pages setup](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)

## Local preview

Download benchmark-observatory from the successful run. Its site folder is a static preview. Open index.html or use a local static HTTP server. The site includes benchmark reports, a trained offline digit demo and a downloadable evidence archive. The CNN image-upload service and MovieLens preference demo remain local-only.

## Separate repositories and pinned projects

The CI also exports five integrity-checked source ZIPs in `project-source-packs/` inside the benchmark-observatory artifact. Each has a source-revision manifest, project-specific README, exact reproduction instructions, required shared source files, and a dedicated unit-test workflow. The original source tree and commit history remain intact. No raw datasets or model weights are included.

Create five empty repositories from the [GitHub new repository page](https://github.com/new), extract one source ZIP into each, commit the files and run the included checks. Review the intended code license and data terms before choosing a public license. Link the new repositories from the profile only after their actual creation and verification. Use Customize your pins on the GitHub profile to select them. The connected GitHub integration cannot create repositories or change profile pins, so the exports do not claim that these repositories already exist.
