# GitHub review publication — 10 December 2026

> [Hosted follow-up](HOSTED_PUBLICATION_FOLLOWUP.md) retains the first hosted browser failure, synchronization correction and separate dated image scans. Latest-head outcomes are tracked in PR120.

The user authorized publishing ongoing NEXUS work on GitHub on 10 December 2026. [Consolidated draft PR #120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120) is the review candidate against main; nothing is merged or deployed. This publication record supersedes earlier dated statements that the candidate and PR-body corrections were local only.

Main was freshly rechecked at `1497dbc58aa9e571400b753679ba149e14e9ec54`. PR115 `c0dd930`, PR116 `4e42cad`, PR118 `624c410` and PR119 `d721c21` remain open at their reviewed heads. Their bodies now link #120; none was closed, rebased or merged. Recommend disposition only after the consolidated candidate preservation and checks are reviewed.

The exact prepared review commit `d28833f593a85e556bae7179c5c3fa16a5704411` was pushed; its remote tree `c84653777494e69256cdaf9ef0933bd3290e9386` matches the locally verified review package. [Source-bound local results and final screenshots](PROCUREMENT_FORM_READABILITY.md) retain UI source `41d8cc0580d4c5c979affde80019ffb9557bd1b2`: 219 frontend checks/build and 23 browser scenarios passed, zero final failures/errors/skips. Historical backend 2,722 passes/31 skips remain at 1b8ea07; runtime/tests/pins/workflows are unchanged. This publication follow-up changes documentation only, not that result scope.

## CI and image evidence

Hosted [PR workflow run 48529291273](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48529291273) started on the published review revision. It was still in progress when this record was prepared. Its actual test-merge revision/tree, job conclusions, JUnit skips, image digests, scanner/feed identity and artifact hashes must be read from that run; a green status alone is not security or production acceptance. Later documentation commits can trigger separate runs; #120's description links the latest observed run and result scope. Prior local Docker access failed; hosted image checks are independent new evidence, not a reversal of that failure or adoption of the experimental image.

PR118's stale pending-CI paragraph is now corrected. All 11 conclusions for [historical run 47774681432](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/47774681432) were freshly rechecked successful. Checkout `1935cc4c96b16114d6fc264a7c1752558860744e` has tree `be3d21310e5e4f5ceac9f9eede16bac04881c849`, equal to its 624c410 head; the earlier inspected Python 3.12 log reported 2,624 passes/21 skips. These older-tree results do not transfer to #120.

## Companion evidence

[NEXUS security evidence draft PR #2](https://github.com/shah-hussain-bangash/ai-security-governance/pull/2) changes only that repository's `projects/nexus-ai-control/README.md`. It preserves the fetched base bytes outside inserted NEXUS sections. Its main remained `e01782d6e14e4af3c3a184c5641e76a3156c52de` at publication. Existing root indices and other projects are untouched.

The testing repository was freshly confirmed archived. Its [prepared NEXUS-only update](evidence/github-publication-2026-12-10/archived-testing-nexus-draft.md) is published here as a **draft for the archived repository**, not an update to that repository or an independent review. Original remote base/head and content hashes remain in [the companion manifest](companion-updates/publication-manifest.json). No unarchive was attempted. Cloud/MLOps and System Design drafts remain local and unchanged.

## Open release gates

Adoption HOLD. No supported vendor fix, risk waiver, independent native-build provenance, qualified English/Arabic reference labels, actual screen-reader/RTL/device acceptance, customer identity/secrets/cloud/sandbox or production/load/recovery acceptance is invented. The original native-failure cause and earlier unnamed restricted checks remain unresolved. Hosted results must be assessed when available; default and experimental image evidence stay separate with their source, digest, scanner/database and date.

Next decision after CI review: assess the remaining independent and external gates and choose the disposition of overlapping PRs. Merge, deployment, primary schema upgrade and paid resources require separate authorization. Existing credentials, databases, settings and services remain preserved. Local synthetic acceptance is not production acceptance.

