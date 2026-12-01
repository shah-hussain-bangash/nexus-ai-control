"""Explicit scoped monitor process. Never starts from API startup."""
import argparse
import json
import time
from .config import Settings
from .db import database
from .operational_monitor import run_monitor_once
from .runtime_context import validate_context


def arguments(argv=None):
    parser = argparse.ArgumentParser(description='Opt-in local database signal monitor; no notification or remediation.')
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
                result = run_monitor_once(factory, settings, args.workspace, args.environment)
                print(json.dumps(result), flush=True)
            except KeyboardInterrupt:
                return 0
            except Exception:
                print(json.dumps({'status': 'monitor_unavailable', 'sampled': False}), flush=True)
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
