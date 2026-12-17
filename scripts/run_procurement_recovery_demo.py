"""Disposable synthetic lost-response recovery; no listener or customer system."""
import json
import logging
import os
from pathlib import Path
import secrets
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import uuid
import warnings

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
with warnings.catch_warnings():
    warnings.filterwarnings('ignore', message=r'Using `httpx` with `starlette\.testclient` is deprecated;.*')
    from fastapi.testclient import TestClient
from nexus.business_connector import HTTPBusiness, connector_identity
from nexus.business_reference import ReferenceBusinessStore, ReferenceCredential, create_reference_gateway
from nexus.mock_connector import UncertainOutcome

BOUNDARY = ('Synthetic connector recovery demonstration only. No control-plane approval, '
            'worker restart, live TLS, customer integration or production acceptance is established.')


def require(value):
    if not value:
        raise RuntimeError('synthetic_recovery_check_failed')


def counts(store):
    with store.connect() as db:
        return tuple(db.execute('SELECT count(*) FROM ' + name).fetchone()[0]
                     for name in ('operations', 'synthetic_purchases'))


def run_demo():
    variable = 'NEXUS_RECOVERY_DEMO_' + uuid.uuid4().hex.upper()
    require(variable not in os.environ and variable + '_FILE' not in os.environ)
    token = secrets.token_urlsafe(32)
    logger = logging.getLogger('nexus.http')
    previous_logging = logger.disabled
    try:
        logger.disabled = True
        os.environ[variable] = token
        settings = SimpleNamespace(
            business_connector='http', business_timeout_seconds=5,
            business_response_bytes=4096, business_ca_bundle='',
            business_base_url='https://reference.invalid/api/v1',
            business_host='reference.invalid', business_tenant='demo-tenant',
            business_token_env=variable)
        envelope = {'org_id': 'northstar', 'destination': connector_identity(settings),
                    'action': 'purchase:create', 'arguments': {
                        'supplier_id': 'SUP-DEMO-104', 'amount': '12500.00',
                        'currency': 'USD', 'purpose': 'Synthetic recovery ????'}}
        operation = 'recovery-demo-0001'
        calls = []
        with TemporaryDirectory(prefix='nexus-procurement-recovery-') as temporary:
            root = Path(temporary) / 'reference'
            store = ReferenceBusinessStore.create(root)
            grants = (ReferenceCredential(token, 'demo-tenant', 'northstar'),)
            with TestClient(create_reference_gateway(store, grants)) as gateway:
                def commit_then_timeout(request):
                    require(request.method == 'POST')
                    calls.append(request.method)
                    response = gateway.request(request.method, request.url.path,
                                               headers=dict(request.headers), content=request.content)
                    require(response.status_code == 201 and counts(store) == (1, 1))
                    raise httpx.ReadTimeout('Synthetic response loss after commit', request=request)

                adapter = HTTPBusiness(settings, transport=httpx.MockTransport(commit_then_timeout))
                try:
                    adapter.invoke(operation, envelope)
                except UncertainOutcome:
                    pass
                else:
                    raise RuntimeError('expected_uncertain_outcome')
                require(calls == ['POST'] and counts(store) == (1, 1))

            reopened = ReferenceBusinessStore.open(root)
            with TestClient(create_reference_gateway(reopened, grants)) as restarted:
                def lookup_only(request):
                    require(request.method == 'GET' and request.url.path.startswith('/api/v1/operations/'))
                    calls.append(request.method)
                    response = restarted.request(request.method, request.url.path,
                                                 headers=dict(request.headers), content=request.content)
                    return httpx.Response(response.status_code, content=response.content,
                                          headers={'Content-Type': 'application/json'})

                recovered_adapter = HTTPBusiness(settings, transport=httpx.MockTransport(lookup_only))
                result = recovered_adapter.lookup(operation, envelope)
                verified = recovered_adapter.verified_result(result, envelope)
                require(verified['external_ref'].startswith('SYN-PR-'))
                require(calls == ['POST', 'GET'] and counts(reopened) == (1, 1))
                require(recovered_adapter.lookup('missing-operation', envelope) is None)
                require(calls == ['POST', 'GET', 'GET'] and counts(reopened) == (1, 1))
        require(not Path(temporary).exists())
        return {'format': 'nexus-procurement-recovery-demo-v1', 'completed': True,
                'post_commit_timeout_observed': True, 'receipt_survived_reopen': True,
                'immutable_result_verified': True, 'purchase_post_count': calls.count('POST'),
                'receipt_lookup_count': calls.count('GET'), 'synthetic_purchase_count': 1,
                'missing_receipt_inconclusive': True, 'temporary_workspace_removed': True,
                'customer_acceptance': False, 'production_ready': False, 'boundary': BOUNDARY}
    finally:
        os.environ.pop(variable, None)
        logger.disabled = previous_logging


def main():
    try:
        result = run_demo()
    except Exception:
        print(json.dumps({'completed': False, 'failure': 'synthetic_recovery_could_not_complete',
                          'customer_acceptance': False, 'production_ready': False,
                          'boundary': BOUNDARY}))
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == '__main__':
    sys.exit(main())
