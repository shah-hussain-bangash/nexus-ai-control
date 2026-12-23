# Synthetic quotation review: source to offline consistency

This walkthrough covers document review, exact arithmetic and a private evidence
download. The separate governed-purchase workflow still requires its own current
authority, typed request and independent approval. A lower entered price is not
supplier approval, a verified source fact or purchase authority.

## Prepare the local synthetic workspace

Run the [local pilot](LOCAL_PILOT_ACCEPTANCE.md) with the synthetic connector.
Sign in with a disposable operating account, select the staging environment and
open Document library. Use synthetic documents for portfolio demonstrations.

Upload two different TXT documents with these visible source contents:

```text
Synthetic quotation 1 — حساس sensor
Currency: AED
Quantity: 2; unit price: 10.00; line total: 20.00
Subtotal: 20.00; entered tax rate: 5%; tax: 1.00; grand total: 21.00
```

```text
Synthetic quotation 2 — حساس sensor
Currency: AED
Quantity: 2; unit price: 9.00; line total: 18.00
Subtotal: 18.00; entered tax rate: 5%; tax: 0.90; grand total: 18.90
```

Wait for each source to be indexed. Keep independently reviewed source IDs,
versions and content hashes for the later offline check.

## Review and download

1. Open the first source and choose **Compare two quotations**.
2. Select the second source, then expand both source-text sections. Give the
   first quotation the label **مورد أول 🛠**, keep **Second quotation** for the
   second and enter **حساس-1** as the first item reference.
3. Enter the descriptions, quantities, unit prices, line totals, currency,
   subtotal, tax rate, tax and grand totals from the displayed source contents.
   The application does not extract or establish the truth of the entered values.
4. Confirm **I compared both sources and mapped equivalent items, quantities
   and tax assumptions.** Choose **Compare entered quotations**.
5. Expect **Price comparison ready**, a grand-total difference of **-2.10 AED**
   (second minus first) and **Lower entered total: Second quotation.**
6. Choose **Download private comparison evidence JSON**. The request checks
   current operating access and both source pins again, then recalculates.
   The file contains private entered values, source pins and opaque account scope;
   it excludes original source text and account names/emails/credentials.
7. From a clean checkout, run
   `python scripts/verify_comparison_evidence.py --help`, then invoke that command
   with the downloaded path and all [required independent labels](OFFLINE_COMPARISON_VERIFICATION.md#independent-expected-labels).
   Supply the independently reviewed source pins, account/workspace/environment,
   both exact quotation labels and the ordered item reference. Expected exit: **0**.
   The summary must keep authenticity, freshness, human-review and approval claims false.

The downloaded JSON is unsigned and historical. No saved comparison, audit row,
provider call, workflow, approval or purchase is created by this review.

Keyboard users can submit an enabled calculation with Enter and reach the new
outcome heading directly. Escape closes the dialog and restores the opening
control. See [keyboard behavior and acceptance limits](QUOTATION_KEYBOARD_REVIEW.md).

## Check incompatible and historical outcomes

| Exercise | Expected behavior |
| --- | --- |
| Change the second currency to USD, then renew confirmation and compare. | The result reports different currencies and withholds ranking. Its downloaded packet is consistent but noncomparable: offline exit **1**. |
| Keep AED but enter 19 as the second stated grand total, then renew confirmation and compare. | Individual arithmetic reports the mismatch; combined ranking is withheld. Offline exit **1**, with arithmetic consistency false. |
| Supply version 2 as the expected second-source pin for the original version-1 file. | Offline exit **2** with a fixed failure summary. The file is unchanged and private values are omitted from stdout/stderr. |
| Replace the second source after downloading a version-1 packet. | The old file can still pass its original consistency check, with freshness false. A new export using stale dialog pins returns **409** and downloads nothing. |
| Use **Reread second quotation source** after replacement. | That quotation's entered values, the result and common confirmation are cleared. Read the new source, reenter values and confirm again. |

## Typed Arabic-Indic numeric input

For supported typed Arabic-Indic digits, use the explicit
[preview-and-apply conversion](TYPED_QUOTATION_NUMERALS.md), then renew the
source-review confirmation. Grouping, spaces and mixed families within a value
are refused for manual editing. This does not extract numbers or correct OCR.

## Browser-engine coverage

The [quotation browser matrix](QUOTATION_BROWSER_MATRIX.md) runs the same
download, offline round-trip, keyboard and narrow-viewport cases through
Chromium, Firefox and WebKit on Linux. Inspect the exact source run before
claiming a pass. This does not accept actual Safari, mobile hardware,
screen readers, customer integration or production deployment.

## Reproducible verification

The [connected browser regression](../backend/browser_tests/test_comparison_offline_roundtrip.py)
uses the built React console, real API, background synthetic worker and actual
Playwright download. It passes that exact UTF-8 file to the standard-library CLI
in a separate `-I -S -B` subprocess from a disposable directory.

Expected source/account labels come from fixture setup and authenticated context,
rather than the downloaded file. Four journeys cover comparable, currency and
arithmetic incompatibility, plus a historical download after source replacement.
Each checks the CLI's false authority flags, unchanged file bytes, private-summary
behavior and zero synthetic purchases. Browser round-trip coverage is separate
from the fixed 53-file backend phase selection.

Build the frontend and install the browser-test requirements/Chromium as described
in the [focused workflow](../.github/workflows/quotation-review.yml), then run from
`backend`:

```sh
python -m pytest browser_tests/test_comparison_offline_roundtrip.py
```

Passing synthetic checks does not accept representative quotation quality,
supplier/item equivalence, consenting independent review, signed archives,
retention enforcement, native/customer integration or production deployment.
