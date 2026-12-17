# Local procurement reproduction and operational boundaries

Assessed product **7309990cb39bea01586ea3fa5651871504814d56**, tree **fadf8fcc7ac5d3411619328f1faee2bf5fbbb0b9**, schema **12** / console **0.16.2**. [Current source-bound packet](https://github.com/shah-hussain-bangash/ai-security-governance/blob/c459de06b157a643bfe34fbfb2856dee0285f9cb/projects/nexus-ai-control/evidence/forced-surface-7309990-2026-12-17/README.md) · [Fresh CI/images](https://github.com/shah-hussain-bangash/ai-security-governance/blob/c459de06b157a643bfe34fbfb2856dee0285f9cb/projects/nexus-ai-control/evidence/forced-surface-7309990-2026-12-17/ci-completion.json) · [Source/dependency/component bindings](https://github.com/shah-hussain-bangash/ai-security-governance/blob/c459de06b157a643bfe34fbfb2856dee0285f9cb/projects/nexus-ai-control/evidence/forced-surface-7309990-2026-12-17/source/binding.json). Later documentation revisions preserve the eight product subtrees and 14 selected inputs; they are not another build or scan.

Current local operational evidence at this product revision:

- [Fresh GitHub recipe](https://github.com/shah-hussain-bangash/ai-security-governance/blob/adfd1fb02990257d96e74999a74627d309296ae9/projects/nexus-ai-control/evidence/github-recipe-7309990-2026-12-17/README.md): one complete network-clone/setup/launch/API-purchase/shutdown observation; distinct from the earlier local-clone eight-stage record and from the browser rehearsal.
- [Fresh local setup](https://github.com/shah-hussain-bangash/ai-security-governance/blob/621de83978ef57051ec38cdc80fd72793358930c/projects/nexus-ai-control/evidence/fresh-local-setup-7309990-2026-12-17/README.md): 8 stages passed, dependency consistency passed, npm snapshot reported zero findings, and 14 rebuilt assets matched. Disposable local clone, not a GitHub network clone.
- [Approved batches](https://github.com/shah-hussain-bangash/ai-security-governance/blob/9d65f03e8233fef863c66f63260ff143f98d8a4d/projects/nexus-ai-control/evidence/approved-burst-7309990-2026-12-17/README.md): 2 cases, 24 independently approved purchases, receiver/audit assertions and lookup-only lost-response recovery. In-process MockTransport; not network or sustained-load capacity.
- [Controlled native restart](https://github.com/shah-hussain-bangash/ai-security-governance/blob/91db73b2e9e1ce1aa00dfa2f840ae26f94ddd812/projects/nexus-ai-control/evidence/service-restart-7309990-2026-12-17/README.md): 2 cases preserved completed purchases and pending approvals; 4 owned console lifetimes exited with no survivors. Loopback HTTP, stub UI and mock store.
- [Abrupt worker loss after receiver commit](https://github.com/shah-hussain-bangash/ai-security-governance/blob/bb83f6e99f9e277ee500c99fd7944242442e9ccf/projects/nexus-ai-control/evidence/inflight-crash-7309990-2026-12-17/README.md): 1 case, one verified synthetic purchase, exactly one HTTPS POST and one authoritative GET. The unmodified replacement waited for the original 60-second lease naturally; no uncertain purchase replay. Separate synthetic receiver store, in-process control API.

The three pytest groups retain one existing TestClient warning each and zero failures/errors/skips. These are separate bounded local protocols; their timings do not establish representative capacity, network/full-workflow throughput or accepted SLO/RPO/RTO. All new owned state was removed. Older model/load/native/setup records retain their original sources. Both image holds and all 14 unaccepted release gates remain; synthetic local evidence is not production acceptance.

Use a new disposable checkout/state directory. The primary installation, schema, settings, credentials, databases and services remain preserved.

## Guarded disposable rehearsal

Use Windows PowerShell, Git, Python 3.14 and Node 22/24. Run the block below in a **dedicated new PowerShell terminal**, from a parent folder where a **new** demo directory may be created. An existing destination stops before cloning. The isolated child process clears inherited NEXUS/Python/package-tool overrides only in that child, preventing an inherited database URL or secret-file setting from redirecting this rehearsal to primary state. Public-registry configuration and caches live inside the new ignored `.venv`; parent environment/settings are preserved. The launcher reserves an available loopback port with `--port 0`; use the exact printed `http://127.0.0.1:...` URL.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $demoDirectory = Join-Path (Get-Location) 'nexus-procurement-demo-7309990'
    if (Test-Path -LiteralPath $demoDirectory) {
        throw 'Demo destination already exists. Choose a new empty destination.'
    }
    git clone https://github.com/shah-hussain-bangash/nexus-ai-control.git $demoDirectory
    if ($LASTEXITCODE -ne 0) { throw 'Clone failed; setup stopped.' }
    Push-Location -LiteralPath $demoDirectory
    try {
        git checkout --detach 7309990cb39bea01586ea3fa5651871504814d56
        if ($LASTEXITCODE -ne 0) { throw 'Checkout failed; setup stopped.' }
        powershell.exe -NoProfile -Command {
            $ErrorActionPreference = 'Stop'
            Get-ChildItem Env: | Where-Object {
                $_.Name -like 'NEXUS_*' -or $_.Name -like 'PIP_*' -or
                $_.Name -like 'NPM_CONFIG_*' -or
                $_.Name -in @('PYTHONPATH', 'PYTHONHOME', 'NODE_OPTIONS')
            } | ForEach-Object { Remove-Item -LiteralPath ('Env:' + $_.Name) }
            if ((Test-Path -LiteralPath '.venv') -or
                (Test-Path -LiteralPath 'backend/.env') -or
                (Test-Path -LiteralPath 'backend/data')) {
                throw 'Existing demo environment/state found; setup stopped.'
            }
            py -3.14 -m venv .venv
            if ($LASTEXITCODE -ne 0) { throw 'Virtual environment creation failed.' }
            $demoCache = Join-Path (Resolve-Path '.venv') 'demo-bootstrap'
            New-Item -ItemType Directory -Path $demoCache | Out-Null
            $env:PIP_CONFIG_FILE = 'NUL'
            $env:PIP_INDEX_URL = 'https://pypi.org/simple'
            $env:PIP_CACHE_DIR = Join-Path $demoCache 'pip-cache'
            $env:PIP_DISABLE_PIP_VERSION_CHECK = '1'
            $env:NPM_CONFIG_CACHE = Join-Path $demoCache 'npm-cache'
            $env:NPM_CONFIG_USERCONFIG = Join-Path $demoCache 'npm-user.rc'
            $env:NPM_CONFIG_GLOBALCONFIG = Join-Path $demoCache 'npm-global.rc'
            $env:NPM_CONFIG_REGISTRY = 'https://registry.npmjs.org'
            $env:NODE_OPTIONS = '--max-old-space-size=1536'
            New-Item -ItemType File -Path $env:NPM_CONFIG_USERCONFIG | Out-Null
            New-Item -ItemType File -Path $env:NPM_CONFIG_GLOBALCONFIG | Out-Null
            npm.cmd run setup
            if ($LASTEXITCODE -ne 0) { throw 'Setup failed; launcher not started.' }
            Push-Location -LiteralPath 'backend'
            try { & ../.venv/Scripts/python.exe -m nexus.local --port 0 }
            finally { Pop-Location }
        }
    }
    finally { Pop-Location }
}
```

Setup prints a generated local password. Keep that terminal private and omit sign-in/passwords from recordings. The supplied accounts are `owner@nexus.local`, `reviewer@nexus.local` and `auditor@nexus.local`. Use a dedicated temporary browser profile; tabs share sessions and cookies are not isolated by port. Within that demo profile, **Sign out** before switching accounts, or use genuinely separate browser profiles. Do not reuse a primary browser profile/session for this rehearsal. Keep the launcher terminal open; Ctrl+C there stops its owned API and worker. A failed setup leaves its new directory for private inspection; choose another new destination instead of deleting/reusing primary state.

The exact guarded command later [completed a fresh GitHub download, new setup/build and owned launcher check](https://github.com/shah-hussain-bangash/ai-security-governance/blob/adfd1fb02990257d96e74999a74627d309296ae9/projects/nexus-ai-control/evidence/github-recipe-7309990-2026-12-17/README.md) in 132.579s. Schema-12 startup, anonymous denial, independent API approval, one stored synthetic purchase and Ctrl+C shutdown passed; all six held process handles exited and the port closed. Thirty Python distributions were recorded, pip consistency passed, and 14 rebuilt assets matched. One earlier harness import failure and an initial metadata execution-access failure remain documented; setup/build warning scope is explicit. The new checkout, environment, caches and private state were removed. This is not a new manual browser or production acceptance result. The [earlier current-source local-clone setup](https://github.com/shah-hussain-bangash/ai-security-governance/blob/621de83978ef57051ec38cdc80fd72793358930c/projects/nexus-ai-control/evidence/fresh-local-setup-7309990-2026-12-17/README.md) actually completed eight stages and a synthetic API approval smoke; its exact environment, setup commands and cleanup retain that measured scope. Public-registry dependency resolution and generated state can change across later rehearsals. [Portfolio demonstration](PORTFOLIO_DEMO.md) separates an evidence tour from optional manual rehearsal.


The current source has fresh hosted dependency installs/builds/images, 4 local forced-colour cases, 14 keyboard journeys and 9 TLS/negative-lookup/encrypted-copy cases. Encrypted recovery uses quiesced same-version fixture state; receiver state remains a separate contract. Current hosted Windows and PostgreSQL/recovery reports retain their own scopes.

Earlier 389e63a setup/native/load records remain historical. Separate current-source setup, controlled restart, approved batches and abrupt-worker recovery records are linked above and in the documentation index; each retains its actual scope. Neither this guidance nor a synthetic drill supplies accepted SLO/RPO/RTO. No primary setup, migration, backup restoration or activation is authorized.

Only explicitly owned disposable processes/state were stopped/removed. [Eight-root cleanup](https://github.com/shah-hussain-bangash/ai-security-governance/blob/c459de06b157a643bfe34fbfb2856dee0285f9cb/projects/nexus-ai-control/evidence/forced-surface-7309990-2026-12-17/cleanup.json) · [Fresh local/hosted reports](https://github.com/shah-hussain-bangash/ai-security-governance/blob/c459de06b157a643bfe34fbfb2856dee0285f9cb/projects/nexus-ai-control/evidence/forced-surface-7309990-2026-12-17/README.md). All 14 release gates remain unaccepted with no reviewers/signoffs. Both image adoption decisions remain HOLD and all findings OPEN. Independent English–Arabic/reference/answer review remains PENDING BY USER DECISION; no reviewer is appointed or contacted. Human/AT accessibility, independent security/native provenance, representative capacity/fairness/recovery objectives, key custody/off-host recovery and separately authorized customer/real-IdP/managed-secret/cloud/production acceptance remain pending. No merge, primary upgrade, paid resource or deployment. Testing stays archived with its NEXUS-only proposal in app docs; Cloud/MLOps and System Design drafts stay local. Synthetic local/hosted evidence is not production acceptance.
