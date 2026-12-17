# Native Windows process ownership investigation

7 December 2026. Test/CI source `2ad6ab379258d1dfe55bbf065c110a4c3b19d908`, tree `ab08f6555ad59abf172d0ff2048f005ffaeb552a`, extends `78f73cab92dc17a25de801c20e3c0a8bfe46a48c`. [Receipt and raw reports](evidence/native-ownership-2026-12-07/receipt.json) bind test/helper bytes and distinguish baseline, development and final checks. Application runtime is unchanged. **The original intermittent shutdown failure remains unexplained and open.**

## Finding and change

The native console test used parent PIDs alone to identify descendants. Windows can reuse a PID while an older surviving process still records that number as its parent. A numeric ancestry edge alone therefore cannot establish ownership. This is a concrete test-ownership weakness; no evidence identifies it as the cause of the earlier full-run survivor failure.

The [pure scope helper](../backend/tests/windows_process_scope.py) now checks child creation times against each verified current parent, excluding older, inaccessible or gone candidates and their branches. An unverifiable root fails closed. After opening a cleanup handle, the native test compares creation identity again to catch PID reuse between snapshot and handle acquisition. It closes mismatched/error handles. Console delivery permits only PIDs backed by verified held handles in the newly owned console; no process-name/port matching or operator configuration is used. Owned PID/image/creation metadata and survivor lists are recorded for subsequent diagnosis.

The real Ctrl+C assertion, verified-action prerequisite, port-release assertion and existing five-second survivor deadline remain. Genuine owned children are still checked, including the console host observed in current native runs. No production launcher/worker behavior was changed and no native assertion was skipped or weakened. The Windows CI command now includes the pure ownership tests; no hosted run was started.

## Observed checks

| Scope | Outcome |
| --- | --- |
| Before edits, source 78f73ca | Ten runs of both inherited Ctrl+C modes: 20 native cases passed. |
| Final native ownership helpers | Ten further two-mode runs: 20 native cases passed; recorded survivor lists empty. |
| Final Windows CI target selection | 15 passed, 1 skipped, 0 failures/errors across 16 cases. |
| Eight pure/fault cases within that selection | Current children/grandchildren, stale/recycled ancestry, unavailable/root identity, equal-resolution/unordered data, PID change before cleanup-handle open, and closure of acquired handles after query failure. |
| One skip | Existing POSIX process-shutdown assertion unavailable on Windows; not counted as a pass. |
| Earlier development selections | Two 14-case selections each had 13 passes/one POSIX skip before adding the last two handle-fault tests. Retained separately; not added to final selection totals. |

The native cases use fresh SQLite fixtures, hidden owned consoles and a real API/worker supplier verification. The test controls only its new console and validated process handles. There was no primary workspace operation. Final reports record each scoped process identity and empty survivor list. These local runs are not load/production or independent security acceptance.

The original [full regression](LOCAL_REVIEW_HANDOFF.md) remains 2,699 passed, 31 skipped and one failed Windows survivor case at 05553ab. Repeated local success does not erase that failure or prove why it happened. The new creation-time checks are supported by deterministic fault cases and native runs; representative/exact-tree Windows CI and a diagnostic capture of any recurrence remain dependencies. Frontend/browser/full backend suites were not rerun for this test/CI-only change. No new performance claim follows.

Run the Windows lane selection from backend with pinned development requirements and fresh fixtures:

```powershell
python -m pytest tests/test_windows_process_scope.py tests/test_windows_local_shutdown.py tests/test_local_runtime.py -q -ra --junitxml=windows-local-results.xml
```

Pure ownership cases also run without Windows console access as part of ordinary backend collection. PostgreSQL, independent security/native provenance, external business sandbox and deployment acceptance stay open. Prior unnamed restricted checks remain pending; no expanded-access retry/bypass. All commits and companion updates are local, testing stays archived and unrelated project/root ordering is unchanged.
