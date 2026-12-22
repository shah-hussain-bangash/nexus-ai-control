# Offline comparison snapshot consistency

Use `python scripts/verify_comparison_evidence.py --help` from a clean checkout.
The command needs only Python 3.12+ and the standard library. It reads one selected
regular JSON file, up to 256 KiB, and prints a bounded summary to stdout.
It loads no API, database, provider, runtime settings or dotenv configuration.
The existing single-quotation command retains its original format and behavior.

## Independent expected labels

The positional argument is the downloaded comparison JSON path. All flags below
are required. Obtain their values from your independently reviewed source
records and mapped basket, rather than treating labels in the unsigned file as
trusted identity.

| Flags | Expected values |
| --- | --- |
| `--expected-workspace`, `--expected-account`, `--expected-environment` | Opaque workspace/account IDs and environment key at export time. |
| `--expected-first-document`, `--expected-first-version`, `--expected-first-content-hash`, `--expected-first-label` | First source ID, positive integer version, lowercase 64-character SHA-256 content identity and exact quotation label. |
| `--expected-second-document`, `--expected-second-version`, `--expected-second-content-hash`, `--expected-second-label` | Second source ID, version, content identity and exact quotation label. Source and label must differ from the first. |
| `--expected-item-ref` | One mapped item reference. Repeat for every reference, in basket order, up to 25 unique references. |

Labels and references are case-sensitive and must already be normalized.
The quotation order matters because differences are second minus first.
Descriptions and amounts remain private file contents and are not printed.
The summary also omits quotation labels, source pins, account/workspace IDs and
item references. Success and failure both keep approval, authenticity, freshness,
source-value, item-equivalence, supplier-identity, independent-review, customer
acceptance and production readiness claims false.

## What is checked

The verifier checks supported format/version, exact fields/types, timestamp,
required independent labels, UTF-8 JSON bounds, duplicate keys, safe integers,
depth, the recorded standard SHA-256 checksum and normalized input contract.
It recalculates both quotations and the entire comparison through the same
standard-library calculation modules used by the API. Stored individual
calculations, reason order, eligibility, rows, totals, source pins, lower-total
observation and all false authority flags must match exactly.

| Exit | Meaning |
| --- | --- |
| 0 | Packet consistent with expected labels; entered quotations are comparable. |
| 1 | Packet consistent with expected labels; entered arithmetic or scope makes the quotations noncomparable. Ranking remains withheld. |
| 2 | File unavailable, oversized, unsupported, inconsistent, or expected labels do not match. A fixed failure result is printed without private file content. |

A valid recorded arithmetic mismatch is exit 1, rather than an invalid packet.
The command does not contact the source system, so an older correctly recorded
file can remain consistent after source replacement or revoked access. This
does not authorize any new source read or business operation. The unsigned
checksum cannot authenticate an author or protect against intentional rewriting.

Signed archives, server-side receipts, retention enforcement, supplier/item
verification, consenting independent review, native/customer integration and
deployment acceptance remain open.

The [guided synthetic walkthrough](QUOTATION_REVIEW_WALKTHROUGH.md) connects
source review, a real browser download and this CLI. Its
[browser round-trip regression](../backend/browser_tests/test_comparison_offline_roundtrip.py)
runs the isolated command on the actual UTF-8 downloaded file, with independent
expected source/account/basket labels and zero synthetic purchases.

[Comparison export](QUOTATION_COMPARISON.md) ·
[Verifier](../backend/nexus/comparison_verifier.py) ·
[Contract regressions](../backend/tests/test_comparison_verifier.py) ·
[Isolated CLI regressions](../scripts/tests/test_comparison_evidence_cli.py)
