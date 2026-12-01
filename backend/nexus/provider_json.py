"""Strict decoding after the adapter's bounded response read."""
import json
import math
import re

MAX_DEPTH = 64


def validate_media(headers, code='provider_response_invalid'):
    """A declared non-streaming JSON type is required when the header exists.

    Missing headers keep legacy compatibility. Parameters do not select the
    decoder: actual bodies always pass through the strict UTF-8 JSON decoder.
    """
    values = headers.get_list('content-type')
    if not values:
        return
    if len(values) != 1:
        raise ValueError(code)
    value = values[0]
    media = value.split(';', 1)[0].strip().lower()
    if (len(value) > 512 or any(ord(c) < 32 and c != '\t' or ord(c) == 127 for c in value) or
            not re.fullmatch(r"application/(?:json|[!#$%&'*+.^_`|~0-9a-z-]+\+json)", media)):
        raise ValueError(code)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate_key')
        result[key] = value
    return result


def finite_number(value):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError('non_finite_number')
    return number


def invalid_constant(value):
    raise ValueError('non_json_constant')


def decode(body, code='provider_response_invalid'):
    """UTF-8 JSON, unique keys and finite numbers, with bounded nesting.

    Inspect structure before recursive decoding. Quoted brackets and escaped
    quotes do not change nesting; the JSON parser still validates all syntax.
    Errors expose only a server-owned code, never a body or parser excerpt.
    """
    try:
        value = body.decode('utf-8')
        depth = 0
        quoted = escaped = False
        for char in value:
            if quoted:
                if escaped:
                    escaped = False
                elif char == '\\':
                    escaped = True
                elif char == '"':
                    quoted = False
            elif char == '"':
                quoted = True
            elif char in '[{':
                depth += 1
                if depth > MAX_DEPTH:
                    raise ValueError('nesting_limit')
            elif char in ']}':
                depth -= 1
        return json.loads(value, object_pairs_hook=unique_object,
                          parse_constant=invalid_constant, parse_float=finite_number)
    except (ValueError, RecursionError, OverflowError):
        raise ValueError(code) from None
