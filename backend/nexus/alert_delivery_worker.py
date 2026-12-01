"""Separately started scoped queued-alert dispatcher. No retries."""
import argparse
import json
import time
from .config import Settings
from .db import database
from .runtime_context import validate_context
from .alert_routing import run_delivery_once


def arguments(argv=None):
    parser = argparse.ArgumentParser(description='Dispatch approved queued monitor alerts once per intent; no retry or remediation.')
    parser.add_argument('--workspace', required=True)
    parser.add_argument('--environment', required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--once', action='store_true')
    mode.add_argument('--run', action='store_true')
    args = parser.parse_args(argv)
    try:
        validate_context(args.workspace, args.environment)
    except RuntimeError:
        parser.error('Use a valid explicit workspace and environment.')
    return args


def main(argv=None):
    args = arguments(argv)
    settings = Settings.from_env()
    settings.validate()
    engine, factory = database(settings.database_url)
    try:
        while True:
            try:
                result = run_delivery_once(factory, settings, args.workspace, args.environment)
                print(json.dumps(result), flush=True)
            except KeyboardInterrupt:
                return 0
            except Exception:
                print(json.dumps({'status': 'delivery_worker_unavailable', 'attempted': None}), flush=True)
                if args.once:
                    return 1
            if args.once:
                return 0
            time.sleep(5)
    except KeyboardInterrupt:
        return 0
    finally:
        engine.dispose()


if __name__ == '__main__':
    raise SystemExit(main())
