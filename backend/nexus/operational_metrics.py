"""Private, fixed-cardinality Prometheus gauges from one database reading."""
import math
from fastapi import Request
from fastapi.responses import Response, JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from .operational_alerts import signals
from .runtime_context import runtime_environment, validate_context
from .security import digest, fail

CONTENT_TYPE = 'text/plain; version=0.0.4; charset=utf-8'
FORMAT = 'prometheus-text-0.0.4'
METRICS = (
    ('oldest_queued_action_age_seconds', 'Age of the oldest currently queued business action; zero when none.'),
    ('unknown_action_count', 'Business actions with an unresolved unknown outcome.'),
    ('unknown_inference_count', 'Inference calls with an unresolved unknown outcome.'),
    ('overdue_pending_inference_count', 'Pending inference calls at least 300 seconds old.'),
    ('expired_ingestion_lease_count', 'Processing ingestion jobs whose worker lease has expired.'),
    ('expired_index_build_lease_count', 'Processing neural index jobs whose worker lease has expired.'),
    ('expired_agent_run_lease_count', 'Processing durable agent runs whose worker lease has expired.'),
    ('due_queued_agent_run_count', 'Queued durable runs whose next polling hint is due; not checkpoint authorization.'),
)
BOUNDARY = ('Read-only operational database gauges for the selected workspace/environment. '
    'No record contents, credentials, process/resource telemetry, uptime guarantee or production acceptance. '
    'A downloaded file is an unsigned point-in-time sample, not live monitoring.')


def render(reading, environment):
    validate_context('metrics', environment)
    values = reading['values']; sampled = reading['sampled_at']
    if (type(values) is not dict or set(values) != {name for name, _ in METRICS} or
            type(sampled) not in (int, float) or not math.isfinite(sampled) or not 0 <= sampled <= 253402300799):
        raise ValueError('Invalid metric reading')
    lines = []
    for name, help in METRICS:
        value = values[name]
        if type(value) is not int or not 0 <= value <= 2**63-1:
            raise ValueError('Invalid gauge value')
        metric = 'nexus_'+name
        lines.extend([f'# HELP {metric} {help}', f'# TYPE {metric} gauge',
            f'{metric}{{environment="{environment}"}} {value}'])
    metric = 'nexus_operational_sample_timestamp_seconds'
    lines.extend([f'# HELP {metric} Unix time at which this database reading began.', f'# TYPE {metric} gauge',
        f'{metric}{{environment="{environment}"}} {sampled:.3f}'])
    return '\n'.join(lines)+'\n'


def collect(db, user):
    environment = runtime_environment(db, user.org_id)
    try:
        reading = signals(db, user)
        content = render(reading, environment)
    except (SQLAlchemyError, ValueError, TypeError, KeyError, OverflowError):
        # A failed read must never resemble a healthy all-zero sample.
        fail(503, 'METRICS_UNAVAILABLE', 'No operational sample is available. Review database and application health.')
    return {'format': FORMAT, 'content_type': CONTENT_TYPE,
        'scope': {'workspace_id': user.org_id, 'environment': environment},
        'sampled_at': reading['sampled_at'], 'content': content,
        'sha256': digest(content), 'metric_families': len(METRICS)+1, 'boundary': BOUNDARY}


def register_operational_metrics(app, factory, human):
    @app.get('/v1/operational-metrics')
    def metrics(request: Request):
        with factory() as db:
            user = human(request, db, False, 'members')
            value = collect(db, user)
            return Response(value['content'], headers={'Content-Type': CONTENT_TYPE,
                'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff'})

    @app.get('/v1/operational-metrics/preview')
    def preview(request: Request):
        with factory() as db:
            user = human(request, db, False, 'members')
            return JSONResponse(collect(db, user), headers={'Cache-Control': 'no-store'})
