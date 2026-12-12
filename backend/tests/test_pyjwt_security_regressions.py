"""Dependency security regressions; generated keys/tokens are disposable."""
import base64
import json
import sys

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519, ed448


def b64(value):
    return base64.urlsafe_b64encode(value).rstrip(b'=').decode('ascii')


def test_bounded_nested_payload_follows_parser_behavior():
    depth = min(max(sys.getrecursionlimit() + 100, 2000), 20000)
    header = b64(b'{"alg":"HS256"}')
    payload = b64(b'{"value":' + b'[' * depth + b'0' + b']' * depth + b'}')
    token = header + '.' + payload + '.'
    try:
        json.loads(base64.urlsafe_b64decode(payload + '=' * (-len(payload) % 4)))
    except RecursionError:
        with pytest.raises(jwt.DecodeError):
            jwt.decode(token, options={'verify_signature': False})
    else:
        assert isinstance(jwt.decode(token, options={'verify_signature': False})['value'], list)


def test_parser_recursion_failure_becomes_documented_token_error(monkeypatch):
    payload = b'{"synthetic":true}'
    token = b64(b'{"alg":"HS256"}') + '.' + b64(payload) + '.'
    original_loads = json.loads

    def controlled_loads(value, *args, **kwargs):
        if isinstance(value, bytes) and value == payload:
            raise RecursionError('controlled dependency regression')
        return original_loads(value, *args, **kwargs)

    monkeypatch.setattr(jwt.api_jwt.json, 'loads', controlled_loads)
    with pytest.raises(jwt.DecodeError):
        jwt.decode(token, options={'verify_signature': False})


@pytest.mark.parametrize('curve,private_type', [
    ('Ed25519', ed25519.Ed25519PrivateKey),
    ('Ed448', ed448.Ed448PrivateKey),
])
def test_okp_private_jwk_must_match_declared_public_key(curve, private_type):
    expected = private_type.generate()
    unrelated = private_type.generate()
    public = expected.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    private = expected.private_bytes(
        serialization.Encoding.Raw, serialization.PrivateFormat.Raw,
        serialization.NoEncryption())
    jwk = {'kty': 'OKP', 'crv': curve, 'x': b64(public), 'd': b64(private)}
    key = jwt.algorithms.OKPAlgorithm.from_jwk(json.dumps(jwk))
    token = jwt.encode({'sub': 'synthetic-regression'}, key, algorithm='EdDSA')
    assert jwt.decode(token, expected.public_key(), algorithms=['EdDSA'])['sub'] == 'synthetic-regression'
    jwk['d'] = b64(unrelated.private_bytes(
        serialization.Encoding.Raw, serialization.PrivateFormat.Raw,
        serialization.NoEncryption()))
    with pytest.raises(jwt.InvalidKeyError):
        jwt.algorithms.OKPAlgorithm.from_jwk(json.dumps(jwk))
