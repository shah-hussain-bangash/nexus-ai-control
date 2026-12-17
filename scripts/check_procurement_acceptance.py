"""Check operator-recorded acceptance evidence offline, without granting sign-off."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import sys

MAX_MANIFEST = 65536
MAX_ARTIFACT = 8 * 1024 * 1024
MAX_TOTAL = 32 * 1024 * 1024
CHECKS = {
    'connector': ['authorization', 'idempotency', 'receipt_reconciliation'],
    'approval_policy': ['independent_review', 'payload_binding', 'dispatch_revalidation'],
    'durable_execution': ['restart_recovery', 'bounded_retry', 'ambiguous_effect'],
    'identity_isolation': ['mfa_revocation', 'workspace_isolation', 'worker_isolation'],
    'model_retrieval': ['bilingual_grounding', 'source_access', 'provider_cost_controls'],
    'audit_retention': ['trusted_key', 'retention_hold', 'off_host_archive'],
    'monitoring_recovery': ['alert_delivery', 'encrypted_restore', 'measured_rpo_rto'],
    'rollout_rollback': ['immutable_release', 'staged_rollout', 'rollback_rehearsal'],
}
BOUNDARY = ('Unsigned operator records and local file hashes only. No evidence-content '
            'authentication, independent test execution or production sign-off is performed.')


class InvalidRecord(ValueError):
    pass


def require(condition):
    if not condition:
        raise InvalidRecord('Invalid acceptance record or evidence file.')


def fields(value, names):
    require(type(value) is dict and set(value) == set(names.split()))


def identifier(value):
    require(type(value) is str and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}', value))


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result)
        result[key] = value
    return result


def reject_constant(value):
    raise InvalidRecord('Invalid acceptance JSON.')


def parse(raw):
    require(type(raw) is bytes and len(raw) <= MAX_MANIFEST)
    try:
        decoded = raw.decode('utf-8')
        depth = 0
        quoted = False
        escaped = False
        for char in decoded:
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
                require(depth <= 16)
            elif char in ']}':
                depth -= 1
        return json.loads(decoded, object_pairs_hook=unique,
                          parse_constant=reject_constant)
    except (UnicodeError, ValueError, RecursionError):
        raise InvalidRecord('Invalid acceptance JSON.') from None


def template():
    return {
        'format': 'nexus-procurement-acceptance-v1',
        'source_revision': '0' * 40,
        'environment': 'staging',
        'requester': 'requester-id',
        'reviewer': 'reviewer-id',
        'checks': {gate: {name: {'status': 'pending', 'evidence': []}
                          for name in names} for gate, names in CHECKS.items()},
    }


def artifact_digest(root, item, budget):
    fields(item, 'path sha256')
    name = item['path']
    require(type(name) is str and 0 < len(name) <= 240)
    # Portable relative paths only; no drives, streams, traversal or device names.
    parts = name.split('/')
    require(len(parts) <= 8)
    for part in parts:
        require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,63}', part))
        require(not part.endswith('.') and part.split('.')[0].upper() not in {
            'CON', 'PRN', 'AUX', 'NUL', *(f'COM{i}' for i in range(10)),
            *(f'LPT{i}' for i in range(10))})
    require(type(item['sha256']) is str and re.fullmatch(r'[a-f0-9]{64}', item['sha256']))
    candidate = root
    for part in parts:
        candidate = candidate / part
        require(not linked_path(candidate))
    resolved = candidate.resolve(strict=True)
    require(resolved.is_relative_to(root) and resolved.is_file())
    digest = hashlib.sha256()
    size = 0
    with resolved.open('rb') as source:
        while chunk := source.read(65536):
            size += len(chunk)
            budget[0] += len(chunk)
            require(size <= MAX_ARTIFACT and budget[0] <= MAX_TOTAL)
            digest.update(chunk)
    require(size > 0 and digest.hexdigest() == item['sha256'])


def linked_path(path):
    # Covers Windows junctions/reparse points on Python 3.11 as well as symlinks.
    return path.is_symlink() or bool(getattr(path.lstat(), 'st_file_attributes', 0)
                                    & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def check(record, root, revision, environment):
    fields(record, 'format source_revision environment requester reviewer checks')
    require(record['format'] == 'nexus-procurement-acceptance-v1')
    require(type(revision) is str and re.fullmatch(r'[a-f0-9]{40}', revision)
            and revision != '0' * 40 and record['source_revision'] == revision)
    identifier(environment)
    require(record['environment'] == environment)
    identifier(record['requester'])
    identifier(record['reviewer'])
    require(record['requester'].casefold() != record['reviewer'].casefold())
    fields(record['checks'], ' '.join(CHECKS))
    root = Path(root).resolve(strict=True)
    require(root.is_dir())
    budget = [0]
    summary = {}
    for gate, names in CHECKS.items():
        entries = record['checks'][gate]
        fields(entries, ' '.join(names))
        counts = {'passed': 0, 'pending': 0, 'failed': 0}
        for name in names:
            entry = entries[name]
            fields(entry, 'status evidence')
            status = entry['status']
            require(type(status) is str and status in counts)
            items = entry['evidence']
            require(type(items) is list and len(items) <= 4)
            require(status != 'passed' or bool(items))
            seen = set()
            for item in items:
                artifact_digest(root, item, budget)
                require(item['path'] not in seen)
                seen.add(item['path'])
            counts[status] += 1
        summary[gate] = counts
    complete = all(row['passed'] == len(CHECKS[gate]) for gate, row in summary.items())
    return {'record_status': 'complete' if complete else 'incomplete',
            'checks': summary, 'production_signoff': False,
            'authenticated_evidence': False, 'boundary': BOUNDARY}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', nargs='?')
    parser.add_argument('--template', action='store_true', help='Print a pending template')
    parser.add_argument('--evidence-root')
    parser.add_argument('--revision', help='Expected 40-character source commit')
    parser.add_argument('--environment', help='Expected environment identifier')
    args = parser.parse_args(argv)
    if args.template:
        if any((args.manifest, args.evidence_root, args.revision, args.environment)):
            parser.error('--template cannot be combined with checking arguments')
        print(json.dumps(template(), indent=2))
        return 0
    if not all((args.manifest, args.evidence_root, args.revision, args.environment)):
        parser.error('manifest, --evidence-root, --revision and --environment are required')
    try:
        path = Path(args.manifest)
        require(path.is_file())
        with path.open('rb') as source:
            record = parse(source.read(MAX_MANIFEST + 1))
        result = check(record, args.evidence_root, args.revision, args.environment)
    except (InvalidRecord, OSError, ValueError, RecursionError):
        print(json.dumps({'record_status': 'invalid', 'production_signoff': False,
                          'message': 'Invalid acceptance record or evidence file.',
                          'boundary': BOUNDARY}))
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0 if result['record_status'] == 'complete' else 1


if __name__ == '__main__':
    sys.exit(main())
