"""Collect measured image files; installed RECORD consistency is not publisher trust."""
import base64
import hashlib
import hmac
from importlib import metadata
from pathlib import Path
import sys


# Selected wheel distributions used by the image's native functional probes.
# This list does not inventory every installed extension or operating-system DSO.
SELECTED_NATIVE_DISTRIBUTIONS = ('numpy', 'pypdfium2', 'cryptography', 'psycopg-binary', 'Pillow')


def collect_native_artifacts():
    prefix = Path(sys.prefix).resolve()
    packages = []
    for name in SELECTED_NATIVE_DISTRIBUTIONS:
        distribution = metadata.distribution(name)
        files = []
        for entry in sorted(distribution.files or [], key=str):
            if '.so' not in entry.name:
                continue
            path = Path(distribution.locate_file(entry)).resolve(strict=True)
            try:
                relative = path.relative_to(prefix)
            except ValueError as error:
                raise RuntimeError('NATIVE_FILE_OUTSIDE_ENVIRONMENT') from error
            if not path.is_file():
                raise RuntimeError('NATIVE_FILE_NOT_REGULAR')
            expected = entry.hash
            if expected is None or expected.mode != 'sha256':
                raise RuntimeError('NATIVE_RECORD_SHA256_MISSING')
            contents = path.read_bytes()
            digest = hashlib.sha256(contents).digest()
            encoded = base64.urlsafe_b64encode(digest).decode('ascii').rstrip('=')
            if not hmac.compare_digest(encoded, expected.value):
                raise RuntimeError('NATIVE_RECORD_HASH_MISMATCH')
            files.append({'path_in_environment': relative.as_posix(),
                          'sha256': digest.hex(), 'size_bytes': len(contents),
                          'matches_installed_record': True})
        if not files:
            raise RuntimeError('NATIVE_FILES_MISSING:' + name)
        packages.append({'name': name, 'version': distribution.version, 'files': files})
    return {'format': 'nexus-native-artifact-manifest', 'format_version': 1,
            'selected_distributions': list(SELECTED_NATIVE_DISTRIBUTIONS),
            'packages': packages,
            'scope': 'Hashes of RECORD-listed Linux shared objects in the five selected wheel distributions '
                     'and unsigned installed RECORD consistency. Other wheel distributions, operating-system '
                     'libraries and CPython libraries outside the environment are not inventoried here. '
                     'Not independent publisher authentication, compiler/header/build-input provenance, '
                     'absence of vulnerabilities or organizational risk acceptance.'}
