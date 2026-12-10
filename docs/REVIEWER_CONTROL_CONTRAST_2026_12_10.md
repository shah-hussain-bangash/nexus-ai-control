# Reviewer control contrast — 10 December 2026

**Fresh committed-source captures:** [receipt and 24 sanitized screenshots](evidence/reviewer-current-captures-2026-12-10/receipt.json) were produced after a new production build on clean source `ce54d0e0943ecfe4bf817592678c1b62c7cb6f92`. All 11 selected capture checks passed, zero skips/failures/errors; they overlap the earlier full 27-case suite. This subsequent artifact-only publication is separate from that tested source. Referenced logs excluded by ignore rules in the first evidence commit are included explicitly in this follow-up.

Fresh candidate screenshots exposed two gaps outside the earlier purchase-field and reviewer-heading/explanation checks. In the light theme, **Decision note** measured 1.20:1 against its navy panel and **Inspect canonical action** measured 1.58:1 against white. Both failed the 4.5:1 normal-text threshold at 1440px and 390px; dark mode already passed.

The navy reviewer panel now keeps a light decision-label color in both themes. The light-theme reviewer disclosures use the same dark foreground as the readable reference disclosure. Rules are scoped to the reviewer controls; application authority, payload/approval logic, dependency pins and image recipes are unchanged.

[Raw evidence, measured colors and source hashes](evidence/reviewer-control-contrast-2026-12-10/receipt.json) retains the corrected baseline (2 passed/2 failed), and the earlier harness attempt (one expected contrast failure plus two narrow-screen navigation timeouts). The test now opens the dialog before resizing, preserving the contrast/overflow assertions and deadlines. No failure is relabeled as a pass.

After the style fix, all **27 browser cases passed**, zero failures/errors/skips, with 219 frontend checks and the production build passing. The new checks measure enabled reviewer labels and both disclosure controls in light/dark at 1440/390, against their actual opaque ancestor backgrounds. They refuse unsupported translucent backgrounds. Synthetic fixtures produce no purchase during the contrast checks. Other workflow cases separately assert normal/rejected/uncertain/recovered effects and actual worker replacement.

These local checks used the final working bytes before commit, bound by exact canonical CSS/test hashes. Dependencies were reused; no local clean installation is claimed. Fresh hosted checks, final image rebuild/scans and current candidate revision will be linked in the release map when observed. Earlier 9c9477b image/native evidence remains tied to that source until the new images are assessed. Passing bounded contrast tests is not complete accessibility, actual screen-reader/device/RTL or production acceptance. Adoption HOLD.

Only NEXUS work is published for review. Testing remains archived, Cloud/MLOps and System Design drafts remain local. No primary schema upgrade, merge, deployment, paid resource or changes to existing credentials/databases/settings/services.
