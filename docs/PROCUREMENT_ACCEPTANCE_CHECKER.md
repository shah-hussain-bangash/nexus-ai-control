# Offline procurement acceptance record checker

The dependency-free Python checker tracks the evidence records for the
[eight procurement capabilities](GOVERNED_PROCUREMENT_CAPABILITIES.md). It reads
an operator-authored JSON manifest and local evidence files. It does not call
the API, connect to a customer sandbox, execute purchases, change application
readiness or grant production acceptance.

## Prepare and check

Use Python 3.12 or newer. Run from the repository root. Print the pending
template and save the output as UTF-8 in a private evidence directory using your
editor or operator tooling:

```sh
python scripts/check_procurement_acceptance.py --template
```

Set `source_revision` to the actual 40-character tested commit, `environment` to
the target identifier, and `requester`/`reviewer` to distinct non-sensitive
operator identifiers. All 24 checks start as `pending`. After review, record
`passed` or `failed`. A passed check must reference at least one nonempty file:

```json
{
  "status": "passed",
  "evidence": [
    {
      "path": "receipts/authorization.json",
      "sha256": "REPLACE_WITH_THE_FILE_SHA256_IN_LOWERCASE_HEX"
    }
  ]
}
```

This fragment is an editing example, not a passing fixture. Hash the actual
file bytes. File references use portable relative paths under the selected
evidence root; absolute paths, parent traversal, symlinks and Windows reparse
points are rejected. Each check supports at most four evidence files. The
manifest limit is 64 KiB, individual files 8 MiB and total bytes read per run
32 MiB, counting repeated references. Keep evidence files unchanged during a
check and use an operator-controlled directory. The checker does not fetch URLs.

```sh
python scripts/check_procurement_acceptance.py PRIVATE_MANIFEST.json --evidence-root PRIVATE_EVIDENCE_DIRECTORY --revision TESTED_40_CHARACTER_COMMIT --environment staging
```

| Exit | Meaning |
| --- | --- |
| 0 | All 24 operator-recorded checks say passed and referenced file hashes match. |
| 1 | Valid manifest/files, with one or more pending or failed checks. |
| 2 | Invalid input, missing or altered evidence, scope mismatch or usage error. |

The JSON report includes counts for each capability and always reports
`production_signoff: false` and `authenticated_evidence: false`. The checker
compares the expected revision/environment with the manifest declaration; it
does not establish that the evidence was collected at that revision or target.
Reviewer identifiers are declarations, not authenticated identities. Reusing a
file across checks is permitted, but a human reviewer must decide whether its
contents support every linked claim. Hash matches prove byte consistency only.
Use the existing signed-evidence verifiers separately where applicable.

Keep private manifests and evidence outside the public repository. Reports omit
the submitted paths, identities, file contents and raw exception messages.

## Verification

```sh
python -m unittest discover -s scripts/tests -p test_procurement_acceptance.py -v
```

The synthetic regression suite covers incomplete/failed records, evidence
hash mismatch, missing checks, same-identifier review, scope mismatch, path
restrictions, input/read bounds and CLI exit behavior. The dedicated
[CI workflow](../.github/workflows/procurement-acceptance.yml) runs these checks
on Windows and Linux with Python 3.12 and 3.14. These checks validate the checker;
they do not close customer sandbox or staging acceptance gates.
