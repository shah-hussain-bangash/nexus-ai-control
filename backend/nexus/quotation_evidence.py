"""Private unsigned arithmetic snapshot; no persistent receipt or business I/O."""
from datetime import datetime, timezone
from . import __version__
from .security import digest
from .service import canonical

BOUNDARY = (
    'Private unsigned point-in-time snapshot of reviewer-entered values. '
    'The checksum detects accidental changes, not authenticity. Source access/version '
    'was checked for this export request; the file does not establish current source '
    'state, verified source values, independent review, legal tax treatment, supplier '
    'validity, purchase authority, customer acceptance or production readiness. '
    'Entered descriptions and financial amounts are included; source text, credentials '
    'and account names are excluded. No saved arithmetic receipt is created.'
)


def build_evidence(body, review, actor):
    payload = {
        'format': 'nexus-quotation-review-evidence', 'format_version': 1,
        'exported_at_utc': datetime.now(timezone.utc).isoformat(timespec='microseconds').replace('+00:00', 'Z'),
        'source_release': __version__,
        'scope': {'workspace_id': actor.org_id, 'account_id': actor.id,
                  'environment': review['source']['environment']},
        'entered_values': body.model_dump(), 'review': review,
        'all_development_complete': False, 'customer_acceptance': False,
        'production_ready': False, 'boundary': BOUNDARY,
    }
    return {'payload': payload, 'integrity': {
        'algorithm': 'sha256', 'canonicalization': 'sorted-ascii-json-v1',
        'digest': digest(canonical(payload)), 'authenticated_signature': False,
    }}
