# Hosted publication follow-up — 10 December 2026

[Consolidated PR120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/ 120) remains the single application review candidate. [Publication record](GITHUB_PUBLICATION_2026_12_10.md) and [source-bound local UI evidence](PROCUREMENT_FORM_READABILITY.md) retain their earlier scopes. No merge, deployment or primary upgrade occurred.

## Hosted browser failure and synchronization fix

[Run 48529956577](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48529956577) tested head `b076a15bb8eccda8077ddad183271feca234d4da` through checkout `66d7e09b0f1bb0d9d81926864876446711852fca`, tree `a13fbda62c7c12932be536bba1ddaf39b6fce7ae`, equal to that head's tree. Browser results: 22 passed, 1 failed, 0 skipped. The original JUnit failure and image evidence are retained in the [byte-hashed receipt](evidence/github-hosted-2026-12-10/receipt.json).

The desktop retry test reached Execution ledger but asserted an empty held-route list. Its handler evaluated `route.fetch()` before `held.append(...)`; Playwright could process other browser events while that fetch was pending. Observing the request event did not prove that response fetch had completed. The corrected handler captures the intercepted route immediately, without yielding, and fetches/fulfills the real API response only after the later manual navigation is established. It still asserts exactly one intercepted route, unchanged key/body/ID, preserved ledger navigation, one action/approval and policy/approval audit event each, zero receiver effects and no page errors. Assertions and deadlines were not removed or increased.

Two separate focused runs of both widths passed after the correction. These are repeated tests, not four unique scenarios. The receipt binds their XML/logs and canonical final test bytes. Application runtime, frontend, dependencies and workflows are unchanged by this synchronization fix. Latest committed-source full browser and hosted outcomes are linked in PR120's description; an earlier local full pass is not substituted for the failed hosted run. That run's backend/PostgreSQL jobs were still running when this record was prepared, so no whole-run success is claimed here.

## New hosted image evidence, bounded to b076a15

The default and experimental jobs both succeeded under the repository's **fail-on-Critical** policy. That policy permits other findings and is not risk acceptance. Artifacts were downloaded through the GitHub connector; archive SHA-256 values were recomputed and matched the API digests. Extracted SBOM/scan hashes match their build records. These scans belong to checkout 66d7e09/tree a13fbda, not any later source. New source must retain its own scan evidence.

| Scope | Recorded local image identity | Findings |
| --- | --- | --- |
| Default root Dockerfile | `sha256:d61edcdb524f4c67492f656ccff4f203c5b51e63cc53742c06917a87cdd028ed` | 57 High / 68 Medium / 12 Low / 55 Negligible |
| Experimental Ubuntu candidate, HOLD | `sha256:7a2cf572ca73703ead43b7304e65e5d1b3f43a0d2754df6a716a6e749a38f71e` | 180 Medium / 6 Low |

Both use Syft 1.57.2 and Grype 0.122.1, database schema v6.1.10 built `2026-12-10T06:26:23Z`; database archive SHA-256 `802da4e27959be6148a6a74a39e21c20661cc05d83be2547617027b7164377ac`. The complete records separately retain SBOM image configuration IDs, manifest digests and repository digest identities; these are not interchangeable with the verifier's local image ID. No registry release was deployed or promoted.

The experimental runtime reports 24 native/runtime assertions, 21 governed image assertions and 39 encrypted disposable SQLite recovery steps passed. Its ten direct application pins match, and 40 measured native files agree with their installed RECORD entries. That consistency does not authenticate publishers or recover exact compiler/header inputs. Native-build provenance remains open. Recovery did not restore an active database, verify PostgreSQL restore, measure operator RPO/RTO or contact a customer system.

The scan still reports installed experimental `libexpat1` 2.7.4-1ubuntu0.5 with CVE-2025-66382 Medium/not-fixed. [Ubuntu's advisory](https://ubuntu.com/security/CVE-2025-66382), checked 10 December, still lists 26.04 as vulnerable/fix deferred. This newer installed package does not close that finding. Existing bounded DOCX refusal tests are application controls, not a vendor patch or general exploitability assessment.

Two experimental coreutils matches report a vendor fix in 9.7-3ubuntu2.1 while the inventory reports 9.5-1ubuntu2+0.0.0~ubuntu25. [CVE-2025-5278](https://ubuntu.com/security/CVE-2025-5278) concerns crafted sort key handling; [CVE-2026-56391](https://ubuntu.com/security/CVE-2026-56391) concerns crafted uniq multibyte input. Ubuntu lists the 26.04 fixes, but exact installed-file/package applicability and supported remediation remain to be checked. No package was replaced here and neither match was suppressed or declared inapplicable. Default 57 High findings likewise remain for current-scope technical review; older per-finding dispositions are not automatically carried forward.

## Continuing release gates

Adoption HOLD. Latest-head CI/image evidence, independent security/native provenance, original native-failure cause, qualified bilingual labels/review, actual assistive technology/device checks and authorized external/customer acceptance remain separate gates. Earlier unnamed restricted checks remain unverified. [NEXUS security PR2](https://github.com/shah-hussain-bangash/ai-security-governance/pull/2) tracks only NEXUS evidence. The testing repository stays archived; its byte-preserved draft is in this candidate. Cloud/MLOps and System Design drafts remain local and unchanged. Local/hosted synthetic checks are not production acceptance.
