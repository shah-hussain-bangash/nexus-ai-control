"""Server-owned document pins from proposal review through the dispatch cutoff."""
import re
from sqlalchemy import select
from .db import KnowledgeDocument, DocumentChunk, DurableRun, DurableStep, User
from .documents import can_read
from .security import digest, fail, PERMISSIONS
from .service import canonical
from .runtime_context import runtime_environment, bound_runtime_context, environment_user_allowed

FIELDS = {'document_id', 'document_version', 'document_sha256', 'chunk', 'sha256'}


def valid_binding(value):
    if type(value) is not dict or type(value.get('version')) is not int or value['version'] not in (1, 2):
        return False
    if set(value) != ({'version', 'sources'} if value['version'] == 1 else {'version', 'sources', 'handoff'}):
        return False
    if value['version'] == 2:
        reference = value['handoff']
        if (type(reference) is not dict or set(reference) != {'evidence_id', 'revision', 'event_sha256'} or
                type(reference['evidence_id']) is not str or
                not re.fullmatch(r'[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}', reference['evidence_id']) or
                type(reference['revision']) is not int or not 1 <= reference['revision'] <= 20 or
                type(reference['event_sha256']) is not str or not re.fullmatch(r'[a-f0-9]{64}', reference['event_sha256'])):
            return False
    sources = value['sources']
    if type(sources) is not list or len(sources) > 5 or value['version'] == 2 and len(sources) != 1:
        return False
    seen = set()
    for pin in sources:
        if type(pin) is not dict or set(pin) != FIELDS:
            return False
        if (type(pin['document_id']) is not str or
                not re.fullmatch(r'[A-Za-z0-9_-]{1,64}', pin['document_id']) or
                type(pin['document_version']) is not int or pin['document_version'] < 1 or
                type(pin['chunk']) is not int or pin['chunk'] < 1 or
                any(type(pin[k]) is not str or not re.fullmatch(r'[a-f0-9]{64}', pin[k])
                    for k in ('sha256', 'document_sha256'))):
            return False
        identity = (pin['document_id'], pin['chunk'])
        if identity in seen:
            return False
        seen.add(identity)
    return True


def binding_current(db, user, org, environment, binding):
    if not valid_binding(binding) or not user or not user.active or user.org_id != org:
        return False
    context = bound_runtime_context(db)
    if context is not None and context != (org, environment):
        return False
    if binding['version'] == 2:
        from .reference_handoff import current
        if not current(db, user, org, environment, binding['handoff'], binding['sources']):
            return False
    for pin in binding['sources']:
        doc = db.scalar(select(KnowledgeDocument).where(KnowledgeDocument.id == pin['document_id'],
            KnowledgeDocument.org_id == org, KnowledgeDocument.env == environment).execution_options(populate_existing=True))
        if (not doc or not can_read(doc, user, environment) or doc.version != pin['document_version'] or
                doc.content_hash != pin['document_sha256'] or digest(doc.content) != pin['document_sha256']):
            return False
        chunk = db.scalar(select(DocumentChunk).where(DocumentChunk.document_id == doc.id,
            DocumentChunk.org_id == org, DocumentChunk.env == environment,
            DocumentChunk.document_version == doc.version, DocumentChunk.position == pin['chunk'] - 1
            ).execution_options(populate_existing=True))
        if not chunk or chunk.content_hash != pin['sha256'] or digest(chunk.text) != pin['sha256']:
            return False
    return True


def capture(db, user, saved):
    environment = runtime_environment(db, user.org_id)
    citations = saved.get('citations', [])
    library = saved.get('evidence_source') == 'document_library' or (
        type(citations) is list and any(type(c) is dict and c.get('source_kind') == 'document_library' for c in citations))
    binding = {'version': 1, 'sources': []}
    if not library:
        return binding
    if (type(citations) is not list or not 1 <= len(citations) <= 5 or
            any(type(c) is not dict or c.get('source_kind') != 'document_library' for c in citations)):
        fail(409, 'PROPOSAL_EVIDENCE_CHANGED', 'Current document-library evidence is required. Request a new proposal.')
    for citation in citations:
        doc = db.scalar(select(KnowledgeDocument).where(KnowledgeDocument.id == citation.get('document_id'),
            KnowledgeDocument.org_id == user.org_id, KnowledgeDocument.env == environment))
        if not doc:
            fail(409, 'PROPOSAL_EVIDENCE_CHANGED', 'Document evidence is unavailable.')
        binding['sources'].append({'document_id': doc.id, 'document_version': citation.get('document_version'),
            'document_sha256': doc.content_hash, 'chunk': citation.get('chunk'), 'sha256': citation.get('sha256')})
    if not binding_current(db, user, user.org_id, environment, binding):
        fail(409, 'PROPOSAL_EVIDENCE_CHANGED', 'Document evidence changed. Request a new proposal.')
    return binding


def origin_current(run):
    binding = run.definition.get('proposal_evidence')
    source = run.definition.get('handoff_source')
    if source is None:
        return not (type(binding) is dict and binding.get('version') == 2)
    return (type(source) is dict and set(source) == {'reference', 'review_digest', 'note_sha256'} and
            type(binding) is dict and binding.get('version') == 2 and source['reference'] == binding.get('handoff') and
            all(type(source[key]) is str and re.fullmatch(r'[a-f0-9]{64}', source[key])
                for key in ('review_digest', 'note_sha256')) and 'proposal_source' not in run.definition)


def require_run(db, run, user):
    if 'proposal_source' not in run.definition and 'handoff_source' not in run.definition:
        if 'proposal_evidence' in run.definition:
            fail(409, 'PROPOSAL_EVIDENCE_CHANGED', 'Evidence binding has no recorded proposal origin.')
        return
    if not origin_current(run) or not binding_current(db, user, run.org_id, run.env, run.definition.get('proposal_evidence')):
        fail(409, 'PROPOSAL_EVIDENCE_CHANGED', 'Proposal evidence is unavailable, stale, unpinned or unreadable. Review a new proposal.')


def action_current(db, action, user):
    binding = action.envelope.get('proposal_evidence')
    parents = []
    if action.principal.startswith('durable:'):
        parents = db.execute(select(DurableRun, DurableStep).join(DurableStep,
            (DurableStep.run_id == DurableRun.id) & (DurableStep.org_id == DurableRun.org_id) &
            (DurableStep.env == DurableRun.env)).where(
                DurableStep.action_id == action.id, DurableRun.org_id == action.org_id,
                DurableRun.env == action.env, DurableStep.org_id == action.org_id,
                DurableStep.env == action.env).limit(2)).all()
    if len(parents) > 1:
        return False
    parent, linked = parents[0] if parents else (None, None)
    if parent and ('proposal_source' in parent.definition or 'handoff_source' in parent.definition):
        expected = parent.definition.get('proposal_evidence')
        if (not origin_current(parent) or parent.author_id != action.requester_id or parent.agent_id != action.agent_id or
                digest(canonical(parent.definition)) != parent.payload_hash or
                parent.payload_hash != parent.request_digest or binding != expected or
                not binding_current(db, user, action.org_id, action.env, expected)):
            return False
        if action.envelope.get('action') == 'purchase:create':
            review = db.scalar(select(DurableStep).where(
                DurableStep.run_id == parent.id, DurableStep.org_id == action.org_id,
                DurableStep.env == action.env, DurableStep.position == linked.position - 1))
            reviewer_id = review.result.get('reviewer_id') if review and type(review.result) is dict else None
            reviewer = db.get(User, reviewer_id) if reviewer_id else None
            if (not review or review.kind != 'approval' or review.status != 'completed' or
                    review.result.get('decision') != 'approve' or not reviewer or
                    reviewer.id == action.requester_id or 'approve' not in PERMISSIONS.get(reviewer.role, set()) or
                    not environment_user_allowed(db, reviewer.id, action.org_id, action.env, allow_non_staging=True) or
                    not binding_current(db, reviewer, action.org_id, action.env, expected)):
                return False
        return True
    # Generic requests cannot create server-owned proposal pins.
    return binding is None
