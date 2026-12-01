"""Fixed operator-bound collector credential, independent of browser sessions."""
import hmac
import re
from fastapi import Request
from fastapi.responses import Response
from sqlalchemy.exc import SQLAlchemyError
from .db import User
from .runtime_context import bind_runtime_context, environment_user_allowed, runtime_environment, validate_context
from .operational_metrics import collect, CONTENT_TYPE
from .security import fail

PATH = '/metrics/operational'
HEADER = 'X-Nexus-Operational-Metrics-Token'
FIELDS = ('operational_metrics_token', 'operational_metrics_workspace',
    'operational_metrics_environment', 'operational_metrics_owner_id')
BOUNDARY = ('Binding status only, not a tested collector connection. Dedicated startup credential; '
    'rotation requires restart. No secret, owner ID or configuration path is returned. '
    'External collection, credential custody and deployment acceptance remain separate work.')


def configured(settings):
    return all(getattr(settings, field) for field in FIELDS)


def validate_collector(settings):
    values = [getattr(settings, field) for field in FIELDS]
    if not any(values):
        return
    message = 'Scoped operational metrics require a distinct 32–16384 byte printable ASCII token, fixed workspace/environment and owner ID.'
    if not all(type(value) is str and value for value in values):
        raise RuntimeError(message)
    token, org, env, owner = values
    try:
        validate_context(org, env)
    except RuntimeError:
        raise RuntimeError(message) from None
    if (not token.isascii() or not 32 <= len(token) <= 16384 or any(not 33<=ord(c)<=126 for c in token) or
            not re.fullmatch(r'[A-Za-z0-9_-]{1,100}', owner) or
            token in (settings.secret, settings.agent_secret, settings.metrics_token)):
        raise RuntimeError(message)
    if settings.mode != 'local' and env != 'staging':
        raise RuntimeError('Pilot operational metrics support staging only.')


def authorized_owner(db, settings):
    org, env = settings.operational_metrics_workspace, settings.operational_metrics_environment
    user = db.get(User, settings.operational_metrics_owner_id)
    if (not user or user.org_id != org or not user.active or user.role != 'owner' or
            not environment_user_allowed(db, user.id, org, env, allow_non_staging=settings.mode=='local')):
        return None
    return user


def status(db, settings, user):
    same_scope = (configured(settings) and settings.operational_metrics_workspace == user.org_id and
        settings.operational_metrics_environment == runtime_environment(db, user.org_id))
    state = 'disabled' if not any(getattr(settings, field) for field in FIELDS) else 'not_bound_here'
    origin = 'not_disclosed'
    if same_scope:
        state = 'authorized' if authorized_owner(db, settings) else 'blocked'
        origin = settings._secret_input_sources.get('operational_metrics_token', 'supplied_at_startup')
    return {'state': state, 'credential_source': origin, 'endpoint': PATH, 'header': HEADER, 'boundary': BOUNDARY}


def register_collector_metrics(app, factory, settings, human):
    @app.get('/v1/operational-metrics/collector-status')
    def binding_status(request: Request):
        with factory() as db:
            user = human(request, db, False, 'members')
            return status(db, settings, user)

    @app.get(PATH, include_in_schema=False)
    def scrape(request: Request):
        if not configured(settings):
            fail(404, 'SCOPED_METRICS_DISABLED', 'Scoped collector metrics are not configured.')
        tokens = request.headers.getlist(HEADER)
        if len(tokens) != 1 or len(tokens[0]) > 16384 or not hmac.compare_digest(tokens[0].encode('utf-8'), settings.operational_metrics_token.encode('utf-8')):
            fail(403, 'SCOPED_METRICS_FORBIDDEN', 'Collector authentication failed.')
        if (request.query_params or request.cookies or any(name in request.headers for name in
                ('X-Nexus-Environment', 'X-Nexus-Context-ID', 'X-Nexus-Context-Revision'))):
            fail(400, 'SCOPED_METRICS_SELECTORS_FORBIDDEN', 'Use a cookie-free collector request without query or runtime-context selectors.')
        with factory() as db:
            bind_runtime_context(db, settings.operational_metrics_workspace, settings.operational_metrics_environment)
            try:
                user = authorized_owner(db, settings)
                if not user:
                    fail(403, 'SCOPED_METRICS_BINDING_REVOKED', 'The configured owner binding is no longer authorized.')
                request.state.authenticated_metrics_context = (user.id, user.org_id, settings.operational_metrics_environment)
                value = collect(db, user)
            except SQLAlchemyError:
                fail(503, 'METRICS_UNAVAILABLE', 'No operational sample is available.')
            return Response(value['content'], headers={'Content-Type': CONTENT_TYPE,
                'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff'})
