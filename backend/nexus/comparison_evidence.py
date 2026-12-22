"""Private unsigned comparison snapshot; no saved receipt, source text or execution."""
from datetime import datetime, timezone
from . import __version__
from .security import digest
from .service import canonical

BOUNDARY = (
    'Private unsigned point-in-time comparison snapshot containing entered labels, descriptions and amounts. '
    'The checksum detects accidental changes, not authenticity. Both indexed sources and access rules were '
    'checked for this export request. Later source/access changes are not reflected in this file. '
    'Item equivalence, supplier identity, entered source values, commercial terms, legal tax treatment, '
    'independent review and purchase authority remain unverified. No saved comparison, audit row, '
    'workflow, approval or purchase is created. Source text, account names, emails and credentials are excluded.'
)


def build_comparison_evidence(body, comparison, actor):
    payload = {
        'format':'nexus-quotation-comparison-evidence', 'format_version':1,
        'exported_at_utc':datetime.now(timezone.utc).isoformat(timespec='microseconds').replace('+00:00','Z'),
        'source_release':__version__,
        'scope':{'workspace_id':actor.org_id,'account_id':actor.id,
                 'environment':comparison['scope']['environment']},
        'comparison_input':body.model_dump(mode='json'), 'comparison':comparison,
        'all_development_complete':False, 'customer_acceptance':False,
        'production_ready':False, 'boundary':BOUNDARY,
    }
    return {'payload':payload,'integrity':{
        'algorithm':'sha256','canonicalization':'sorted-ascii-json-v1',
        'digest':digest(canonical(payload)),'authenticated_signature':False,
    }}
