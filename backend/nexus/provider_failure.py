"""Fixed diagnostic vocabulary. Never persist exception text, bodies or headers."""
import httpx

CATEGORIES = frozenset({'timeout', 'transport_error', 'access_rejected', 'rate_limited',
    'upstream_server_error', 'redirect_rejected', 'http_non_success', 'response_invalid',
    'response_limit', 'deadline_exceeded', 'response_boundary', 'local_model_rejected', 'unclassified'})
STAGES = frozenset({'completion', 'local_metadata', 'adapter'})
INTERNAL_CODES = {
    'ollama_metadata_json_invalid': ('response_invalid', 'local_metadata'),
    'ollama_completion_json_invalid': ('response_invalid', 'completion'),
    'provider_deadline': ('deadline_exceeded', 'completion'),
    'provider_response_limit': ('response_limit', 'completion'),
    'provider_response_invalid': ('response_invalid', 'completion'),
    'provider_usage_invalid': ('response_invalid', 'completion'),
    'provider_output_invalid': ('response_invalid', 'completion'),
    'ollama_deadline': ('deadline_exceeded', 'adapter'),
    'ollama_response_limit_or_deadline': ('response_boundary', 'adapter'),
    'ollama_invalid_or_late_response': ('response_boundary', 'adapter'),
    'ollama_local_weights_required': ('local_model_rejected', 'local_metadata'),
    'ollama_invalid_capabilities': ('response_invalid', 'local_metadata'),
    'ollama_invalid_output': ('response_invalid', 'completion'),
    'ollama_invalid_output_or_usage': ('response_invalid', 'completion'),
    'ollama_invalid_or_late_completion': ('response_boundary', 'completion'),
}


def sanitize(value):
    if type(value) is not dict:
        return {'category': 'unclassified', 'stage': 'adapter', 'http_status': None}
    category = value.get('category'); stage = value.get('stage'); status = value.get('http_status')
    return {'category': category if type(category) is str and category in CATEGORIES else 'unclassified',
        'stage': stage if type(stage) is str and stage in STAGES else 'adapter',
        'http_status': status if type(status) is int and 100 <= status <= 599 else None}


class ProviderFailure(ValueError):
    def __init__(self, status, stage='completion'):
        category = ('rate_limited' if status == 429 else 'access_rejected' if status in (401, 403)
            else 'upstream_server_error' if 500 <= status <= 599 else 'redirect_rejected' if 300 <= status <= 399
            else 'http_non_success')
        self.diagnostic = sanitize({'category': category, 'stage': stage, 'http_status': status})
        super().__init__('Upstream response was not accepted; outcome requires review.')


def classify(error):
    if isinstance(error, ProviderFailure):
        return sanitize(error.diagnostic)
    if isinstance(error, httpx.TimeoutException):
        return {'category': 'timeout', 'stage': 'adapter', 'http_status': None}
    if isinstance(error, httpx.HTTPError):
        return {'category': 'transport_error', 'stage': 'adapter', 'http_status': None}
    # Only recognize exact server-owned codes. Never copy an exception's string
    # representation; arbitrary JSON/parser/transport details may contain data.
    if len(error.args) == 1 and type(error.args[0]) is str and error.args[0] in INTERNAL_CODES:
        category, stage = INTERNAL_CODES[error.args[0]]
        return {'category': category, 'stage': stage, 'http_status': None}
    return {'category': 'response_invalid', 'stage': 'adapter', 'http_status': None}
