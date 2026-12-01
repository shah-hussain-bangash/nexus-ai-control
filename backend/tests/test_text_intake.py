"""Reviewed literal text intake with disposable files and the normal API."""
import pytest
from sqlalchemy import select, func
from conftest import auth
from test_ingestion import create, payload, detail, publish, control
from nexus.text_extraction import text_file, TextError, MAX_FILE, MAX_TEXT
from nexus.extraction_result import normalize_result
from nexus.ingestion import run_ingestion_once
from nexus.db import IngestionJob, KnowledgeDocument, Audit


def parse(tmp_path, data, format='txt', mode='auto'):
    path = tmp_path/('source.'+format)
    path.write_bytes(data)
    return text_file(path, tmp_path, {'format':format, 'mode':mode})


@pytest.mark.parametrize('format,method',[('txt','plain-text'),('md','markdown-text')])
def test_literal_bilingual_source_preserves_markup_links_and_commands(tmp_path,format,method):
    content = '# Pump دليل\n\n[external](https://example.invalid/private)\n![image](file:///private)\n<script>PRIVATE-MARKUP</script>\n```powershell\nRemove-Item example\n```\n!include private.txt'
    data = ('\ufeff  '+content.replace('\n','\r\n')+'\r\n').encode('utf-8')
    text, info = parse(tmp_path,data,format)
    assert text == content
    assert info == {'method':method,'pages':None,'ocr_pages':0,'review_required':True,
        'extraction_mode':'auto','text_encoding':'UTF-8','text_rendering':'literal'}
    assert normalize_result({'text':text,'info':info}) == {'text':text,'info':info}


@pytest.mark.parametrize('data,code',[
    (b'', 'FILE_SIZE_LIMIT'), (b'\xff','TEXT_ENCODING'),
    ('text'.encode('utf-16'),'TEXT_ENCODING'), (b'valid\x00text','TEXT_CONTROL_CHARACTERS'),
    (b'valid\x1btext','TEXT_CONTROL_CHARACTERS'), (b'valid\x7ftext','TEXT_CONTROL_CHARACTERS'),
    ('valid\u0085text'.encode(),'TEXT_CONTROL_CHARACTERS'),
    (b' \t\r\n','NO_EXTRACTABLE_TEXT'), (b'\xef\xbb\xbf','NO_EXTRACTABLE_TEXT'),
    (b'x'*(MAX_TEXT+1),'EXTRACTED_TEXT_LIMIT'),
    (('ع'*16385).encode(),'EXTRACTED_TEXT_LIMIT'),
    (b'x'*(MAX_FILE+1),'FILE_SIZE_LIMIT'),
])
def test_text_bounds_and_invalid_inputs_fail_without_partial_output(tmp_path,data,code):
    with pytest.raises(TextError) as error:parse(tmp_path,data)
    assert str(error.value) == code


def test_exact_byte_limit_and_line_normalization(tmp_path):
    assert len(parse(tmp_path,b'x'*MAX_TEXT)[0].encode()) == MAX_TEXT
    assert len(parse(tmp_path,('ع'*16384).encode())[0].encode()) == MAX_TEXT
    assert parse(tmp_path,b'a\rb\r\nc\nd\te')[0] == 'a\nb\nc\nd\te'
    with pytest.raises(TextError,match='UNSUPPORTED_EXTRACTION_MODE'):parse(tmp_path,b'content',mode='ocr')


@pytest.mark.parametrize('format',['txt','md'])
def test_subprocess_review_publication_provenance_and_reader_isolation(ctx,format):
    data = ('# textintakeneedle\n\nدليل صيانة\n<script>literal-only</script>\n[manual](https://example.invalid/no-fetch)').encode()
    body = payload(data=data,filename='manual.'+format,language='Bilingual')
    job = create(ctx,body)
    assert job['format'] == format and job['status'] == 'queued'
    assert create(ctx,body)['id'] == job['id']
    assert run_ingestion_once(ctx['db'],ctx['settings'])
    reviewed = detail(ctx,job['id'])
    assert reviewed['status'] == 'awaiting_review', reviewed
    assert reviewed['extracted_text'] == data.decode()
    assert reviewed['extraction']['text_rendering'] == 'literal'
    assert ctx['client'].get('/v1/documents/search?q=textintakeneedle').json()['items'] == []
    response = publish(ctx,reviewed)
    assert response.status_code == 200, response.text
    id = response.json()['document_id']
    assert publish(ctx,reviewed).json()['document_id'] == id
    document = ctx['client'].get('/v1/documents/'+id).json()
    assert document['provenance']['original_sha256'] == job['original_sha256']
    assert '<script>literal-only</script>' in document['content']
    assert ctx['client'].get('/v1/documents/search?q=textintakeneedle').json()['items'][0]['document_id'] == id
    auth(ctx,'approver')
    assert ctx['client'].get('/v1/documents/'+id).status_code == 404
    auth(ctx,'auditor')
    assert ctx['client'].get('/v1/documents/'+id).status_code == 200
    assert ctx['client'].get('/v1/ingestion-jobs/'+job['id']).status_code == 404
    auth(ctx,org='other')
    assert ctx['client'].get('/v1/documents/'+id).status_code == 404
    with ctx['db']() as db:
        stored = db.get(IngestionJob,job['id'])
        assert not stored.original_data and not stored.extracted_text
        assert db.scalar(select(func.count()).select_from(KnowledgeDocument)) == 1
        assert 'textintakeneedle' not in str(list(db.scalars(select(Audit.detail))))


def test_malformed_text_is_fixed_failure_without_source_leak_and_can_be_archived(ctx):
    job = create(ctx,payload(data=b'PRIVATE-TEXT\x00source',filename='bad.md'))
    assert run_ingestion_once(ctx['db'],ctx['settings'])
    failed = detail(ctx,job['id'])
    assert failed['status'] == 'failed' and failed['error_code'] == 'TEXT_CONTROL_CHARACTERS'
    assert 'PRIVATE-TEXT' not in str(failed) and 'extracted_text' not in failed
    assert publish(ctx,failed).status_code == 409
    assert control(ctx,failed,'archive').status_code == 200
    with ctx['db']() as db:
        assert not db.get(IngestionJob,job['id']).original_data
        assert db.scalar(select(func.count()).select_from(KnowledgeDocument)) == 0


@pytest.mark.parametrize('format',['txt','md'])
def test_capabilities_and_forced_ocr_rejection(ctx,format):
    h,_ = auth(ctx)
    caps = ctx['client'].get('/v1/ingestion-capabilities').json()
    assert format in caps['formats'] and caps['text_encoding'] == 'UTF-8 (optional BOM)'
    h['Idempotency-Key'] = 'invalid-text-ocr-001'
    response = ctx['client'].post('/v1/ingestion-jobs',headers=h,
        json=payload(data=b'content',filename='manual.'+format,extraction_mode='ocr'))
    assert response.status_code == 422 and response.json()['error']['code'] == 'UNSUPPORTED_EXTRACTION_MODE'
    assert not ctx['settings'].ingestion_ocr_enabled


@pytest.mark.parametrize('patch',[
    {'method':'pdf-text'}, {'text_encoding':'UTF-16'}, {'text_rendering':'html'},
    {'ocr_pages':True}, {'ocr_pages':1}, {'pages':1}, {'extraction_mode':'ocr'},
    {'review_required':False}, {'csv_rows':1}, {'xlsx_sheets':1},
])
def test_text_protocol_rejects_inconsistent_metadata(patch):
    info = {'method':'plain-text','pages':None,'ocr_pages':0,'review_required':True,
        'extraction_mode':'auto','text_encoding':'UTF-8','text_rendering':'literal',**patch}
    assert normalize_result({'text':'Safe source','info':info}) == {'error_code':'EXTRACTOR_RESULT_INVALID'}


def test_text_protocol_rejects_control_characters_even_from_a_forged_worker(tmp_path):
    _, info = parse(tmp_path,b'safe')
    assert normalize_result({'text':'private\x1bsource','info':info}) == {'error_code':'EXTRACTOR_RESULT_INVALID'}
