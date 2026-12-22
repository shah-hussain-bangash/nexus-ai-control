# DOCX quotation tables

Queued DOCX intake preserves the order of main-body paragraphs and rectangular
tables. A row is saved as a numbered table/row label followed by a JSON array of
literal cell strings. Empty cells keep their positions; multiple cell paragraphs
use escaped newlines. Arabic and English text, leading zeroes and decimal
strings remain literal. No quantity, formula, VAT or total is calculated.

Example review text:

```text
Synthetic quotation
Table 1 Row 1: ["Item","Quantity","Unit price"]
Table 1 Row 2: ["مضخة","001","125.00"]
VAT and totals require independent review.
```

The bounded scope permits eight tables, 500 rows in total, 32 columns per table
and 2048 UTF-8 bytes per cell. The existing 1 MiB source, 1 MiB main XML,
32 KiB extracted text and worker time/resource limits also apply. Tables must
be rectangular. Merged cells, skipped columns, nested tables, unsupported cell
wrappers and unsupported main-body blocks fail the whole extraction with fixed
codes; no partial result is made reviewable. There is no automatic truncation.

This is a logical main-body text view, not a Word renderer or a complete
representation of the source. Headers/footers, notes, comments, images, numbering,
styles, field evaluation and page layout are outside this view. Formatting and
revision semantics are not resolved. Use a clean source with accepted revisions
and compare the extracted text with the original, including any excluded parts.
The table label is an extraction position, not a physical page or an authenticated
source locator. Literal source strings can themselves contain labels.

The existing intake route, source hash, author/workspace/environment access,
lost-response key recovery, cancellation, expiry and reviewed publication remain
in force. Source bytes are private until the normal review process; extracted text
is not searchable until publication. Retries re-extract the retained immutable
source using the current parser. Previously indexed documents are not rewritten.
No schema migration or new dependency is required.

New results retain method `docx-text` and add bounded `docx_tables`,
`docx_rows` and `docx_columns` metadata. Historical method-only records remain
readable. Both the separate-process worker and the optional isolated extractor
image include the same parser module; actual image/deployment acceptance remains
separate.

The [focused regressions](../backend/tests/test_docx_tables.py) use disposable
synthetic quotations, including real child-process extraction and the normal
review/publication/ACL path. They do not establish representative customer
document quality, Arabic OCR quality, scanner acceptance or production readiness.
