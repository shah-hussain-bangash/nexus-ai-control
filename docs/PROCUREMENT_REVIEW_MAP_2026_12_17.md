> **Historical 389e63a review snapshot.** Use the [current 7309990 review guide](PROCUREMENT_REVIEW_7309990_2026_12_17.md). The original inventory and strict checker below require their matching older checkout; no result is relabeled for the changed frontend.

---

# Procurement candidate: maintainer review map

Assessed product **389e63ae15800f92ec19ced5c36a725ebc5514cb**, full tree **92046d8ebc0c2a4ab247454fb777a88875e1864f**, schema **12** / console **0.16.2**. The comparison base is pinned main **1497dbc58aa9e571400b753679ba149e14e9ec54**; it is not a moving branch reference. This is a navigation/static scope audit, not semantic signoff, a new test/build/scan/model run or merge authorization.

[Current release](RELEASE_CANDIDATE_2026_12_16.md) · [Case study](case-study/NEXUS_AI_CONTROL_CASE_STUDY.md) · [Unaccepted gates](PRODUCTION_ACCEPTANCE.md) · [Complete path/blob/numstat inventory](review/PROCUREMENT_REVIEW_SCOPE_2026_12_17.json) · [Historical-body preservation receipt](review/HISTORICAL_BANNER_RECEIPT_2026_12_17.json) · [Read-only checker](review/verify_procurement_review_scope.py).

## Scope a reviewer actually needs to inspect

Pinned main → assessed product changes **1,521 paths**: **1,309 retained-evidence paths**, **122 documentation paths** (including root Markdown), and **90 other paths**. Those 90 include **25 application files**, **50 test/helper files**, **12 build/operations files**, **1 dependency manifest**, **1 proposed contract** and **1 repository configuration file**. File counts are not capabilities, test cases, passed workflows or an acceptance score. Evidence/documents remain part of the candidate and are not exempt from review.

| Navigational category | Changed paths |
| --- | ---: |
| backend-runtime | 11 |
| backend-tests | 24 |
| browser-tests | 22 |
| build-operations | 12 |
| contracts | 1 |
| dependencies | 1 |
| documentation | 122 |
| frontend-runtime | 14 |
| frontend-tests | 4 |
| repository-config | 1 |
| retained-evidence | 1309 |

The inventory additionally records an exact documentation/protocol-only delta from assessed product 389e63a to starting publication **f5ba146a9bab1718b2377c6aea6fdee4534bf413**. That snapshot excludes this map's own later documentation commit. The two comparisons overlap and their counts must not be added. GitHub's evolving PR path count can differ; use the pinned comparison for repeatable scope. Git blob/mode/status and binary/line statistics do not prove behavior, authorship or trusted provenance.

## Suggested review order

1. **Dispatch authority and uncertainty.** Review worker.py with the original reviewer-membership, dispatch-cutoff, malformed-envelope and stale-completion tests. Current identity/environment/grant/tool/policy/fingerprint/expiry checks must remain before dispatch commit; invocation is outside the transaction. Validate one stored receiver effect, rather than inferring effects from claim counts.
2. **Receiver response and action history.** Review business_connector.py's unambiguous response parsing, stable operation identity and receipt scope; mock_connector.py resource lifecycle; action/approval history routes, query scope and expiry behavior. History refresh is explicit; an open detail can be stale. A reconciled result can leave the unknown filter.
3. **Requester/reviewer/operator UI.** Review main.tsx, FlagshipHub, LiveWorkspaces, ActionHistory and related route/presentation/refresh/focus styles alongside their browser/frontend regressions. Queue, denied, expired, uncertain, cancellation and recovery copy must match saved authority/state. Automated browser checks and inspected captures do not supply human assistive-technology acceptance.
4. **Preserved hardening and lifecycle.** Review the DOCX UTF-8/NUL boundary, PyJWT pin/regressions, local worker/shutdown ownership and source guard changes. These inherited hardening fixes are part of the candidate even when not new procurement features; they must not be dropped to make the diff smaller.
5. **Images and operations.** Review Dockerfile, experimental candidate, native inventory/applicability and image/cleanup checks. Default and experimental images remain separate HOLD decisions, all findings OPEN. Probe profile flags are not image-inherent production properties; checksum/fixture signatures are not independent custody/provenance.
6. **Explicit design-only scope.** The one added contract, `contracts/nawa-reviewed-evidence-v0.1.schema.json`, describes a proposed reviewed-evidence envelope and explicitly says no integration is implemented. Its presence is a maintainer scope decision, not a delivered integration, procurement prerequisite or accepted capability. No new work on that integration is proposed. The 216-function catalogue likewise remains design scope.

The following exhaustive list covers all 90 non-documentation/non-evidence paths in the pinned product comparison. Grouping only determines reading order; it does not imply these paths were independently or fully semantically reviewed. All other 1,431 paths remain enumerated in the JSON inventory.

### backend-runtime

- [backend/nexus/action_history.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/nexus/action_history.py)
- [backend/nexus/app.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/nexus/app.py)
- [backend/nexus/approval_history.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/nexus/approval_history.py)
- [backend/nexus/business_connector.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/nexus/business_connector.py)
- [backend/nexus/extract_worker.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/nexus/extract_worker.py)
- [backend/nexus/history_reference.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/nexus/history_reference.py)
- [backend/nexus/local.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/nexus/local.py)
- [backend/nexus/mock_connector.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/nexus/mock_connector.py)
- [backend/nexus/overview.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/nexus/overview.py)
- [backend/nexus/runtime_operations.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/nexus/runtime_operations.py)
- [backend/nexus/worker.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/nexus/worker.py)

### backend-tests

- [backend/tests/test_action_history.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/tests/test_action_history.py)
- [backend/tests/test_approval_dispatch_membership.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/tests/test_approval_dispatch_membership.py)
- [backend/tests/test_approval_history.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/tests/test_approval_history.py)
- [backend/tests/test_business_connector.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/tests/test_business_connector.py)
- [backend/tests/test_candidate_image_gate.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/tests/test_candidate_image_gate.py)
- [backend/tests/test_dispatch_cutoff_atomicity.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/tests/test_dispatch_cutoff_atomicity.py)
- [backend/tests/test_dispatch_envelope_integrity.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/tests/test_dispatch_envelope_integrity.py)
- [backend/tests/test_docx_xml_boundary.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/tests/test_docx_xml_boundary.py)
- [backend/tests/test_execution_completion_fence.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/tests/test_execution_completion_fence.py)
- [backend/tests/test_execution_operational_evidence.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/tests/test_execution_operational_evidence.py)
- [backend/tests/test_flagship_purchase_workflow.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/tests/test_flagship_purchase_workflow.py)
- [backend/tests/test_governed_image_cleanup.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/tests/test_governed_image_cleanup.py)
- [backend/tests/test_history_query_measurement.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/tests/test_history_query_measurement.py)
- [backend/tests/test_history_reference.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/tests/test_history_reference.py)
- [backend/tests/test_image_applicability_collection.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/tests/test_image_applicability_collection.py)
- [backend/tests/test_local_worker_identity.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/tests/test_local_worker_identity.py)
- [backend/tests/test_mock_connector_resources.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/tests/test_mock_connector_resources.py)
- [backend/tests/test_native_artifact_evidence.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/tests/test_native_artifact_evidence.py)
- [backend/tests/test_overview_aggregates.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/tests/test_overview_aggregates.py)
- [backend/tests/test_pyjwt_security_regressions.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/tests/test_pyjwt_security_regressions.py)
- [backend/tests/test_recovery_evidence_verifier.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/tests/test_recovery_evidence_verifier.py)
- [backend/tests/test_windows_local_shutdown.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/tests/test_windows_local_shutdown.py)
- [backend/tests/test_windows_process_scope.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/tests/test_windows_process_scope.py)
- [backend/tests/windows_process_scope.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/tests/windows_process_scope.py)

### browser-tests

- [backend/browser_tests/test_action_history.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/browser_tests/test_action_history.py)
- [backend/browser_tests/test_agent_native_selection.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/browser_tests/test_agent_native_selection.py)
- [backend/browser_tests/test_approval_control_contrast.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/browser_tests/test_approval_control_contrast.py)
- [backend/browser_tests/test_approval_history.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/browser_tests/test_approval_history.py)
- [backend/browser_tests/test_configuration_status.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/browser_tests/test_configuration_status.py)
- [backend/browser_tests/test_default_procurement_rejection.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/browser_tests/test_default_procurement_rejection.py)
- [backend/browser_tests/test_dialog_header.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/browser_tests/test_dialog_header.py)
- [backend/browser_tests/test_durable_cancellation.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/browser_tests/test_durable_cancellation.py)
- [backend/browser_tests/test_governed_purchase.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/browser_tests/test_governed_purchase.py)
- [backend/browser_tests/test_history_reference.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/browser_tests/test_history_reference.py)
- [backend/browser_tests/test_operator_reconciliation.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/browser_tests/test_operator_reconciliation.py)
- [backend/browser_tests/test_overview_attention.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/browser_tests/test_overview_attention.py)
- [backend/browser_tests/test_procurement_condition_checkbox.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/browser_tests/test_procurement_condition_checkbox.py)
- [backend/browser_tests/test_procurement_keyboard.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/browser_tests/test_procurement_keyboard.py)
- [backend/browser_tests/test_purchase_controls.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/browser_tests/test_purchase_controls.py)
- [backend/browser_tests/test_purchase_form_contrast.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/browser_tests/test_purchase_form_contrast.py)
- [backend/browser_tests/test_purchase_supplier_value.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/browser_tests/test_purchase_supplier_value.py)
- [backend/browser_tests/test_runtime_close_contrast.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/browser_tests/test_runtime_close_contrast.py)
- [backend/browser_tests/test_runtime_focus_contrast.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/browser_tests/test_runtime_focus_contrast.py)
- [backend/browser_tests/test_submission_recovery.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/browser_tests/test_submission_recovery.py)
- [backend/browser_tests/test_workspace_footer.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/browser_tests/test_workspace_footer.py)
- [backend/browser_tests/test_workspace_refresh.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/browser_tests/test_workspace_refresh.py)

### build-operations

- [.github/workflows/ci.yml](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/.github/workflows/ci.yml)
- [Dockerfile](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/Dockerfile)
- [infra/candidates/build-tools.txt](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/infra/candidates/build-tools.txt)
- [infra/candidates/ubuntu2604.Dockerfile](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/infra/candidates/ubuntu2604.Dockerfile)
- [scripts/collect_image_applicability.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/scripts/collect_image_applicability.py)
- [scripts/measure_governed_workload.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/scripts/measure_governed_workload.py)
- [scripts/measure_history_queries.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/scripts/measure_history_queries.py)
- [scripts/native_artifacts.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/scripts/native_artifacts.py)
- [scripts/smoke_pilot_image.sh](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/scripts/smoke_pilot_image.sh)
- [scripts/verify_candidate_image.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/scripts/verify_candidate_image.py)
- [scripts/verify_governed_image.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/scripts/verify_governed_image.py)
- [scripts/verify_recovery_evidence.py](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/scripts/verify_recovery_evidence.py)

### contracts

- [contracts/nawa-reviewed-evidence-v0.1.schema.json](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/contracts/nawa-reviewed-evidence-v0.1.schema.json)

### dependencies

- [backend/requirements.txt](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/backend/requirements.txt)

### frontend-runtime

- [frontend/src/ActionHistory.tsx](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/frontend/src/ActionHistory.tsx)
- [frontend/src/FlagshipHub.tsx](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/frontend/src/FlagshipHub.tsx)
- [frontend/src/LiveWorkspaces.tsx](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/frontend/src/LiveWorkspaces.tsx)
- [frontend/src/WorkspaceFooter.tsx](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/frontend/src/WorkspaceFooter.tsx)
- [frontend/src/actionHistory.css](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/frontend/src/actionHistory.css)
- [frontend/src/actionPresentation.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/frontend/src/actionPresentation.ts)
- [frontend/src/api.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/frontend/src/api.ts)
- [frontend/src/clarity.css](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/frontend/src/clarity.css)
- [frontend/src/consoleRoute.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/frontend/src/consoleRoute.ts)
- [frontend/src/live.css](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/frontend/src/live.css)
- [frontend/src/main.tsx](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/frontend/src/main.tsx)
- [frontend/src/styles.css](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/frontend/src/styles.css)
- [frontend/src/workspaceFooter.css](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/frontend/src/workspaceFooter.css)
- [frontend/src/workspaceRefresh.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/frontend/src/workspaceRefresh.ts)

### frontend-tests

- [frontend/tests/actionPresentation.test.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/frontend/tests/actionPresentation.test.ts)
- [frontend/tests/apiCancellation.test.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/frontend/tests/apiCancellation.test.ts)
- [frontend/tests/consoleRoute.test.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/frontend/tests/consoleRoute.test.ts)
- [frontend/tests/workspaceRefresh.test.ts](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/frontend/tests/workspaceRefresh.test.ts)

### repository-config

- [.gitattributes](https://github.com/shah-hussain-bangash/nexus-ai-control/blob/389e63ae15800f92ec19ced5c36a725ebc5514cb/.gitattributes)

## Preservation, observed checks and next decision

PR #115 c0dd930 → #116 4e42cad → #118 624c410 ancestry remains preserved. Separately based #119 d721c21 is not an ancestor; its original canonical dispatch-membership regression remains exact. PR #118's later successful run 47774681432 belongs to 624c410, not this product. Existing product CI 49787108199 has 11 successful jobs/source guards and 7 verified artifact-ZIP digests; existing skips/warnings remain unchanged. [Exact CI/image records](https://github.com/shah-hussain-bangash/ai-security-governance/blob/bcfe2ef0d89e34b3ef0b9f251c221181abf0a782/projects/nexus-ai-control/evidence/dispatch-envelope-389e63a-2026-12-16/ci-completion.json).

The two local reconciliation/admission schedules and three real OPA HTTP checks remain separate bounded same-source supplements, not a new combined campaign. [Contention scope](acceptance/RECONCILIATION_ADMISSION_2026_12_16.md) · [OPA and unchanged 62 hosted skip occurrences](acceptance/LIVE_OPA_HTTP_AND_SKIPS_2026_12_16.md). Six Keycloak/one OCR case remain unexecuted in those reviewed current-source scopes. No further model/provider sampling is performed for this map.

Sixteen misleading historical entry points now begin with an explicit historical annotation and links to the active release. Their entire original bodies remain preserved after the prefix, including old revisions, dates, CI status, failures and limitations. Immutable raw evidence packets and their source-strict verifiers are untouched. The prefix means an old phrase such as “current source is803f7fd” is a historical statement, not current source identity.

Run `python -B docs/review/verify_procurement_review_scope.py` from this checkout for read-only Git/raw-numstat/classification, original-body preservation and 8-subtree/12-input binding checks. It also confirms all 14 release gates remain unaccepted. No API, database, test runner, network, binary, build, scan or model is invoked.

**Next maintainer decision:** review preservation and scope of [draft app PR #120](https://github.com/shah-hussain-bangash/nexus-ai-control/pull/120) with [security PR #2](https://github.com/shah-hussain-bangash/ai-security-governance/pull/2), including the proposed contract's scope, then decide conditional supersession of #115/#116/#118/#119. None is closed, retargeted, assigned, approved or merged here. All 14 gates remain unaccepted; image findings/adoption, independent bilingual/human accessibility/security, representative capacity/recovery, key custody and authorized customer/IdP/secrets/cloud/production acceptance remain pending. Independent English–Arabic review stays PENDING BY USER DECISION. No primary upgrade, paid resource or deployment. Testing remains archived; unrelated Cloud/MLOps/System Design drafts remain local. Synthetic local/hosted evidence is not production acceptance.
