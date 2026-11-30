# Reviewed local business-policy promotion

Owners can preview and explicitly apply the staging reference business-policy limits to another assigned, active local environment. This is a first supported runtime-configuration promotion path. It does not promote all settings or establish deployment acceptance.

## Dashboard workflow

1. Select **staging**, open environment setup, and expand **Promote local business approval limits from staging**. This operation supports local mode with the reference policy engine, not OPA or pilot/cloud promotion.
2. Choose an active environment to which you are assigned as owner. The target must have no unfinished business actions, durable runs, ingestion or inference calls, retrieval operations, index jobs, or unresolved notification intents. No session may currently have that target selected. Switch those sessions away or sign them out first; the operation never signs users out for you.
3. Preview the current target approval threshold and maximum beside the proposed staging values. The preview warns when the target's zero purchasing limit will be replaced, the approval threshold increases or the maximum increases.
4. Review the four reference-policy boundary checks. These are deterministic checks, not customer or deployment acceptance.
5. Enter a reason and type **APPLY BUSINESS POLICY TO target-key**, using the exact target key shown, before applying.
6. Save the returned receipt. If the response is lost, recover the original promotion. **Cancel unapplied promotion** fences a late request if nothing was applied; if already applied, it recovers the original receipt and never reverses the policy.

Applying replaces the active target policy with a new version containing the staging approval and maximum limits. The previous target row is retained as inactive. Staging remains unchanged and the initiating session stays in staging. Grants, agents, tools, records, credentials, workload destinations, model budgets and other configuration are not copied. Existing or future granted purchases can become admissible under these limits, which is why explicit target confirmation is required.

There is no automatic rollback. A rollback should use a separate reviewed activation with current versions and deliberately chosen limits, retaining its own new policy revision.

## API and invariants

- `POST /v1/environment-policy-promotions/preview` with `{target_environment}` returns both policies, environment versions, limit-change flags, the count of passed boundary checks and `preview_digest`. It does not change policies or create a receipt.
- `POST /v1/environment-policy-promotions` with `{target_environment, preview_digest, confirmation, reason}` and a 16–100 character alphanumeric/underscore/hyphen `Idempotency-Key` applies the reviewed limits. Source, target, versions, membership, activity and limits are rechecked before admission.
- `POST /v1/environment-policy-promotions/recover` with `{key}` retrieves this owner's receipt in staging.
- `POST /v1/environment-policy-promotions/cancel` with `{key}` retrieves an existing receipt or creates a cancellation tombstone. The same key cannot later apply a promotion. Cancellation never deletes or reverses an applied policy.

All endpoints require an active owner session, current staging context and CSRF protection. Promotion requires assignment to both active environments. Recovery of an applied receipt also requires current target membership; restore that assignment through the normal reviewed membership controls if it was revoked.

Organization serialization coordinates admission with normal policy, runtime-context, membership and work-admission writes. Deliberate control-plane reads and writes use explicit workspace/environment predicates and do not retarget the request's runtime context. Target replacement also checks the reviewed policy ID/version/active flag. Previous policies remain retained.

Each environment must have exactly one active policy, and that policy must be its latest recorded revision. Source limits must pass the same amount shape and ordering used for normal policy activation. A target's initial zero/zero policy is supported. Invalid history, unsupported engine/mode, busy targets or stale previews fail without a partial promotion.

Receipt data records the source and previous target policy snapshots, new target policy ID/version and preview digest. It contains no credentials or application record data and is excluded from generic workbench history. The workspace is bounded to 1000 promotion/cancellation receipts. Existing receipt recovery and idempotent replay remain available at capacity.

## Verification scope

Disposable API checks verify read-only preview, explicit confirmation, versioned target replacement, preserved source/history/context, stale source/target/membership guards, unfinished background-work and selected-session fences, invalid policy history, boundary-test failure, role/CSRF/local-reference restrictions, private receipts, idempotency and cancellation. Related environment-copy, lifecycle and core environment-context tests protect the shared boundaries. Frontend tests cover retained uncertain intents and stale/busy/cancelled rejection; the connected dashboard build is checked.

No running application configuration, active database, credentials, live provider/customer system, merge or deployment is changed by this development increment. General configuration promotion, deployment lifecycle and representative acceptance remain separate work.
