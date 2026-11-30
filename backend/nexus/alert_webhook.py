"""Server-owned HTTPS alert receiver. No request-supplied URL or HTTP retries."""
import hashlib
import hmac
import json
import re
import time
from urllib.parse import urlsplit
import httpx
from .runtime_context import validate_context
from .secret_inputs import read_secret, SecretInputError

CONTRACT = 'nexus-alert-v1'


def validate_webhook(settings):
    if type(settings.alert_webhook_enabled) is not int or settings.alert_webhook_enabled not in (0, 1):
        raise RuntimeError('Invalid alert webhook opt-in.')
    if not settings.alert_webhook_enabled:
        return
    try:
        if any(ord(char) < 33 or ord(char) > 126 for char in settings.alert_webhook_url):
            raise ValueError()
        parsed = urlsplit(settings.alert_webhook_url)
        host = (parsed.hostname or '').lower()
        if parsed.scheme != 'https' or parsed.username is not None or parsed.password is not None or parsed.query or parsed.fragment or parsed.port not in (None, 443):
            raise ValueError()
        if not re.fullmatch(r'[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?', host) or '..' in host or host != settings.alert_webhook_host.lower():
            raise ValueError()
        if not re.fullmatch(r'(?:/[A-Za-z0-9_-]+)*/?', parsed.path):
            raise ValueError()
        if len(settings.alert_webhook_url) > 500 or not re.fullmatch(r'NEXUS_[A-Z0-9_]{3,80}', settings.alert_webhook_secret_env) or settings.alert_webhook_secret_env.endswith('_FILE'):
            raise ValueError()
        validate_context(settings.alert_webhook_workspace, settings.alert_webhook_environment)
    except (ValueError, TypeError, RuntimeError, AttributeError):
        raise RuntimeError('Alert delivery requires a fixed HTTPS host/path, explicit workspace/environment and a named server secret.') from None


def profile(settings, org_id, environment):
    validate_webhook(settings)
    available = bool(settings.alert_webhook_enabled and
        settings.alert_webhook_workspace == org_id and settings.alert_webhook_environment == environment)
    parsed = urlsplit(settings.alert_webhook_url) if available else None
    destination = 'https://' + parsed.hostname.lower() + (parsed.path or '/') if available else ''
    binding = hashlib.sha256(json.dumps([CONTRACT, destination, org_id, environment],
        separators=(',', ':')).encode()).hexdigest() if available else ''
    return {'available': available, 'destination_binding': binding, 'contract': CONTRACT,
            'configured_host': parsed.hostname.lower() if available else '',
            'automatic_retries': False}


def signing_key(settings):
    try:
        value = read_secret(settings.alert_webhook_secret_env)
    except SecretInputError:
        value = ''
    if not 32 <= len(value) <= 4096 or not value.isascii() or any(ord(c) < 33 or ord(c) > 126 for c in value):
        raise RuntimeError('Alert signing input is unavailable, ambiguous or invalid.')
    return value


def deliver(settings, key, payload, *, transport=None):
    """Acceptance means a scoped protocol acknowledgement, not human receipt."""
    if not profile(settings, payload.get("workspace_id"), payload.get("environment"))["available"]:
        raise RuntimeError("Alert destination is disabled or outside the configured scope.")
    raw = json.dumps(payload, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode('ascii')
    if len(raw) > 16384:
        raise ValueError('alert_payload_limit')
    timestamp = str(int(time.time()))
    signature = hmac.new(key.encode('ascii'), timestamp.encode() + b'.' + raw, hashlib.sha256).hexdigest()
    headers = {'Content-Type': 'application/json', 'Accept': 'application/json', 'Accept-Encoding': 'identity',
        'Idempotency-Key': payload['notification_id'], 'X-Nexus-Contract': CONTRACT,
        'X-Nexus-Timestamp': timestamp, 'X-Nexus-Signature': 'sha256=' + signature}
    deadline = time.monotonic() + 5
    with httpx.Client(transport=transport, timeout=httpx.Timeout(5, connect=3),
                      follow_redirects=False, trust_env=False) as client:
        with client.stream('POST', settings.alert_webhook_url, headers=headers, content=raw) as response:
            if time.monotonic() >= deadline or response.status_code not in (200, 202):
                raise ValueError('alert_acknowledgement_unavailable')
            if response.headers.get('content-type', '').split(';')[0].strip().lower() != 'application/json':
                raise ValueError('alert_acknowledgement_invalid')
            if response.headers.get('content-encoding', '').lower() not in ('', 'identity'):
                raise ValueError('alert_acknowledgement_encoding')
            content = bytearray()
            for part in response.iter_bytes():
                if time.monotonic() >= deadline or len(content) + len(part) > 16384:
                    raise ValueError('alert_acknowledgement_limit')
                content.extend(part)
            result = json.loads(content)
            if type(result) is not dict or any(result.get(field) != payload[field] for field in
                    ('notification_id', 'workspace_id', 'environment')) or result.get('status') != 'accepted':
                raise ValueError('alert_acknowledgement_scope')
    if time.monotonic() >= deadline:
        raise ValueError('alert_deadline')
    return 'accepted'
