# Explicit typed quotation numeral conversion

The single and two-source quotation forms can preview supported typed numerals
before applying them to numeric fields. This is a literal character conversion,
not OCR, extraction, font recognition, correction or verification of source facts.
The existing arithmetic/API/export contracts continue to require plain digits.

## Supported input

Character identities follow the [Unicode Arabic code chart](https://www.unicode.org/Public/18.0.0/charts/nameslist/0600/).

| Input | Preview |
| --- | --- |
| Arabic-Indic digits `٠١٢٣٤٥٦٧٨٩` (U+0660–U+0669) | `0123456789` |
| Extended Arabic-Indic digits `۰۱۲۳۴۵۶۷۸۹` (U+06F0–U+06F9) | `0123456789` |
| Arabic decimal separator `٫` (U+066B) | `.` |
| Existing plain digits and decimal point | Preserved. |
| Grouping separators `٬` or `,`, whitespace, signs, symbols, unsupported glyphs or mixed digit families within one value | Refuse the entire preview; edit manually. |

Different numeric fields may use different supported digit families.
No grouping, sign, exponent, separator or missing digit is guessed or removed.
For example, `٢٣` becomes `23` and `٣٢` becomes `32`; the tool cannot decide
whether an OCR engine or operator entered the wrong digit.

Each entered numeric string is limited to 32 characters for preview, with up to
25 lines. Blank fields stay blank. Quantity, price, stated line amounts, subtotal,
tax rate, tax and grand total are eligible. Descriptions, item references, quote
labels, currency, dates and source text are unchanged.

## Review sequence

1. Enter values from a source in the quotation form.
2. Choose **Preview typed numeral conversions** for the relevant quotation.
   The typed form values remain unchanged. A focused heading and named table show
   every changed field with its exact original and converted strings.
3. Read every conversion against the source, then choose **Apply reviewed conversions**.
   That quotation's displayed numeric strings change. The old result and review
   confirmation are cleared. The other quotation's values remain unchanged.
4. Review the current values against the source and confirm the form again.
   Only then can the existing arithmetic or comparison request be submitted.

The preview makes no API call and applying it makes no API call. Draft changes,
disabled/busy state and closing/reopening invalidate its temporary preview.
If any nonblank numeric field needs manual editing, no partial preview can be
applied. Original preview strings are temporary client state, rather than saved
server evidence or browser storage.

Conversion preserves leading zeroes, precision and trailing zeroes literally.
It does not make an invalid numeric spelling valid: the existing quantity,
precision, amount, tax-rate and source-pin checks still apply. Exported evidence
contains the current reviewed plain-digit values, not a history of the original
typed numeral forms. Source-value, identity, item-equivalence and approval claims
remain false. No purchase or workflow is created.

## Verification boundary

[Frontend tests](../frontend/tests/quotationNumerals.test.ts) cover exact
character identities, the distinct two/three mappings, decimal spelling,
immutability, whole-preview refusal, partial entry, bounds and mandatory renewed
confirmation through the unchanged request builder.

[Connected browser cases](../backend/browser_tests/test_quotation_numerals.py)
cover both digit families, preview/apply/export, two-quote confirmation reset,
grouped-value refusal and invalidation after edits/reopening at narrow width.
They join the [three-engine matrix](QUOTATION_BROWSER_MATRIX.md), with zero
synthetic purchases required. Read the exact-head run before claiming a pass.

Arabic OCR quality, unfamiliar supplier layouts, naturally spaced/grouped
financial notation, representative bilingual validation, actual independent
review and target deployment acceptance remain open. Manual financial review
against the source remains required.

[Quotation walkthrough](QUOTATION_REVIEW_WALKTHROUGH.md) ·
[Remaining phases](REMAINING_DEVELOPMENT_PHASES.md)
