# Source-linked quotation arithmetic review

An authorized operating reader can open **Check quotation arithmetic** beside an
indexed document in Document library. Enter up to 25 lines and the quotation's
stated subtotal, tax rate, tax amount and grand total. Compare these inputs with
the quotation and confirm the comparison before checking. Editing an input
clears the displayed result and requires a fresh confirmation.

This is a stateless review aid. It does not extract numbers automatically or
prove that entered numbers occur in the source. It creates no approval,
supplier decision, workflow, purchase, model call or saved arithmetic receipt.

## Calculation policy

Only plain, nonnegative ASCII decimal strings are accepted; quantities must be
positive. Quantities allow six integer digits and three decimal places. Prices
and stated amounts allow nine integer digits and two decimal places. The entered
rate is between zero and 100 with up to three decimal places. AED, USD and EUR
are explicit labels; no conversion takes place.

Each quantity times unit price is rounded to two decimals using ROUND_HALF_UP.
Those rounded lines are summed to obtain the calculated subtotal. Tax is rounded
once from that subtotal and the entered rate, then added to obtain the calculated
grand total. Differences are **stated minus calculated**. A single mismatched
line or total makes `arithmetic_consistent` false. A quotation using another
rounding convention can legitimately differ and needs human assessment.

The scope is one entered rate with no discounts, extra charges, tax-inclusive
price conversion, mixed rates or other currency precisions. Tax eligibility,
legal rates and invoice compliance are not assessed. No rate is selected from
the source or recommended by the application.

## Source and access boundary

`POST /v1/documents/{id}/quotation-review` requires an authenticated operating
reader, CSRF, explicit comparison confirmation and the expected document version
and content hash. The existing workspace/environment and current source ACL
checks apply. Changed versions/hashes, deleted or unindexed sources and a stored
content/hash disagreement prevent calculation.

The response identifies the exact document snapshot checked at request time.
It is not a continuing entitlement, authenticated receipt, source citation for
individual entered values or execution authority. Later source/access changes
require another request; the checker does not modify existing workflow or
business approval rules. The browser discards closed/older requests, validates
returned source/request pins and never accepts approval or purchase claims in
an arithmetic result. Financial inputs and results are not put in browser
storage. The server returns `Cache-Control: no-store` and adds no persistent
quotation record or schema migration.

The fixed output flags `values_verified_from_source`, `approval_granted` and
`purchase_created` remain false; `provider_calls` is zero. Existing source
publication and purchase approval remain separate human decisions.

[API implementation](../backend/nexus/quotation_review.py) ·
[Backend tests](../backend/tests/test_quotation_review.py) ·
[Browser journeys](../backend/browser_tests/test_quotation_review.py)

Synthetic tests do not accept customer document quality, tax treatment,
independent-human review or production deployment.


## Private evidence download

After checking the entered totals, select **Download private quotation evidence
JSON**. Consistent and mismatched arithmetic can both be exported. The new
`POST /v1/documents/{id}/quotation-review/evidence` request reruns source,
scope, permission and comparison checks and recomputes the calculation before
preparing a file. A changed or inaccessible source prevents export and clears
the previous displayed result.

The file contains the entered descriptions/amounts, calculation and differences,
indexed source version/content hash, exporting account/workspace/environment
IDs, application release and UTC export timestamp. Source text, original file
contents, ingestion metadata, account names, emails and credentials are excluded.
Descriptions are single-line valid Unicode without control characters; numeric
strings retain their entered precision. Leading/trailing description whitespace
is normalized by the existing request model.

The browser checks exact request/context pins, allowlisted fields, false
approval/acceptance flags and the existing sorted-ASCII-JSON SHA-256 checksum
before starting the download. It discards closed, superseded or changed-context
requests. Exported data is not added to browser storage or a server-side quote
table. This does not establish source-value accuracy or independent human review.

The checksum detects accidental changes; the file has no authenticated signature.
Its account IDs and timestamp are application-reported metadata. It is a
point-in-time private snapshot, not a current entitlement or trusted execution
receipt. Later source/access changes cannot alter a file already downloaded.
The operator supplies the file's storage, retention and sharing policy; immutable
off-host archives and signing-key custody remain separate acceptance work.


## Offline snapshot checking

Use Python 3.12 or later to run the standard-library-only command below. No
backend dependencies, runtime configuration, database, provider or NEXUS server
are needed. The command reads the selected regular file with a 64 KiB limit and
does not modify it. JSON must use UTF-8, unique keys, bounded nesting and safe
integer numbers; entered amounts remain decimal strings.

Replace the uppercase placeholders with independently recorded labels for the
intended workspace/account and indexed source. The content hash is the indexed
document text hash, rather than a binary DOCX checksum.

```sh
python scripts/verify_quotation_evidence.py quotation.json --expected-workspace WORKSPACE_ID --expected-account ACCOUNT_ID --expected-environment staging --expected-document DOCUMENT_ID --expected-version 1 --expected-content-hash CONTENT_SHA256
```

The checker validates exact fields/types, unsigned checksum metadata, matching
labels, normalized entered values and the entire calculation, including every
difference and rounding-policy label. Monetary calculations are shared with the
API; they are not reimplemented in the CLI. The summary prints counts and
consistency flags, without descriptions, amounts, account IDs or source hashes.

| Exit | Meaning |
| --- | --- |
| 0 | Packet is internally consistent, expected labels match and entered arithmetic matches. |
| 1 | Packet is internally consistent and labels match, but it records arithmetic differences requiring review. |
| 2 | Missing, oversized, malformed, inconsistent or unexpected packet/labels, or invalid command arguments. |

A successful exit is not authenticity or approval. IDs and timestamps remain
application-reported data; matching caller-supplied labels does not authenticate
them. Every result keeps signature, source-freshness, source-value, independent
human review and approval/production claims false. A historical file can remain
internally consistent after its source has changed or become inaccessible.
Current authorization still requires the live NEXUS controls.

The CI subprocess tests use Python `-I -S -B` to demonstrate execution without
site packages, operator Python paths or application settings. They use disposable
synthetic files, including deliberately invalid local settings.
