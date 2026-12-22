"""Source-defined delivery states plus scoped, versioned operator acceptance evidence."""
from urllib.parse import urlsplit
from typing import Literal
from fastapi import Request
from pydantic import Field, field_validator
from sqlalchemy import select, update
from .schemas import Strict
from .db import ReadinessEvidence, now, public
from .service import audit
from .security import fail
from .runtime_context import runtime_environment

# These are this project's workstreams, not a universal production checklist.
GATES = [
 ('customer_connectors','Customer business connectors','Engineering','partial','HTTP adapter, governed supplier checks, receipt recovery, approval-bound dispatch, unsigned evidence downloads, synthetic drills and a separate developer reference gateway with scoped durable receipts are implemented. Real customer mapping, sandbox purchase/idempotency/isolation acceptance and deployment evidence remain.','connectors'),
 ('durable_agents','Durable agent execution','Engineering','partial','Bounded pause/resume, approvals, cancellation, one-time scheduled starts, verified-supplier allowlist conditions, lease recovery, unsigned scoped run-evidence snapshots, human-reviewed saved-model workflow proposals with immutable source/preview identity, allowlisted origin metadata in unsigned workflow evidence and current-source checks with explicit preview discard and stale-review invalidation and a disposable synthetic agent-workflow drill are implemented. Local reference evidence has explicit producer/consumer grants, pinned source authority, reviewed publication/withdrawal/new revisions and original-intent recovery in the owner console; native NAWA identity/transport mapping remains separate. Autonomous planning loops, generated-plan quality, customer-workflow and deployment acceptance remain.','agentRuns'),
 ('document_ingestion','Document ingestion & OCR','Knowledge','partial','Authorized intake, local parsers, reviewed publication, queued literal UTF-8 TXT/Markdown extraction, bounded UTF-8 CSV and table-only XLSX stored-value extraction, bounded main-body DOCX quotation rows with literal cell positions, source-linked reviewer-entered quotation arithmetic with explicit decimal rounding and bounded two-source mapped-basket price comparison, OCR controls, deletion propagation and disposable intake checks are implemented. OCR quality, additional file formats and deployment acceptance remain.','documents'),
 ('semantic_retrieval','Semantic retrieval & reranking','Knowledge','partial','ACL-first LSA/BM25, document diversity, disabled-by-default local neural ranking and scoped stored-vector build/query APIs with dashboard controls, durable receipts, invalidation, bounded multi-index search, checkpointed background builds, bounded larger-corpus collections and optional local model passage reranking are implemented. Larger-scale indexing and representative model/bilingual/reranking acceptance remain.','knowledge'),
 ('document_permissions','Document-level permissions','Knowledge','partial','Source ACL enforcement across retrieval, indexing and deletion, plus read-only exact indexed-text copy review with visibility-filtered counts. Source ACL federation and representative deployment acceptance remain.','documents'),
 ('answer_evaluation','Bilingual answer evaluation','Knowledge','partial','Reviewer-labelled keyword and saved indexed-search metrics, precision targets, saved-run and same-query indexed-review comparisons, independent-account human labels on saved generated answers with current-source checks, synthetic retrieval checks and a disposable English/Arabic answer-control exercise with optional installed local Ollama are implemented. Representative generated-answer quality, grounding, refusal, broader poisoning, reviewer agreement and pilot acceptance remain.','evaluationlab'),
 ('provider_resilience','Provider resilience','Runtime','partial','Declared JSON media checks and strict UTF-8 provider JSON with unique keys, finite numbers and bounded nesting, typed non-streaming completion validation, explicit truncated/refused/filtered outcomes with scoped history filters and workflow-admission guards, elapsed-time completion checks, private fixed-category/stage/HTTP-status failure diagnostics preserved through usage reconciliation, uncertain-outcome accounting, owner-managed manual route pauses, optional per-route recorded-pending limits and admission limits over recorded unknown outcomes and disposable synthetic inference checks are implemented. Broader model-specific failure behavior, streaming/fallback if required, and live provider acceptance remain.','models'),
 ('traffic_controls','Inference traffic controls','Runtime','implemented','Shared-database admission limits, concurrency reservations and saturation behavior.','models'),
 ('usage_governance','Usage & cost governance','Runtime','partial','Owner-entered selected-call statement comparison, discrepancy/stale-ledger records, model-route admission ceilings and operator-defined monthly cost groups with exact ledger totals and unassigned attribution are implemented. Owner-reviewed preview-bound completed-call answer/excerpt retention with holds and preserved replay/accounting is implemented. Provider-verified invoice/account reconciliation, broader retention policies and provider-account aggregation remain.','usage'),
 ('identity_lifecycle','Identity & workload lifecycle','Governance','partial','Owner-reviewed existing-member subject binding/clearing, workspace-wide deactivation/session revocation, recoverable receipts and exact pilot SSO prebinding are implemented. Automated IdP provisioning/offboarding, verified MFA acceptance, workload federation and deployment acceptance remain.','settings'),
 ('workspace_lifecycle','Workspace & environment lifecycle','Governance','partial','Local lifecycle, membership isolation, reviewed prompt/guardrail/workflow copying with pinned reference remapping, model/connector draft copies with cleared credential references and reset connector permissions, and owner-reviewed reference business-limit promotion from staging to idle local targets are implemented. Receipt recovery is preserved. Lifecycle busy review includes retrieval, durable index jobs and notification intents, with inactive-environment fences for the monitor and dispatcher. Pilot lifecycle, other runtime configuration promotion and deployment acceptance remain.','settings'),
 ('secrets_network','Secrets & network isolation','Governance','partial','Optional bounded mounted-file inputs for startup authentication and per-dispatch provider/business credentials, conflict rejection and owner-only source status are implemented. Managed-secret custody, rotation acceptance and deployment-enforced egress isolation remain.','connectors'),
 ('telemetry_alerts','Telemetry, alerts & SLOs','Operations','partial','Environment-scoped owner thresholds, manual receipts and opt-in separately operated periodic database monitoring with pinned policies, stale-reading status and bounded recent transitions are implemented. Explicit owner-enabled signed HTTPS delivery of saved firing alerts with durable intents and no retries is implemented. Opt-in owner-pinned periodic firing-episode routing with a bounded queue and separately started one-attempt dispatcher is implemented. Append-only owner-reported uncertain-delivery reviews with correction history and stale-transport detection are implemented. Owner-configured recorded-inference completion/timeliness objectives with matured rolling windows, minimum volume and exact saved measurements are implemented. Owner-authenticated fixed operational-gauge Prometheus export, verified dashboard snapshot downloads and a disabled-by-default dedicated collector credential bound to an active owner/workspace/environment are implemented. Deployment process supervision, external collection/machine identity/logs/traces, independent live notification verification and representative service-objective acceptance remain.','observability'),
 ('audit_retention','Audit integrity & retention','Governance','partial','Unsigned supplier-check/workflow checksum exports, private unsigned quotation-input/arithmetic snapshots with renewed source access checks, standard-library offline quotation consistency checking and optional Ed25519 audit-metadata snapshots with independently trusted-key offline verification are implemented. Owner-managed explicit expired signed-snapshot payload retention, holds and preview-bound removal receipts are implemented. Signing-key trust/custody acceptance, immutable off-host archive, broader authenticated evidence, general retention rules and deployment acceptance remain.','audit'),
 ('recovery','Encrypted backup & recovery','Operations','partial','Quiesced snapshots, authenticated encrypted inspection, isolated SQLite recovery copies, opt-in declared-writer encrypted maintenance cycles, disposable SQLite drills and a CI PostgreSQL recovery rehearsal are implemented. A disposable reference-state recovery drill checks grants, withdrawn review pins, cancelled intents and pending independent approvals through one synthetic effect, with observed fixture-stage timings. Target supervisor/off-host/key-custody acceptance, deployment application/PostgreSQL recovery and measured production RPO/RTO remain.','operations'),
 ('cloud_delivery','Cloud deployment & rollback','Operations','partial','Reviewed images, TLS/private networking, staged rollout and recovery evidence.','operations'),
 ('security_load','Security & load acceptance','Validation','partial','Independent review, dependency/image scans, penetration and load/soak tests.','operations'),
 ('accessibility','Accessibility & device acceptance','Validation','partial','Quotation-review result headings receive visible focus with linked source/authority boundaries after valid arithmetic or comparison responses. Chromium regressions cover keyboard submission, native dialog tab boundaries, Escape, return to the opening control and late-response focus protection. Representative screen-reader, keyboard, contrast and responsive device acceptance across the target application remain.','operations'),
]


class EvidenceInput(Strict):
    outcome: Literal['not_tested','passed','failed']
    summary: str = Field(min_length=20, max_length=1000)
    reference: str = Field(default='', max_length=500)
    expected_version: int = Field(ge=0)

    @field_validator('summary')
    @classmethod
    def clean_summary(cls,value):
        value=value.strip()
        if len(value)<20:raise ValueError('Include the tested scope, environment and result.')
        return value

    @field_validator('reference')
    @classmethod
    def safe_reference(cls,value):
        if not value:return ''
        parsed=urlsplit(value)
        if parsed.scheme!='https' or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError('Use a credential-free HTTPS evidence URL without query or fragment.')
        return value


def readiness(db, org_id, environment=None):
    environment=runtime_environment(db,org_id,environment)
    evidence={r.gate:r for r in db.scalars(select(ReadinessEvidence).where(ReadinessEvidence.org_id==org_id,ReadinessEvidence.env==environment)).all()}
    gates=[]
    for key,title,group,delivery,required,view in GATES:
        row=evidence.get(key)
        gates.append({'id':key,'title':title,'group':group,'delivery':delivery,'required_evidence':required,'view':view,'evidence':public(row) if row else None,'accepted_for_current_scope':bool(delivery=='implemented' and row and row.outcome=='passed')})
    return {'total_workstreams':len(gates),'implemented':sum(g['delivery']=='implemented' for g in gates),'partial':sum(g['delivery']=='partial' for g in gates),'not_implemented':sum(g['delivery']=='not_implemented' for g in gates),'accepted':sum(g['accepted_for_current_scope'] for g in gates),'production_ready':all(g['accepted_for_current_scope'] for g in gates),'gates':gates,'boundary':'Delivery states are defined by this source release. Evidence is an operator attestation, not independent verification or certification. A recorded pass cannot implement missing software.'}


def register_readiness(app,factory,settings,human):
    @app.get('/v1/production-readiness')
    def report(request:Request):
        with factory() as db:
            user=human(request,db)
            return readiness(db,user.org_id)

    @app.put('/v1/production-readiness/{gate}')
    def record(gate:str,body:EvidenceInput,request:Request):
        definition=next((g for g in GATES if g[0]==gate),None)
        if not definition:fail(404,'GATE_NOT_FOUND','Production workstream not found.')
        with factory.begin() as db:
            user=human(request,db,True,'policy')
            if definition[3]=='not_implemented' and body.outcome=='passed':fail(422,'CAPABILITY_MISSING','This source release does not implement this capability. Evidence cannot mark it as passed.')
            environment=runtime_environment(db,user.org_id)
            row=db.scalar(select(ReadinessEvidence).where(ReadinessEvidence.org_id==user.org_id,ReadinessEvidence.env==environment,ReadinessEvidence.gate==gate))
            if row:
                changed=db.execute(update(ReadinessEvidence).where(ReadinessEvidence.id==row.id,ReadinessEvidence.org_id==user.org_id,ReadinessEvidence.env==environment,ReadinessEvidence.version==body.expected_version).values(outcome=body.outcome,summary=body.summary,reference=body.reference,version=ReadinessEvidence.version+1,updated=now(),author_id=user.id))
                if changed.rowcount!=1:fail(409,'STALE_VERSION','Another reviewer changed the evidence. Refresh before recording.')
                db.refresh(row)
            else:
                if body.expected_version!=0:fail(409,'STALE_VERSION','Refresh the current evidence version.')
                row=ReadinessEvidence(org_id=user.org_id,env=environment,gate=gate,outcome=body.outcome,summary=body.summary,reference=body.reference,author_id=user.id);db.add(row);db.flush()
            audit(db,user.org_id,user.id,'readiness.evidence_recorded',detail={'gate':gate,'outcome':row.outcome,'version':row.version,'summary':body.summary,'reference':body.reference})
            return public(row)
