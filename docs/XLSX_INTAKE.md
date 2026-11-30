# Bounded XLSX document intake

Document intake supports table-only XLSX files through the existing private
upload, bounded extraction, review and permission-controlled publication flow.
The worker reads stored cell values using Python's standard ZIP/XML libraries.
It does not start Excel, run formulas, fetch links or call a model provider.

## Supported representation

- Transitional OOXML XLSX packages with a workbook at `xl/workbook.xml`.
  Worksheet and shared-string targets are resolved through internal package
  relationships. Plain/inline/shared/rich text, raw numeric/date values, booleans
  and blank cells are supported. UTF-8 XML with an optional BOM is accepted.
- Up to four visible worksheets, 500 nonempty cell-bearing rows across them,
  row addresses 1–500 and columns A–AF (32). Sparse column positions are retained
  as empty strings. Source row numbers and sheet labels are included.
- Original bytes: 1 MiB; total extracted text: 32 KiB; each cell: 2048 UTF-8
  bytes. ZIP limits also apply: 200 members, 1 MiB expanded per member, 4 MiB
  expanded total and at most 100:1 expansion per member. XML depth/node limits
  apply. Combined limits can reject a workbook that meets individual limits.
- Only stored cell values are represented. Number/date formats, calculated
  display values, charts, comments, headers/footers and workbook appearance are
  not reproduced. Numeric/date serials are preserved as strings without
  conversion; booleans are represented as TRUE/FALSE. A leading zero is preserved
  when stored as text, but a numeric cell formatted with leading zeroes retains
  only its stored numeric value.

Each worksheet starts with `Sheet: "Data1"`; rows use `Row 2: ["sensor","","001"]`.
JSON quoting preserves line breaks, quotes, Unicode and empty sparse cells.
Reviewers must compare the extracted representation with the original workbook,
including the meaning of raw date/number values, before publication. Source
instructions remain untrusted reference text.

## Whole-file rejection

The worker rejects formula cells, including formulas with cached results. A
literal text cell beginning with "=" remains text and is never calculated.
Review/export literal values before uploading a workbook containing formulas.

Hidden sheets, hidden rows/columns, default-hidden rows, merged cells, filters,
drawings, embedded objects, unsupported relationship types and cell errors are
rejected. The package is table-only: binary members, macro-enabled content types,
external relationships and external workbook references are rejected. Strict
OOXML namespaces and alternative workbook locations are outside this increment.
ZIP directories, duplicate/noncanonical member paths, encrypted/unsupported ZIP
compression, invalid references, DTD/entity declarations and malformed XML are
rejected. Package members are read in memory; nothing is extracted to an
archive-supplied filesystem path. Only accepted internal relationships are
resolved, with no network access.

A rejected workbook produces a fixed error code, not raw XML, cell contents,
paths or parser exceptions. No partial document is published. Existing private
retry, cancellation, expiry and archive behavior applies; a separately operated
worker is still required for extraction and expired-buffer sweeping.

## Dashboard and API

Document intake's file selector accepts XLSX and disables forced OCR for it.
The form explains stored-value semantics and bounds. Detail view shows worksheet,
row and maximum-column counts, plus the existing extracted-text review screen.

`GET /v1/ingestion-capabilities` includes XLSX and its sheet/row/column/cell limits,
formula rejection and stored-value mode. `POST /v1/ingestion-jobs` reuses the
existing filename, base64 data, language, ACL and intent key. A ZIP signature is
required at admission; bounded worker parsing validates its workbook structure.
XLSM/XLS/ODS remain unsupported. Existing job recovery/control/publication APIs
retain their authentication, CSRF, organization/environment, author, version,
idempotency and review requirements. Original-byte checksums and existing
document provenance are preserved; publication clears pending source/text buffers.

Metadata uses `method: xlsx-stored-values`, `xlsx_sheets`, `xlsx_rows` and
`xlsx_columns`, with no page count, zero OCR pages and required review.
The parent normalizes these values and rejects contradictory, mixed-format,
boolean or out-of-bounds counts before storage. Existing format request
fingerprints are unchanged. No schema migration, dependency, environment setting
or automatic worker start is introduced.

## Focused verification

From `backend` in an isolated development checkout:

```text
python -m pytest tests/test_xlsx_intake.py tests/test_csv_intake.py tests/test_ingestion.py tests/test_extraction_results.py tests/test_ingestion_completion_deadlines.py -q
```

Checks use disposable source files/databases, including a real child extraction
process and the normal authenticated API for review-before-search, idempotent
publication, provenance, ACL boundaries, intent recovery and failure archival.
Parser checks cover sparse rows, bilingual rich/shared strings, exact limits,
literal formula-looking text, formula/hidden/external-content rejection,
invalid relationships, XML/ZIP bounds and sanitized protocol failures.

This completes the scoped XLSX source implementation. Representative customer
workbooks, OCR quality, malware scanning, additional formats and deployment
acceptance remain separate work. It does not establish production readiness.
