"""Tiny synthetic XML fixtures; no amplification, external entities or customer data."""
import io
import zipfile

import pytest
from sqlalchemy import func, select

from nexus import extract_worker
from nexus.db import Audit, DocumentChunk, IngestionJob, KnowledgeDocument
from nexus.ingestion import run_ingestion_once
from test_ingestion import create, detail, payload, publish

MARKER = 'Bounded synthetic XML boundary marker'
NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'


def document_part(encoding='utf-8', *, dtd=False, bom=False, marker=MARKER):
    declaration = {'utf-8': 'UTF-8', 'utf-16-le': 'UTF-16LE', 'utf-16-be': 'UTF-16BE'}[encoding]
    text = '<?xml version="1.0" encoding="' + declaration + '"?>'
    if dtd:
        # One harmless attribute exercises the forbidden DTD boundary, not a DoS payload.
        text += '<!DOCTYPE w:document [<!ATTLIST w:t sample CDATA "synthetic">]>'
    text += f'<w:document xmlns:w="{NS}"><w:body><w:p><w:r><w:t>{marker}</w:t></w:r></w:p></w:body></w:document>'
    data = text.encode(encoding)
    return (b'\xef\xbb\xbf' + data) if bom else data


def container(part):
    output = io.BytesIO()
    with zipfile.ZipFile(output, 'w') as archive:
        archive.writestr('word/document.xml', part)
    return output.getvalue()


@pytest.mark.parametrize('encoding', ['utf-16-le', 'utf-16-be'])
@pytest.mark.parametrize('dtd', [False, True])
def test_docx_nul_encoded_parts_are_rejected_before_parser(tmp_path, monkeypatch, encoding, dtd):
    path = tmp_path / 'source.docx'
    path.write_bytes(container(document_part(encoding, dtd=dtd)))
    called = []
    original = extract_worker.ET.fromstring

    def observe(text):
        called.append(True)
        return original(text)

    monkeypatch.setattr(extract_worker.ET, 'fromstring', observe)
    with pytest.raises(extract_worker.ExtractError, match='^DOCX_XML_REJECTED$'):
        extract_worker.docx_file(path, tmp_path, {'mode': 'auto'})
    assert called == []


@pytest.mark.parametrize('bom', [False, True])
def test_supported_utf8_docx_text_remains_extractable(tmp_path, bom):
    path = tmp_path / 'source.docx'
    marker = MARKER + ' — مستند تجريبي'
    path.write_bytes(container(document_part(bom=bom, marker=marker)))
    text, info = extract_worker.docx_file(path, tmp_path, {'mode': 'auto'})
    assert text == marker
    assert info['method'] == 'docx-text' and info['review_required'] is True


@pytest.mark.parametrize('bom', [False, True])
def test_utf8_dtd_is_rejected_before_parser(tmp_path, monkeypatch, bom):
    path = tmp_path / 'source.docx'
    path.write_bytes(container(document_part(dtd=True, bom=bom)))
    monkeypatch.setattr(extract_worker.ET, 'fromstring', lambda text: pytest.fail('DTD reached parser'))
    with pytest.raises(extract_worker.ExtractError, match='^DOCX_XML_REJECTED$'):
        extract_worker.docx_file(path, tmp_path, {'mode': 'auto'})


@pytest.mark.parametrize('encoding', ['utf-16-le', 'utf-16-be'])
def test_encoded_dtd_intake_fails_with_audit_and_no_published_document(ctx, encoding):
    job = create(ctx, payload(data=container(document_part(encoding, dtd=True))))
    assert run_ingestion_once(ctx['db'], ctx['settings'])
    result = detail(ctx, job['id'])
    assert result['status'] == 'failed' and result['error_code'] == 'DOCX_XML_REJECTED'
    assert 'extracted_text' not in result
    assert publish(ctx, result).status_code == 409
    with ctx['db']() as db:
        assert not db.get(IngestionJob, job['id']).extracted_text
        assert db.scalar(select(func.count()).select_from(KnowledgeDocument)) == 0
        assert db.scalar(select(func.count()).select_from(DocumentChunk)) == 0
        events = [a for a in db.scalars(select(Audit)).all() if a.detail.get('job_id') == job['id']]
        assert any(a.event == 'intake.failed' and a.detail.get('error_code') == 'DOCX_XML_REJECTED' for a in events)
        assert not any(a.event == 'intake.published' for a in events)
        assert all(MARKER not in str(a.detail) for a in events)
