# Eight-phase synthetic validation

The selected customer-integration scope is the **synthetic reference system**.
Use this command to verify selected existing backend implementations across all
eight delivery phases. Passing the run does not implement missing enterprise
features or complete production acceptance.

## Run in a clean checkout

Use Python 3.12 with Git, the backend development requirements and the Tesseract OCR binary with English language data installed. The scan fixture is synthetic English text; Arabic retrieval controls are tested separately, and representative Arabic OCR quality remains open.
The hosted workflow uses a clean Linux checkout. Print the plan first:

```sh
python scripts/run_phase_validation.py
```

Execute all eight phases with a new private output directory under an existing
parent:

```sh
python scripts/run_phase_validation.py --run --output-dir /absolute/private/new-phase-run
```

The command refuses to reuse an output directory, write inside source folders,
or run beside a project/backend `.env` file. It launches fixed pytest argument
lists without a shell, using a restricted environment that excludes operator
NEXUS/cloud credentials, inherited Python paths and pytest overrides. Run from a
clean checkout without private configuration or data. Individual tests can start
disposable loopback services; no customer system or live provider is selected by
this matrix. Interruption or OS-level cleanup failures can leave disposable
fixture/process state that requires operator review.

Use `--phase customer_integration` to select one phase; repeat the option to
select several. A selected-phase pass covers only the requested subset. The
hosted workflow executes all eight. Linux is the tested full-matrix host; a
platform-specific skip produces an incomplete phase rather than a pass.

## Fixed selected coverage

| Phase | Regression files | Acceptance still open |
| --- | ---: | --- |
| 1. Customer integration | 6 | Customer ERP mappings, customer sandbox receipts and live integration acceptance. |
| 2. Governed workflows | 9 | Representative long-running customer workflows and any required general graph/parallel planning or compensation. |
| 3. Document AI and bilingual controls | 8 | Representative Arabic–English OCR/answer evaluation, customer source synchronization and deployment acceptance of the opt-in parser/malware isolation runtime. |
| 4. Identity and infrastructure controls | 5 | Deployed IdP/MFA, automated provisioning, managed secret custody/rotation and enforceable network isolation. |
| 5. Model resilience and cost | 6 | Live provider behavior, provider-verified billing and model-specific fallback/streaming where required. |
| 6. Audit and retention | 8 | Signing-key custody, immutable off-host archives and approved general retention policies. |
| 7. Monitoring and recovery | 7 | Supervised external monitoring, verified live alert delivery, target supervision/off-host acceptance of the backup scheduler and measured deployment recovery. |
| 8. Staging and release controls | 4 | Actual staging rollout/rollback, image/security triage, load/soak, accessibility/device testing and release sign-off. |

Selection version 9 contains 53 fixed backend regression files.
Both the JSON plan and each JSON/Markdown report list the selected repository-relative paths. Reports also record `selection_version` and `all_phases_selected`; a subset pass never implies all eight phases ran. The declared file list describes coverage, not successful execution. Test counts are collected from each run,
not hardcoded. The staging/release subset includes preflight, deployment-tooling
safety, local launcher and planned-interface contracts. It does not execute a
production deployment or replace the main frontend/browser/image CI jobs.

The expanded selection includes reference handoff, publication recovery and history in phase 1; pending-intent recovery and proposal source authority in phase 2; and scheduled-backup controls plus the restored-reference-state drill in phase 7. These remain synthetic reference contracts. Native NAWA identity, customer integration and deployment acceptance remain open. Version 3 added bounded DOCX quotation-table and reviewed-publication coverage in phase 3. Version 4 adds source-linked reviewer-entered quotation arithmetic, strict numeric contracts and current-source access checks. Version 5 adds private quotation snapshot export and renewed source-authority checks in phase 6. Version 6 adds standard-library offline quotation packet/expected-label/arithmetic verification in phase 6. Version 7 adds two-source mapped-basket comparison/current-source checks in phase 3. Version 8 adds fresh private two-quotation snapshot exports and renewed pair-access checks in phase 6. Version 9 adds offline pair snapshot/expected-label/arithmetic consistency coverage in phase 6; this supplies no authenticity or current-source authority. Earlier 38-file, version-2 46-file, version-3 47-file, version-4 48-file, version-5 49-file and version-6 50-file and version-7 51-file and version-8 52-file artifacts retain their original coverage.

## Evidence and failures

Each phase has a 300-second limit. A nonzero pytest exit, failure, error, skip,
timeout, invalid/missing XML report or unavailable/changed source checkpoint
prevents an overall pass. Remaining phases continue after a phase failure.

Outputs:

- `phase-report.json`: selection version, exact selected files, subset/all-phase indicator, per-phase observed test counts, elapsed seconds and source checkpoints.
- `phase-report.md`: human-readable result table and declared file selection.
- One JUnit XML file per executed phase.
- Temporary synthetic pytest fixture directories, retained for private diagnosis.

The runner captures a before/after fingerprint of Python files under
`backend/nexus`, `backend/tests` and `scripts`, plus the reported Git HEAD.
Matching checkpoints are diagnostic provenance, not authentication or proof that
source remained unchanged between reads. Dependencies, frontend code and
deployment state are outside this fingerprint.

Reports always retain `all_development_complete: false`,
`customer_acceptance: false` and `production_ready: false`. An eight-phase
synthetic pass means the **selected regression cases** passed with unchanged
source checkpoints. It does not mean the whole eight-phase roadmap is finished.

Exit 0 means the requested synthetic subset passed, exit 1 means the run is
incomplete/failed, and exit 2 means setup/publication failed. Raw child stdout and
stderr are not copied into the report; JUnit failures can include local fixture
details, so treat local artifacts as private. Review the JUnit file or rerun the
listed test files for diagnosis.

## Hosted verification

The [workflow](../.github/workflows/eight-phase-validation.yml) runs the runner's
failure/reporting tests, executes every phase and publishes the
`eight-phase-synthetic-evidence` artifact. Its separate disposable PostgreSQL
job checks revocation/accounting and deterministic provider-deadline behavior.
The workflow can be started manually after merge and runs for relevant pull requests.

[Runner source](../scripts/run_phase_validation.py) ·
[Runner regressions](../scripts/tests/test_phase_validation.py) ·
[Production roadmap](PRODUCTION_ROADMAP.md)
