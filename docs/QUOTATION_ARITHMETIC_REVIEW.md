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
