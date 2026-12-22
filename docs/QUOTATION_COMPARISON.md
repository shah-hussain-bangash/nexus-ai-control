# Two-source quotation comparison

An operating reader can select **Compare two quotations** beside a source in
Document library, choose another currently readable indexed source and enter
both quotations against one ordered basket of up to 25 unique item references.
References and labels are case-sensitive after whitespace trimming. Each line's
description, quantity, unit price and stated total is entered separately.
Currency, subtotal, one entered tax rate, tax and grand total remain explicit.

Both source texts are available in the dialog. Changing a source clears that
quotation's entered values. Any edit clears the previous result and common
comparison confirmation. The source list is scoped and bounded to the existing
200-source workspace capacity. No values are put in browser storage.

## Read and calculation boundaries

`POST /v1/quotation-comparisons` requires CSRF, current operating permission,
two distinct document IDs/labels, exact source version/content hashes and explicit
confirmation that both quotations were compared and their item scope mapped.
The server fetches both complete source records in one SQL statement, in the
active workspace/environment, and checks the current reader ACLs and content
identities before returning either calculation. A missing, revoked, deleted,
foreign or inconsistent source prevents a partial comparison. A changed pin
requires a fresh source read.

This is a point-in-time source-pair read. It is not future authorization or a
lock on later source changes. Item equivalence and supplier identity are human
claims, not facts established from the documents by the comparison.

Each quotation uses the existing exact decimal/half-up arithmetic. A combined
price comparison is available only when both entered quotations have matching
arithmetic, currency, line count, per-position numeric quantities and one entered
numeric tax rate. Equivalent decimal spellings are accepted. Discounts, extra
charges, mixed rates and currency conversion are outside this scope.

If any check differs, the API returns `comparable: false`, bounded reason codes
and the two individual calculations. Ranked differences and the lower-total
label are withheld. The dialog exposes individual arithmetic for correction.

A comparable result shows each mapped row and subtotal/tax/grand-total differences
as **second minus first**. The lower entered grand total is a price observation;
it does not recommend a supplier or assess quality, delivery, commercial terms,
legal tax treatment, verified extraction or the equivalence of mapped items.
The browser validates source/account pins, eligibility reasons, exact integer-cent
differences and the lower-total label before displaying the result.

## Effects and evidence

The comparison is a read-only response with `Cache-Control: no-store`. No saved
comparison, audit row, workflow, approval, provider call or purchase is created.
Authority/identity/equivalence/source-value/acceptance flags stay false. Current
business execution and independent approval remain separate.

This format is not a single-quotation export and is not an input to the offline
single-quotation verifier. Saved comparison receipts, automated item mapping,
supplier verification and customer acceptance remain separate scope.

## Private comparison export

After comparison, **Download private comparison evidence JSON** calls
`POST /v1/quotation-comparisons/evidence`. It repeats CSRF, operating permission,
both source/access/pin checks and all calculations. It includes the exact entered
labels, descriptions, amounts, mapped references, opaque account/workspace scope
and source pins. Original source text and account names/emails/credentials are
excluded. Treat entered content as private.

Both comparable and incompatible outcomes can be downloaded; incompatible
outcomes retain reasons and withhold ranking. The browser checks the packet
shape, request/context/source pins, arithmetic and standard SHA-256 checksum
before download. The checksum is unsigned and provides no authenticity or future
access claim. No comparison or receipt is saved on the server. Closing the dialog
or changing context discards late replies.

**Reread first/second quotation source** fetches the current source and clears
that quotation's entered values, the result and common confirmation. The other
quotation's values remain available for review.

The new `nexus-quotation-comparison-evidence` format is intentionally separate
from single-quotation evidence. The existing offline single-quotation verifier
does not accept it. A separate [offline comparison verifier](OFFLINE_COMPARISON_VERIFICATION.md)
now checks both ordered source pins, quotation labels, mapped references, recorded
arithmetic and comparison outcome with independently supplied expected labels.
It shares the API's standard-library calculation and does not consult live access
or source state. Signed archives, retention enforcement, independent review and
customer acceptance remain open.

[Backend tests](../backend/tests/test_quotation_comparison.py) ·
[Frontend protocol](../frontend/src/quotationComparison.ts) ·
[Browser journeys](../backend/browser_tests/test_quotation_comparison.py)
