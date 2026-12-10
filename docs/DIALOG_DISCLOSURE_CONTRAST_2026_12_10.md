# Procurement dialog disclosures — 10 December 2026

The reviewer correction exposed a matching gap in the purchase form's enabled **Synthetic failure scenario** disclosure. Its light-theme text measured 1.58:1 against white at 1440/390. The prior purchase-field check selected only label spans and missed that control. Extending its selector and requiring the disclosure to be present produces two expected light-theme failures; both dark variants pass. [Retained baseline and fixed evidence](evidence/dialog-disclosure-contrast-2026-12-10/receipt.json).

The existing light-theme dialog disclosure rule now covers dialog summaries, including the reviewer canonical-action and purchase-scenario controls. The navy reviewer decision-label rule remains. No authority, approval/payload, runtime dependency or image recipe changed.

All 27 browser cases pass after a new production build, with 219 frontend checks passing. Purchase fields and the disclosure are measured together in both themes at desktop/narrow widths; reviewer controls retain their separate checks. Evidence keeps actual metrics, canonical source hashes, raw baseline/final reports and logs. Local dependencies were reused. These working bytes are bound to the subsequent code commit; new hosted/image evidence is required for the final candidate. Earlier ce54d0e and 9c9477b results keep their own source/image scope.

Adoption HOLD. Qualified security/native/bilingual/accessibility and authorized customer identity/secrets/sandbox/cloud/production acceptance remain pending. No merge, primary schema upgrade, deployment, paid resource or changes to existing credentials/databases/settings/services. Testing stays archived; only NEXUS evidence is published, and Cloud/MLOps/System Design drafts remain local.
