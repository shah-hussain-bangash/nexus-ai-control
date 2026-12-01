"""Disposable table-only XLSX parsing and normal intake/publication boundaries."""
import io
import json
import zipfile
import pytest
from sqlalchemy import select, func
from conftest import auth
from test_ingestion import create, payload, detail, publish, control
from nexus.db import IngestionJob, KnowledgeDocument, Audit
from nexus.ingestion import run_ingestion_once
from nexus.xlsx_extraction import xlsx_file, XlsxError, NS, OFFICE, REL, CTYPE
from nexus.extraction_result import normalize_result

R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
DEFAULT_ROWS = '<row r="1"><c r="A1" t="inlineStr"><is><t>pumpxlsxneedle</t></is></c><c r="C1" t="inlineStr"><is><t>001</t></is></c></row>'


def workbook(rows=DEFAULT_ROWS, *, count=1, sheet_state='', sheet_extra='', patches=None, compression=zipfile.ZIP_STORED):
    parts = {
        '[Content_Types].xml': f'<Types xmlns="{CTYPE}"><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/></Types>',
        '_rels/.rels': f'<Relationships xmlns="{REL}"><Relationship Id="main" Type="{OFFICE}officeDocument" Target="xl/workbook.xml"/></Relationships>',
        'xl/workbook.xml': f'<workbook xmlns="{NS}" xmlns:r="{R}"><sheets>' + ''.join(f'<sheet name="Data{i}" sheetId="{i}" r:id="s{i}" {sheet_state}/>' for i in range(1, count+1)) + '</sheets></workbook>',
        'xl/_rels/workbook.xml.rels': f'<Relationships xmlns="{REL}">' + ''.join(f'<Relationship Id="s{i}" Type="{OFFICE}worksheet" Target="worksheets/sheet{i}.xml"/>' for i in range(1, count+1)) + '</Relationships>',
    }
    for i in range(1, count+1):
        parts[f'xl/worksheets/sheet{i}.xml'] = f'<worksheet xmlns="{NS}"><sheetData>{rows}</sheetData>{sheet_extra}</worksheet>'
    parts.update(patches or {})
    output = io.BytesIO()
    with zipfile.ZipFile(output, 'w', compression=compression) as archive:
        for name, text in parts.items():
            if text is not None:
                entry = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
                entry.compress_type = compression
                archive.writestr(entry, text)
    return output.getvalue()


def parse(tmp_path, data=None, mode='auto'):
    path = tmp_path/'synthetic.xlsx'
    path.write_bytes(workbook() if data is None else data)
    return xlsx_file(path, tmp_path, {'mode': mode})


def test_stored_values_sparse_positions_shared_rich_strings_and_bilingual_literals(tmp_path):
    rows = '<row r="2"><c r="A2" t="s"><v>0</v></c><c r="C2" t="inlineStr"><is><t>001</t></is></c><c r="D2"><v>45292</v></c><c r="E2" t="b"><v>1</v></c><c r="F2" t="inlineStr"><is><t>=1+1</t></is></c></row>'
    rels = f'<Relationships xmlns="{REL}"><Relationship Id="s1" Type="{OFFICE}worksheet" Target="/xl/worksheets/sheet1.xml"/><Relationship Id="strings" Type="{OFFICE}sharedStrings" Target="sharedStrings.xml"/></Relationships>'
    strings = f'<sst xmlns="{NS}"><si><r><t>حساس</t></r><r><t> sensor</t></r></si></sst>'
    text, info = parse(tmp_path, workbook(rows, patches={'xl/_rels/workbook.xml.rels': rels, 'xl/sharedStrings.xml': strings}))
    assert text.splitlines()[0] == 'Sheet: "Data1"'
    assert json.loads(text.splitlines()[1].split(': ', 1)[1]) == ['حساس sensor', '', '001', '45292', 'TRUE', '=1+1']
    assert info == {'method': 'xlsx-stored-values', 'pages': None, 'ocr_pages': 0, 'review_required': True, 'extraction_mode': 'auto', 'xlsx_sheets': 1, 'xlsx_rows': 1, 'xlsx_columns': 6}
    assert normalize_result({'text': text, 'info': info}) == {'text': text, 'info': info}


@pytest.mark.parametrize('rows,extra,state,code', [
    ('<row r="1"><c r="A1"><f>1+1</f><v>2</v></c></row>', '', '', 'XLSX_FORMULA_REJECTED'),
    (DEFAULT_ROWS, '', 'state="hidden"', 'XLSX_HIDDEN_CONTENT'),
    (DEFAULT_ROWS.replace('<row r="1">', '<row r="1" hidden="1">'), '', '', 'XLSX_HIDDEN_CONTENT'),
    (DEFAULT_ROWS, '<cols><col min="1" max="1" hidden="true"/></cols>', '', 'XLSX_HIDDEN_CONTENT'),
    (DEFAULT_ROWS, '<sheetFormatPr zeroHeight="1"/>', '', 'XLSX_HIDDEN_CONTENT'),
    (DEFAULT_ROWS.replace('<row r="1">', '<row r="1" ht="0">'), '', '', 'XLSX_HIDDEN_CONTENT'),
    (DEFAULT_ROWS, '<cols><col min="1" max="1" width="0"/></cols>', '', 'XLSX_HIDDEN_CONTENT'),
    (DEFAULT_ROWS, '<sheetFormatPr defaultRowHeight="0"/>', '', 'XLSX_HIDDEN_CONTENT'),
    (DEFAULT_ROWS, '<mergeCells><mergeCell ref="A1:C1"/></mergeCells>', '', 'XLSX_UNSUPPORTED_CONTENT'),
    (DEFAULT_ROWS, '<autoFilter ref="A1:C1"/>', '', 'XLSX_UNSUPPORTED_CONTENT'),
    (DEFAULT_ROWS, '<extLst/>', '', 'XLSX_UNSUPPORTED_CONTENT'),
    (DEFAULT_ROWS.replace('r="C1"', 'r="AG1"'), '', '', 'XLSX_COLUMN_LIMIT'),
    (DEFAULT_ROWS.replace('r="1"', 'r="501"').replace('A1', 'A501').replace('C1', 'C501'), '', '', 'XLSX_ROW_LIMIT'),
    (DEFAULT_ROWS+DEFAULT_ROWS, '', '', 'XLSX_MALFORMED'),
    (DEFAULT_ROWS.replace('r="C1"', 'r="A1"'), '', '', 'XLSX_MALFORMED'),
    (DEFAULT_ROWS.replace('r="C1"', 'r="C2"'), '', '', 'XLSX_MALFORMED'),
    ('<row r="1"><c r="A1" t="s"><v>100</v></c></row>', '', '', 'XLSX_MALFORMED'),
    ('<row r="1"><c r="A1" t="e"><v>#DIV/0!</v></c></row>', '', '', 'XLSX_UNSUPPORTED_CONTENT'),
    ('<row r="1"><c r="A1" t="inlineStr"><is><t> </t></is></c></row>', '', '', 'NO_EXTRACTABLE_TEXT'),
    (DEFAULT_ROWS.replace('pumpxlsxneedle', 'ع'*1025), '', '', 'XLSX_CELL_LIMIT'),
])
def test_unsupported_or_ambiguous_content_rejects_whole_workbook(tmp_path, rows, extra, state, code):
    with pytest.raises(XlsxError, match='^'+code+'$'):
        parse(tmp_path, workbook(rows, sheet_extra=extra, sheet_state=state))


@pytest.mark.parametrize('patches,code', [
    ({'xl/vbaProject.bin': b'private macro'}, 'XLSX_CONTAINER_REJECTED'),
    ({'../outside.xml': '<outside/>'}, 'XLSX_CONTAINER_REJECTED'),
    ({'xl/worksheets/sheet1.xml': '<!DOCTYPE x [<!ENTITY x "secret">]><x>&x;</x>'}, 'XLSX_XML_REJECTED'),
    ({'xl/worksheets/sheet1.xml': ('<?xml version="1.0"?><!DOCTYPE x [<!ENTITY x "secret">]><x>&x;</x>').encode('utf-16-le')}, 'XLSX_XML_REJECTED'),
    ({'xl/worksheets/sheet1.xml': '<broken>'}, 'XLSX_MALFORMED'),
    ({'xl/worksheets/sheet1.xml': '<x>'+'x'*1048576+'</x>'}, 'FILE_SIZE_LIMIT'),
    ({'xl/_rels/workbook.xml.rels': f'<Relationships xmlns="{REL}"><Relationship Id="s1" Type="{OFFICE}worksheet" TargetMode="External" Target="https://example.invalid/private"/></Relationships>'}, 'XLSX_CONTAINER_REJECTED'),
    ({'xl/_rels/workbook.xml.rels': f'<Relationships xmlns="{REL}"><Relationship Id="s1" Type="{OFFICE}worksheet" Target="../../../outside.xml"/></Relationships>'}, 'XLSX_CONTAINER_REJECTED'),
    ({'xl/_rels/workbook.xml.rels': f'<Relationships xmlns="{REL}"><Relationship Id="s1" Type="{OFFICE}worksheet" Target="worksheets/%2e%2e/sheet1.xml"/></Relationships>'}, 'XLSX_CONTAINER_REJECTED'),
    ({'xl/_rels/workbook.xml.rels': f'<Relationships xmlns="{REL}"><Relationship Id="s1" Type="{OFFICE}worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="bad" Type="{OFFICE}hyperlink" Target="worksheets/sheet1.xml"/></Relationships>'}, 'XLSX_CONTAINER_REJECTED'),
    ({'xl/workbook.xml': None}, 'XLSX_MALFORMED'),
])
def test_container_xml_and_relationship_rejections_do_not_expose_parser_details(tmp_path, patches, code):
    with pytest.raises(XlsxError, match='^'+code+'$'):
        parse(tmp_path, workbook(patches=patches))


def test_archive_expansion_duplicate_members_and_invalid_zip_are_rejected(tmp_path):
    with pytest.raises(XlsxError, match='XLSX_CONTAINER_LIMIT'):
        parse(tmp_path, workbook(patches={'padding.xml': '<x>'+'x'*100000+'</x>'}, compression=zipfile.ZIP_DEFLATED))
    output = io.BytesIO(workbook())
    with zipfile.ZipFile(output, 'a') as archive:
        with pytest.warns(UserWarning):
            archive.writestr('xl/workbook.xml', '<duplicate/>')
    with pytest.raises(XlsxError, match='XLSX_CONTAINER_REJECTED'):
        parse(tmp_path, output.getvalue())
    with pytest.raises(XlsxError, match='XLSX_MALFORMED'):
        parse(tmp_path, b'PK\x03\x04broken')


def test_exact_row_column_cell_sheet_limits_and_total_output_bound(tmp_path):
    rows = ''.join(f'<row r="{i}"><c r="A{i}" t="inlineStr"><is><t>x</t></is></c></row>' for i in range(1, 501))
    assert parse(tmp_path, workbook(rows))[1]['xlsx_rows'] == 500
    assert parse(tmp_path, workbook(DEFAULT_ROWS.replace('r="C1"', 'r="AF1"')))[1]['xlsx_columns'] == 32
    assert parse(tmp_path, workbook(DEFAULT_ROWS.replace('pumpxlsxneedle', 'ع'*1024)))[1]['xlsx_rows'] == 1
    assert parse(tmp_path, workbook(count=4))[1]['xlsx_sheets'] == 4
    with pytest.raises(XlsxError, match='XLSX_SHEET_LIMIT'):
        parse(tmp_path, workbook(count=5))
    with pytest.raises(XlsxError, match='XLSX_ROW_LIMIT'):
        parse(tmp_path, workbook(rows, count=2))
    many = ''.join(f'<row r="{i}"><c r="A{i}" t="inlineStr"><is><t>{"x"*500}</t></is></c></row>' for i in range(1, 81))
    with pytest.raises(XlsxError, match='EXTRACTED_TEXT_LIMIT'):
        parse(tmp_path, workbook(many))
    with pytest.raises(XlsxError, match='UNSUPPORTED_EXTRACTION_MODE'):
        parse(tmp_path, mode='ocr')


def test_real_child_extraction_requires_review_and_preserves_acl_provenance_recovery(ctx):
    body = payload(data=workbook(), filename='sensor.xlsx', language='Bilingual')
    job = create(ctx, body)
    assert job['format'] == 'xlsx' and create(ctx, body)['id'] == job['id']
    assert run_ingestion_once(ctx['db'], ctx['settings'])
    review = detail(ctx, job['id'])
    assert review['status'] == 'awaiting_review', review
    assert review['extraction']['xlsx_rows'] == 1 and 'pumpxlsxneedle' in review['extracted_text']
    assert ctx['client'].get('/v1/documents/search?q=pumpxlsxneedle').json()['items'] == []
    headers, _ = auth(ctx)
    assert ctx['client'].post('/v1/ingestion-jobs/recover', headers=headers, json={'key': 'intake-upload-key-001'}).json()['id'] == job['id']
    result = publish(ctx, review)
    assert result.status_code == 200, result.text
    identifier = result.json()['document_id']
    assert publish(ctx, review).json()['document_id'] == identifier
    assert ctx['client'].get('/v1/documents/search?q=pumpxlsxneedle').json()['items'][0]['document_id'] == identifier
    doc = ctx['client'].get('/v1/documents/'+identifier).json()
    assert doc['provenance']['original_sha256'] == job['original_sha256']
    auth(ctx, 'approver')
    assert ctx['client'].get('/v1/documents/'+identifier).status_code == 404
    auth(ctx, 'auditor')
    assert ctx['client'].get('/v1/documents/'+identifier).status_code == 200
    assert ctx['client'].get('/v1/ingestion-jobs/'+job['id']).status_code == 404
    auth(ctx, org='other')
    assert ctx['client'].get('/v1/documents/'+identifier).status_code == 404
    with ctx['db']() as db:
        row = db.get(IngestionJob, job['id'])
        assert not row.original_data and not row.extracted_text
        assert db.scalar(select(func.count()).select_from(KnowledgeDocument)) == 1
        assert 'pumpxlsxneedle' not in str([e.detail for e in db.scalars(select(Audit))])


def test_rejected_workbook_has_fixed_failure_no_partial_publication_and_archive_discards_bytes(ctx):
    job = create(ctx, payload(data=workbook(sheet_state='state="hidden"'), filename='private.xlsx'))
    assert run_ingestion_once(ctx['db'], ctx['settings'])
    failed = detail(ctx, job['id'])
    assert failed['status'] == 'failed' and failed['error_code'] == 'XLSX_HIDDEN_CONTENT'
    assert 'pumpxlsxneedle' not in str(failed) and 'extracted_text' not in failed
    assert publish(ctx, failed).status_code == 409
    assert control(ctx, failed, 'archive').status_code == 200
    with ctx['db']() as db:
        assert not db.get(IngestionJob, job['id']).original_data
        assert db.scalar(select(func.count()).select_from(KnowledgeDocument)) == 0


def test_xlsx_capabilities_and_api_format_mode_csrf_role_boundaries(ctx):
    headers, _ = auth(ctx)
    headers['Idempotency-Key'] = 'xlsx-invalid-mode-001'
    caps = ctx['client'].get('/v1/ingestion-capabilities').json()
    assert 'xlsx' in caps['formats'] and caps['xlsx_max_sheets'] == 4 and caps['xlsx_formulas_supported'] is False
    for data, name, mode, code in [(workbook(), 'table.xlsx', 'ocr', 'UNSUPPORTED_EXTRACTION_MODE'), (b'plain', 'table.xlsx', 'auto', 'FILE_SIGNATURE_MISMATCH'), (workbook(), '../table.xlsx', 'auto', 'UNSUPPORTED_INTAKE_FORMAT'), (workbook(), 'table.xlsm', 'auto', 'UNSUPPORTED_INTAKE_FORMAT')]:
        r = ctx['client'].post('/v1/ingestion-jobs', headers=headers, json=payload(data=data, filename=name, extraction_mode=mode))
        assert r.status_code == 422 and r.json()['error']['code'] == code
    assert ctx['client'].post('/v1/ingestion-jobs', json=payload(data=workbook(), filename='table.xlsx')).status_code == 403
    headers, _ = auth(ctx, 'auditor')
    headers['Idempotency-Key'] = 'xlsx-auditor-invalid'
    assert ctx['client'].post('/v1/ingestion-jobs', headers=headers, json=payload(data=workbook(), filename='table.xlsx')).status_code == 403


@pytest.mark.parametrize('patch', [{'xlsx_rows': True}, {'xlsx_rows': 501}, {'xlsx_columns': 33}, {'xlsx_sheets': 0}, {'xlsx_sheets': 5}, {'method': 'pdf-text'}, {'csv_rows': 1}, {'ocr_pages': False}, {'ocr_pages': 1}, {'extraction_mode': 'ocr'}])
def test_xlsx_protocol_rejects_unbounded_or_contradictory_metadata(patch):
    info = {'method': 'xlsx-stored-values', 'pages': None, 'ocr_pages': 0, 'review_required': True, 'extraction_mode': 'auto', 'xlsx_sheets': 1, 'xlsx_rows': 1, 'xlsx_columns': 1, **patch}
    assert normalize_result({'text': 'safe', 'info': info}) == {'error_code': 'EXTRACTOR_RESULT_INVALID'}
