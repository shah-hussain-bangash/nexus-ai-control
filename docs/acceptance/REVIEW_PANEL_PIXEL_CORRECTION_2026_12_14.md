# Corrected blank-panel assessment

Assessed product **6a9e50b14fcffe078f38d75bd3813ed90d6a4b44**, full tree **64aa045abbedf0624efa37441db7382c0135002f**, schema 12 / console 0.16.2; documentation checkout **6df86a08a7fcf5b42f356a6577985d49057caf19**. All five product/build subtrees and all 14 production assets match the previously verified source. No product/dependency/settings change, rebuild, image scan, hosted CI or model run occurred.

## Correction to the earlier blank-panel report

The earlier assessment was wrong: neither saved PNG has an empty review panel. Within each source-specific pair, the entire fixed review-panel rectangle **[752,250,1142,863]** decodes to identical RGB bytes between the image called incomplete and its accepted populated counterpart. This is a comparison within e2835ac and within 6a9e50b, not a comparison of different product versions. Full PNG files differ because synthetic IDs/times outside that panel differ. No image was edited.

| Source pair | Identical review-panel RGB SHA-256 | Different RGB bytes |
| --- | --- | ---: |
| e2835ac initial / confirmation | 296e73155969616e27d355f4804c446eb1c426d7c70d89b59211b9c8c2d4f1c1 |0 |
| 6a9e50b initial / delayed | 8811f9c669f4a2152e17d868eaca07be45ccedf7c067f4d232d386a423ada16d |0 |

The original files are retained unchanged in their immutable packets, including the misleading retained-incomplete filename. Its name describes a withdrawn interpretation, not the actual pixel data. Reinspection shows populated headings/instructions/controls. The prior claim that a bounded 750ms wait repaired a blank panel is withdrawn. These observations do not establish whether the earlier mistake came from a preview path or interpretation; no browser, graphics-driver or application root cause is assigned. The product-rendering gate based solely on these two images is **WITHDRAWN AS UNSUPPORTED**, not marked as a code fix or universal rendering acceptance.

## Bounded fresh observation

On 14 December 2026, **12 fresh browser cases passed /0 failures /0 errors /0 skips**: 390/1440 light/dark, three repeats each, using separate requester/reviewer sessions. There are 36 sequential review captures: immediate in the probe hook, after fonts/two animation frames, and after a further 750ms. All stages explicitly disable screenshot animations. Immediate does not mean zero capture latency or identical settings to every older protocol. Post-capture DOM measurements are identical across the three stages in each case. All 36 heading regions contain bright glyph pixels: counts range 534–643, versus the frozen 20-pixel threshold; each case has the same heading count across its three stages. No missing-heading observation occurred in this bounded instrumented sample.

The counter checks only bright pixels in the recorded heading rectangle against a known dark reviewer background. It is not OCR, proof of every word/control, whole-panel/contrast correctness, screen-reader output or an independently reviewed visual label. Two uniform-color fixture controls per case validate the counter, 24 checks total; they are not 24 additional browser test cases. Only two new example images and both historical pairs were visually inspected; not all 36 fresh images were individually reviewed. Sequential screenshots and DOM queries can affect rendering, so these samples do not establish a representative failure rate or the efficacy of waiting.

Each unchanged governed expiry case signs in demo requester/reviewer, forces a disposable SQL expiry timestamp after submission, checks disabled decision buttons/note and new-request guidance, then replaces its owned stopped worker before dispatch. Stored action/approval expired, zero attempts/MockBusiness calls, no external reference, and exactly policy.require_approval, approval.required, approval.expired; no execution started/verified and no browser pageerror. DOM/SQL assertions are distinct from pixel observations. This is not natural elapsed expiry, stale-open deadline racing, independent external receiver or production acceptance.

The run reports **60 probe-local Pillow DeprecationWarnings** from getdata: 24 fixture-color checks plus 36 heading counters. They were not suppressed. The original frozen probe is retained; the offline verifier uses get_flattened_data. Existing Python 3.14.8/Pillow 13.0.0/Playwright 1.62.0 and headless Chrome 158 are used; no dependency update or product warning fix. Suite 63.107s includes browser/API/SQL/worker/screenshot and cleanup overhead, not endpoint latency/SLO. The recorded runner elapsed time remains in run.json.

Generated 48 images: 36 review frames published for independent pixel recomputation; 12 requester evidence images stay local with hashes only. The public verifier does not claim pixel verification of those 12 private files. The as-run runner's scope string imprecisely says 12 contexts; this means 12 fresh browser cases with separate requester/reviewer sessions, not 12 physical processes or a measured population. One exact task-owned fixture tree was removed after teardown. No primary state, credentials, settings or services changed.

## Existing evidence and remaining gates

Existing CI 49277467252 remains **11 successful jobs** at the same product source; its 52-file-hash packet and both image receipts/scans remain unchanged. No old scan/model result is reassigned and no new hosted count is added. Both default/experimental images **HOLD**, all findings **OPEN**, no suppression/accepted VEX/risk or finding closure. Qualified supported-remediation/security/native provenance, full keyboard/screen-reader/focus/contrast/device accessibility, representative operations and authorized customer/real-IdP/managed-secret/cloud/production acceptance remain pending. Independent English–Arabic reference/answer review stays PENDING by user decision, no new calls/labels/scores.

Maintainer scope/preservation review of coherent draft PR120 remains the next decision before conditional supersession of older PRs; none merged/closed. Both app/security reviews stay draft. Testing stays archived with its NEXUS-only proposal in app docs; Cloud/MLOps/System Design drafts local. No primary schema upgrade, paid resource or deployment. Synthetic local observation is not production acceptance.

[Immutable observations and offline verifier](https://github.com/shah-hussain-bangash/ai-security-governance/tree/d469869f7f975146f469c1b2e088d323172a140e/projects/nexus-ai-control/evidence/review-panel-paint-6a9e50b-2026-12-14).
