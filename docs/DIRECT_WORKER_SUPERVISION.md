# Direct Windows virtual-environment worker supervision

7 December 2026. Local launcher source `b1f3d5d74c214b4120b96acbbb75f4b8319f8242`, tree `a02782cc0f24e32bc73cb67a7a8f8049fefb5a2b`, extends `a892b7eb011aff35ba5769753a45f9a0a8278079`. [Receipt and raw results](evidence/direct-worker-2026-12-07/receipt.json) bind final precommit bytes to committed source. **The earlier intermittent shutdown failure remains unresolved; this is a verified process-identity improvement.**

## Observation and behavior

A harmless sleeping-interpreter probe on the prior source confirmed that Windows CPython's virtual-environment executable starts a redirector: the `Popen` PID differed from the actual interpreter PID. The existing stop function did terminate both in that probe; it did not reproduce an orphan and does not establish the cause of the old full-run failure. The [baseline result](evidence/direct-worker-2026-12-07/baseline-result.json) is retained.

The [local launcher](../backend/nexus/local.py) now launches the base interpreter directly for a standard Windows CPython venv, setting a child-only `__PYVENV_LAUNCHER__` environment marker to preserve the active venv. Its supervision/stop handle therefore identifies the actual worker interpreter rather than the extra redirector. The parent environment is not modified by interpreter selection. Non-Windows, non-venv, missing-base, same-executable and frozen cases retain prior interpreter selection. Existing loopback binding, local-mode check, console interrupt restoration, worker command/settings, stop deadline and Ctrl+C assertions remain.

This follows the venv process-launch pattern in CPython's [3.12 multiprocessing implementation](https://github.com/python/cpython/blob/v3.12.0/Lib/multiprocessing/popen_spawn_win32.py) and [3.14 implementation](https://github.com/python/cpython/blob/v3.14.0/Lib/multiprocessing/popen_spawn_win32.py), also inspected in the installed 3.14.8 standard library. It relies on CPython implementation attributes/marker; other Python implementations and packaged/frozen distributions are not new acceptance claims. The Windows CI lane now creates an isolated venv before installing pinned test requirements and selecting the identity/native tests, so the venv case is exercised rather than skipped on a base interpreter. That hosted lane was not run here.

## Observed verification

| Check | Outcome |
| --- | --- |
| Final local Windows selection | 22 passed, 1 skipped, 0 failures/errors across 23 cases. |
| Selection coverage | Six interpreter/environment branches, one real venv PID/prefix/package/stop case, eight ownership/fault cases, two real API/worker Ctrl+C modes and existing local asset/listener checks. |
| Repeated native console check | Ten two-mode runs: 20 passed, 0 skips/errors/failures. Held survivor lists are empty and the unchanged port-release/deadline checks pass. |
| Platform skip | Existing POSIX shutdown assertion unavailable on Windows. Not a pass. |
| Original full suite | Historical 05553ab: 2,699 passed, 31 skipped, one failed native survivor case. Not rerun or replaced by these results. |

The deterministic identity case launches only an owned hidden sleeping interpreter, imports the same FastAPI version as its parent, confirms venv executable/prefix/base-prefix preservation and verifies that `stop_worker` stops its held interpreter process. It opens cleanup handles only after the existing creation-time ownership guards. The native console cases separately run a real disposable API/worker supplier verification and real Ctrl+C delivery. Final native records show four owned processes where the earlier redirector configuration showed five; there is no fixed-count exemption in the survivor assertion. The original unidentified survivor's cause remains unconfirmed.

The initial development selection also passed 22/23 with one POSIX skip before strengthening the package-version equality assertion. Its distinct raw report is retained and is not added to final totals. No dependency installation, persistent workspace schema/index change, primary-workspace restart or application UI change occurred locally. Earlier full-suite/frontend/browser/performance evidence retains its original source scope. Existing Starlette/httpx deprecation warnings remain.

Reproduce the Windows target from backend in a real CPython venv with pinned development requirements:

```powershell
python -m pytest tests/test_local_worker_identity.py tests/test_windows_process_scope.py tests/test_windows_local_shutdown.py tests/test_local_runtime.py -q -ra --junitxml=windows-local-results.xml
```

Keep operator database inputs unset; use the fresh test fixtures. The real venv identity case skips on other platforms or a base interpreter, and the native console cases require Windows. Other selection branches are unit-tested; actual Linux/Python3.12/hosted-lane behavior remains pending.

No push/PR/merge/deployment, cloud companion write or primary credential/database change. Native shutdown, exact-tree hosted CI/platform lanes, PostgreSQL, independent security/native provenance, external sandbox and deployment/load acceptance remain open. Earlier restricted checks stay pending; no expanded access/bypass. Companion drafts remain local and testing stays archived. [Prior native ownership investigation](NATIVE_PROCESS_OWNERSHIP.md) and [full regression](LOCAL_REVIEW_HANDOFF.md) keep their original results.
