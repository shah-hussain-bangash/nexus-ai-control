# Reviewed plain-text and Markdown intake

TXT and MD files can now use the existing queued extraction and publication-review flow. Direct text creation in the document library already exists; this increment adds an alternative that retains the original file hash and requires a separate publication decision. It does not remove or change the direct text workflow.

## Using the dashboard

1. Open the document intake queue and choose **Queue a document for extraction**.
2. Select a plain `.txt` or `.md` file, title, language and permitted readers. Extraction is automatic text extraction; forced OCR is disabled for these formats.
3. A separately operated ingestion worker extracts the file in the existing bounded subprocess. Uploading does not start a persistent worker. The source is not searchable yet.
4. Compare the extracted text with your source, check reader access and explicitly publish. Existing cancellation, retry, archival, expiry, stale-version and recovery controls continue to apply.

Markdown is literal source text throughout extraction, preview and document display. Headings, code fences, HTML, URLs, image references, includes and commands are not interpreted, fetched or executed. This does not classify document instructions as trusted or prevent a downstream model from following malicious text; content still requires review under the existing retrieval and inference boundaries.

## Limits and normalization

- Input: 1 byte to 1 MiB, UTF-8 with an optional leading BOM. UTF-16 and invalid UTF-8 are rejected. A filename extension is not a malware check.
- Extracted text: at most 32 KiB of UTF-8 bytes after normalization. English and Arabic use the same byte limit.
- CRLF and CR become LF; surrounding whitespace and a leading BOM are removed. Internal tabs, line breaks, punctuation, Markdown and Unicode text remain literal.
- Binary C0/C1 controls and DEL are rejected, except tab, CR and LF. Fixed error codes do not echo source text. Empty normalized files are rejected.
- No renderer, include resolver, network client, model provider, new parser dependency or new schema is introduced.

`GET /v1/ingestion-capabilities` advertises `txt`, `md`, `text_encoding` and `markdown_rendering`. Existing `POST /v1/ingestion-jobs` requests use the same fields and idempotency requirements. Extraction metadata uses `plain-text` or `markdown-text`, `text_encoding: UTF-8`, `text_rendering: literal`, no page count and zero OCR pages. The parent independently validates this protocol before saving the result.

Publication preserves original SHA-256 provenance and the selected document reader rules. The normal flow clears original bytes and pending extracted text after publication; review buffers are also subject to existing archival and expiry handling. Audit details do not include document body text.

## Verification scope

Disposable parser and real subprocess/API tests cover literal markup preservation, bilingual source, normalization, exact byte boundaries, invalid encodings and controls, required publication review, search visibility, provenance, author/reader/tenant isolation, idempotent publication and private-buffer cleanup. Related CSV, XLSX, extraction protocol, cancellation and completion-deadline tests protect the shared pipeline. Frontend checks cover file admission and the connected dashboard build.

This is local source development. No active app database, credentials, persistent workers, live providers or customer systems are changed. OCR quality, further file formats, representative document quality and deployment acceptance remain separate work.
