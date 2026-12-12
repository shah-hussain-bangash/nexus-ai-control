# NEXUS AI Control: governed procurement case study

Shah Hussain Bangash · [Application draft PR120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120)

NEXUS governs one synthetic USD 12,500 purchase through authenticated requester, independent workflow/business approval, current-authority dispatch, receiver acknowledgement and audit. The central problem is preserving authority and recovering uncertain effects without blindly repeating a purchase.

Assessed application **1d4543386d4da6818c2dd55799a99fab01c95cd4**, schema 12, console 0.16.2. [All eleven hosted jobs passed](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/48935705744); [exact source/image/report identities](../RELEASE_EVIDENCE_MAP_2026_12_12_IMAGE_APPLICABILITY.md) distinguish runtime from later documentation. This is a bounded portfolio demonstration, not customer adoption or production acceptance.

## Decisions and measured boundaries

The requester enters the action manually. ACL-filtered document retrieval can support decisions; model text neither plans nor approves the purchase and is not automatically part of the approval hash. The worker rechecks current requester/reviewer eligibility, scoped validated tool/version, environment/grant, agent generation, policy, payload, destination and expiry. Revocation after the dispatch cutoff cannot undo a sent effect. SQL actions form a small durable outbox, with worker claims and fenced completion. Receiver idempotency and authoritative lookup are external contract obligations; no universal exactly-once guarantee is claimed.

Current local production UI completes the default five-step workflow in four width/theme cases with separate review sessions and natural OS worker. Each asserts one supplier result, one purchase result, two mock calls and one purchase attempt with audit; two rejection samples retain supplier lookup and zero purchase attempts/results. The complete 8 rejection combinations and prior 12 cancellation cases pass in the 68-case hosted browser suite. Read-only SQL observes actual MockBusiness stores, not an external customer purchase table. Current 29 sanitized captures have source/assets receipts and four selected visual reviews. Separate API/reference/TLS/PostgreSQL recovery/competition and native Windows shutdown keep their own scopes; no abrupt-crash or deployed RPO/RTO claim.

![Completed default procurement](../evidence/image-applicability-1d45433-completion-captures-2026-12-12/complete-1440-dark-final.png)

## New evidence-engineering change

Exact-image filesystem observations had been unavailable after CI image cleanup. The pilot job now collects bounded facts before deletion, rejects a foreign image/SBOM identity and verifies cleanup of its owned container before writing a receipt. The report binds source/tree, inspected Docker ID, separate config/manifest identities and scan/SBOM hashes. It exports no image environment values; local controls cover identity/input/privacy/timeout/foreign ownership/failure cases. Core application, Dockerfile, dependency definitions and schema are unchanged.

The new default image reports 21 dpkg/source records for 58 High matches, 274 selected hashed entries/250 unique resolved paths, 56 hashed startup-profile libraries and SQLite 3.46.1 with FTS5 enabled. libc6 selection is truncated. UID 10001, NoNewPrivs 1/capability masks and security settings are imposed by the CI profile, not image-inherent deployment guarantees. Utilities with setuid modes are recorded but not executed. Installed metadata/paths/features do not prove API-input reachability, exploitability or effective compiler/header inputs. All dispositions stay OPEN.

## Security and portfolio limits

Both fresh images HOLD: default 58 High/68 Medium/12 Low/55 Negligible; experimental 188 Medium/6 Low. The new experimental GCC package version replaces 18 old-version matches with 18 new-version matches, not 18 fixes. Six official Ubuntu advisory pages show one vendor fixed status matching the installed-version string while three associated scanner rows persist; five other advisory statuses remain vulnerable. Three discrepancy proposals await independent review, with no suppression or accepted VEX. This is not a Debian/Trixie fix. Earlier publisher/archive verifications retain original dates; selected byte correlations do not establish full native provenance.

Historical fresh Windows setup/notice contrast at ce64528, earlier keyboard/replacement 7649459, workload 76255f2 and six actual English–Arabic model outputs b676f65 were not rerun here. They remain separate from fixtures and unreviewed reference/answer labels. No new quality score, full keyboard/contrast/screen-reader/device/RTL, real IdP/customer/managed-secret/cloud/representative operations/production acceptance. The 216-function catalogue is design scope, not 216 shipped services. Next decision: qualified independent security review of exact-image facts, discrepancy proposals and supported remediation. Both PRs stay drafts, older overlaps open/unmerged; no merge, primary upgrade or deployment. [Fresh local setup](../../README.md#run-in-a-fresh-local-workspace) · [Roadmap](../PRODUCTION_ROADMAP.md).
