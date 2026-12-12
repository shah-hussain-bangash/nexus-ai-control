# Workspace clarity and purchase evidence — 7 December 2026

Follow-up: [full action-history search and pagination](ACTION_HISTORY.md) closes this report's latest100 search gap for the ledger. The measurements and screenshots below retain their original28954c1 source scope.

Local review milestone; no publication, merge, deployment or existing-account upgrade. Application source commit `28954c123b204a94393d68bd825a3298d56d738d`, tree `8e1dde323f95e8efa4dc505f3f43474c0214edd8`, extends draft PR118 at `624c4108751a5996d9b862e213bf625ebe1294a1`. Evidence below records precommit runs against the same application/test bytes; the receipt compares normalized Git content and raw checkout hashes. A later documentation commit does not constitute another application test run.

## Baseline and priority decisions

| Surface | Observed revision/state | Evidence boundary |
| --- | --- | --- |
| GitHub main | `1497dbc58aa9e571400b753679ba149e14e9ec54` | PR114 merged; later review work is separate. |
| Latest existing review | PR118, `624c410`; clean local checkout when inspected | Stacked on PR116 `4e42cad` and PR115 `c0dd930`; preserve the stack. PR117 `dca07f4` is a separate HTTPS test draft and was not incorporated. |
| Existing-account checkout | `c89707b7812c9d92ee3de93d2c2863921b1955bd`; schema **11**, read-only metadata query | Existing edits to `ProductionStatus.tsx` and `productionStatus.css` preserved. Readiness at loopback port8003 was unreachable; running revision is **not established**. No restart/setup/login was attempted. |
| Disposable browser workspace | Schema **12**, synthetic connector and randomly provisioned local accounts | API and replacement OS worker use the built frontend from this separate checkout. Owned processes stop at fixture teardown. No primary database copied or migrated. |
| Existing PR118 CI | All **11 jobs successful**, [run47774681432](https://github.com/shah-hussain-bangash/nexus-ai-control/actions/runs/47774681432) | Test merge `1935cc4c96b16114d6fc264a7c1752558860744e`, tree `be3d21310e5e4f5ceac9f9eede16bac04881c849`, equal to review-head tree. Inspected Python3.12 log:2624 passed/21 skipped; browser:1 passed. Individual CI skip reasons were not re-reviewed here. This run does not cover28954c1. |
| Design catalogue | Preserved secondary catalogue, full function map and design workspaces | The216 function definitions are not216 delivered services. Local/synthetic functionality and external acceptance remain distinct. |

Priorities were: expose pending work before the catalogue; make requests findable; distinguish recorded steps from verified effects; retain a complete uncertainty/reconciliation demonstration; preserve publication and deployment boundaries. These changes extend the existing React/FastAPI application and existing workflow tests.

## Delivered UI and usability findings

- The overview opens with pending review and observed unknown-outcome counts and direct queue/ledger navigation. Counts of unknown outcomes explicitly cover the latest loaded actions. Detailed capability cards and release gates remain available in collapsed native disclosure sections. The full function map remains unchanged.
- Approvals can be searched by reference, agent, supplier, amount and purpose. Search supports Unicode, including Arabic. Review status buttons expose their pressed state. A zero-result filter no longer implies that all pending work is clear.
- The ledger combines reference/business-field search with outcome selection, including blocked, failed, unknown and verified. Counts say **loaded** because the actions API defaults to100 records; this is not full-history server search.
- Evidence uses different icons for waiting, recorded, blocked, uncertain and verified events. Approval or dispatch start never receives the verified-effect icon. A reconciled event receives it only when its recorded status is verified; an inconclusive lookup stays uncertain. Event text remains available independently of color.
- A390px browser check exposed a1px page overflow after the sidebar transition. The mobile topbar now stacks navigation and controls into separate rows; the unchanged strict width assertion passes. Keyboard Enter opens ledger evidence. Full screen-reader, browser/device and accessibility acceptance remain pending.
- The interface remains English. Arabic search text is supported and covered by a unit check; translated Arabic navigation and comprehensive RTL acceptance are not delivered by this milestone.

| Before, clean624c410 | After,28954c1 application bytes |
| --- | --- |
| ![Overview before](evidence/workspace-clarity-2026-12-07/overview-before.png) | ![Overview after](evidence/workspace-clarity-2026-12-07/overview-after.png) |
| ![Timeline before](evidence/workspace-clarity-2026-12-07/timeline-before.png) | ![Timeline after](evidence/workspace-clarity-2026-12-07/timeline-after.png) |

[Mobile approval queue](evidence/workspace-clarity-2026-12-07/approvals-mobile.png) · [Unknown outcome](evidence/workspace-clarity-2026-12-07/unknown-action.png) · [Failed execution](evidence/workspace-clarity-2026-12-07/failed-action.png). All records are disposable and synthetic. The clean baseline overview was captured by an external harness without changing baseline source; the earlier intermediate overview capture is not used as clean-baseline evidence.

## Reproduce one end-to-end scenario

Follow [fresh local setup](../CURSOR_QUICKSTART.md) in a new checkout. Use [the bounded purchase walkthrough](FLAGSHIP_PURCHASE_WORKFLOW.md) for request fields, connector contract and access prerequisites. Never run setup against an existing-account database for this demonstration.

1. Submit Procurement Atlas → Purchase requests, SUP-DEMO-104, USD12500.00 and a synthetic purpose. Optionally expand **Synthetic failure scenario** and select **Timeout after commit**.
2. Confirm self-review is disabled. In a separate browser session, sign in as the independently provisioned reviewer, search approvals by supplier or reference and inspect the immutable payload, policy and expiry before deciding.
3. In Execution ledger, filter the outcome and open the same action using Enter. Normal execution is Verified. Reject-before-commit is Failed and records zero purchases. Timeout-after-commit is Outcome Unknown and records one purchase; it is not treated as success.
4. For the unknown result, choose Reconcile. The original row and operation ID remain. A matching authoritative synthetic receipt verifies it without a second purchase. The original unknown event remains in the evidence timeline.

The browser fixture stops the worker before submission and starts a different OS worker process after review. It tests the built-in synthetic ledger. The separate API suite exercises the Business v1 adapter through an in-process reference transport and reopened components; the loopback HTTPS suite has its own TLS/response-loss scope. None is customer-sandbox acceptance.

From `frontend` with existing locked dependencies installed:

```powershell
npm.cmd test
npm.cmd run build
```

From `backend`, with `requirements-browser.txt` and development dependencies installed and a trusted Chromium available:

```powershell
python -m pytest browser_tests/test_governed_purchase.py -q --junitxml=browser-results.xml
python -m pytest tests/test_flagship_purchase_workflow.py tests/test_business_reference.py tests/test_business_connector.py tests/test_business_sandbox.py tests/test_execution_completion_fence.py tests/test_execution_operational_evidence.py tests/test_control_plane.py tests/test_documents.py tests/test_document_environment_context.py -q --junitxml=backend-results.xml
```

`NEXUS_BROWSER_EVIDENCE_DIR` enables screenshots. `NEXUS_TEST_CHROMIUM` may select an existing trusted Chromium executable. These local runs reused a readable, pre-existing test environment (Python3.14.8 and Chrome) and matching locked frontend dependency files, rather than installing or upgrading the original workspace. Leave production database variables unset. The source receipt records commands and file hashes.

## Observed verification

| Check | Result and scope |
| --- | --- |
| Clean624c410 browser workflow | 1 passed,0 skipped; before timeline screenshot. Separate clean-baseline overview capture:1 passed. |
| Final application frontend | **208 passed**,0 failures/0 skips; TypeScript/Vite build passed, Node24.21.0. Existing >500kB chunk advisory remains. |
| Final targeted backend selection | **118 passed**,0 failures/errors/skips. Earlier134-pass milestone receipt remains historical; it is not this selection. Starlette/httpx deprecation warning remains. |
| Final browser workflow | **3 passed**,0 failures/errors/skips. Verified, timeout→reconcile with one effect, and failed-before-commit with zero effects; separate authenticated sessions, OS worker replacement, search/empty/filter states, keyboard opening and390px queue reflow. |
| Earlier failures | First mobile run:2 pass/1 fail. Three diagnostic runs reproduced the overflow; another diagnostic command used the wrong working directory and collected no tests. Those attempts are not passes. Final mobile correction passes the original strict document-width assertion. |
| Whitespace/source binding | `git diff --check` passed. Git source receipt compares normalized committed content and checkout hashes; no runtime source changes were made while collecting final evidence. |
| New hosted CI/scans | **Not run** for28954c1; no push or new PR. Existing PR118 success belongs to624c410's tree. Image-job success is not zero findings, independent review or release acceptance. |

See [machine-readable local receipt](evidence/workspace-clarity-2026-12-07/receipt.json). Historical CI artifact/skips and the existing [vulnerability triage](acceptance/IMAGE_VULNERABILITY_TRIAGE.md) retain their own source/image scopes. No vulnerability was closed or suppressed here.

## Implementation and acceptance matrix

| Capability/control | Implemented and observed | Acceptance still required |
| --- | --- | --- |
| Request/policy/independent review | Existing APIs, immutable input/hash/policy/expiry and dispatch rechecks; exercised by selected regressions | Institutional identity/MFA and workflow-owner review |
| Worker/result/reconciliation | Existing durable SQL state and connector contract reused; UI now distinguishes failure/uncertainty/verification | Authorized external sandbox and authoritative downstream effect evidence |
| Recovery | Browser worker replacement; reference component reopening; unknown operation lookup without write replay | Deployment-specific crash/backup/restore/rollback and measured RPO/RTO |
| Search/navigation | Loaded approval/action records searchable and filterable; overview catalogue preserved secondarily | Full-history query/pagination, wider device and assistive-technology acceptance |
| Architecture | [Current source and trust-boundary map](ENTERPRISE_ARCHITECTURE.md) remains applicable: browser→API/policy→SQL→worker→connector; ACL retrieval and optional models separate | Deployment topology, enforced egress, managed storage/secrets and operating ownership |
| Security | Existing functional controls/regressions observed within disposable local scope | Independent security assessment; unresolved image/native provenance findings remain open |
| Bilingual UX/AI quality | Arabic search matching; existing document/retrieval controls | Representative bilingual/model evaluation, Arabic interface and RTL acceptance |
| GitHub/portfolio evidence | Local source, source-bound screenshots, commands and limitations prepared | Review/publication of this local branch and companion drafts; do not imply merged delivery |

## Remaining work and dependencies

| Priority | Action | Dependency / completion evidence |
| --- | --- | --- |
| P1 | Review stacked PR115/116/118 and this local delta | Authorized reviewers; reconcile stack against main; CI for exact proposed integration tree. No merge performed. |
| P1 | Close applicable image findings and native-build provenance gaps | Supported vendor fixes, authenticated build inputs and independent assessment. Existing triage cannot be replaced by functional passes. |
| P1 | Validate one external Business v1 sandbox | Approved endpoint, scoped test tenant/secret delivery, environment mapping, system-owner authorization and authoritative effect/lookup evidence. |
| P2 | Extend request history beyond latest100 loaded actions | Server search/pagination design and scoped API regression evidence. Existing business workflows remain available. |
| P2 | Complete bilingual/device/accessibility review | Agreed Arabic interface scope, RTL/reflow/zoom/keyboard/screen-reader checks and representative browsers/devices. |
| P2 | Accept operations and deployment | Identity/MFA/offboarding, managed secrets/rotation, enforced egress, alerts/load and isolated recovery against agreed RPO/RTO. No primary upgrade authorized. |
| P2 | Publish companion evidence consistently | Local NEXUS-only drafts prepared for discovered repositories. Testing repository is archived; do not unarchive it. Root project ordering and unrelated projects preserved. |

## Restricted, unavailable and unperformed checks

| Item | Status |
| --- | --- |
| Previous “This content can’t be shown” incident | Handover does not identify the affected commands/checks. Their results remain **unverified/pending**; this chat does not clear the restriction or mark those checks passed. No such content restriction was encountered in the ordinary local checks listed above. |
| Broad local discovery and listener enumeration | Some unrelated directories denied filesystem access; Windows listener enumeration did not return usable inventory. Not retried through broader access. These are unavailable discovery results, not passed security checks. |
| Existing-account running revision | Port8003 readiness unreachable. Disk source/schema identified read-only; running application revision cannot be asserted. |
| External sandbox, independent security, live identity/model, production load/recovery | Not performed; dependent on authorization/services/review. These are distinct acceptance gaps, not established platform blocks. |

## Evidence-backed project summary

NEXUS AI Control demonstrates a governed procurement workflow across a React/TypeScript console, FastAPI, persistent SQL state and a separate worker. Requests pass policy checks and independent review before execution; uncertain outcomes retain their original identity for reconciliation. This local milestone improves the overview, request discovery and evidence timeline, with208 frontend tests,118 selected backend tests and three browser scenarios passing. All business effects are synthetic. External integration, independent security and deployment acceptance remain open.
