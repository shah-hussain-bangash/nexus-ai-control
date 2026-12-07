# DOCX XML encoding and declaration boundary

DOCX intake supports UTF-8 XML parts, including a UTF-8 BOM. Before calling ElementTree/Expat, the extraction worker rejects NUL-containing decoded text and DTD/entity declaration tokens. NUL-containing text could previously be reinterpreted by the parser as BOM-less UTF-16, hiding declaration tokens from the UTF-8 text check. The fix enforces the intended encoding boundary instead of relying on how the downstream parser detects encodings.

UTF-16 parts, including ones previously accepted accidentally without a BOM, are rejected. Valid UTF-8 text, including Arabic and a UTF-8 BOM, remains supported. Supporting further encodings would require an encoding-aware pre-parser policy and its own compatibility/security tests. This change does not install an Expat vendor patch, establish all parser vulnerability applicability, or close OS-package findings. File-size, worker resource/time bounds and human review remain separate controls.

`backend/tests/test_docx_xml_boundary.py` uses tiny synthetic fixtures with at most one harmless default attribute. Tests verify rejection before the XML parser, supported UTF-8 extraction, and normal intake behavior: failed job with `DOCX_XML_REJECTED`, `intake.failed` audit, no plaintext marker in audit, no document/chunks, and refused publication. No amplification payload, external entity, customer file or production database is used.

From `backend`: `python -m pytest tests/test_docx_xml_boundary.py tests/test_ingestion.py tests/test_xlsx_intake.py --basetemp <new-owned-temp-dir>`. An isolated review run preserves the pre-fix failures separately from the corrected results. Other upload formats and native-library patch/build provenance require separate evidence.

The existing candidate-image gate also exercises supported UTF-8 extraction and rejection of both encoded DTD variants against the actual runtime image. Those small checks add no parser tooling or dependency and use only the disposable probe directory. The native manifest, governed API and encrypted recovery checks remain separate evidence scopes.

## Offline recovery-evidence XML

`scripts/verify_recovery_evidence.py` applies the same NUL rejection before parsing JUnit XML from an evidence bundle. Its existing UTF-8 declaration check had the same encoding ambiguity. `backend/tests/test_recovery_evidence_verifier.py` rehashes tiny invented bundles with UTF-16LE/BE XML, with and without one harmless DTD default attribute, and requires `XML_FORMAT` before parser invocation. Run `python -m pytest backend/tests/test_recovery_evidence_verifier.py` from the repository root.

These are evidence-reader policy fixtures, not recovery runs. Successful offline consistency checks do not authenticate an unsigned report, prove a functioning restored application, or execute the bundle's scripts. The encoding fix preserves those boundaries.
