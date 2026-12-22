"""Synthetic DOCX quotations: logical row text, intake review and limits."""
import io
import json
import zipfile
from xml.sax.saxutils import escape
import pytest
from sqlalchemy import select, func
from conftest import auth
from test_ingestion import create, payload, detail, publish, control
from nexus.db import IngestionJob, KnowledgeDocument, Audit
from nexus.ingestion import run_ingestion_once, extract_file
from nexus.docx_extraction import docx_file, DocxError, NS
from nexus.extraction_result import normalize_result


def paragraph(value):
    return '<w:p><w:r><w:t>' + escape(value) + '</w:t></w:r></w:p>'


def table(rows, grid=None):
    columns = grid if grid is not None else len(rows[0])
    return ('<w:tbl><w:tblGrid>' + '<w:gridCol w:w="1000"/>' * columns +
            '</w:tblGrid>' + ''.join('<w:tr>' + ''.join(
                '<w:tc>' + paragraph(value) + '</w:tc>' for value in row
            ) + '</w:tr>' for row in rows) + '</w:tbl>')


def document(body):
    output = io.BytesIO()
    entry = zipfile.ZipInfo('word/document.xml', date_time=(2026, 1, 1, 0, 0, 0))
    xml = '<w:document xmlns:w="' + NS[1:-1] + '"><w:body>' + body + '</w:body></w:document>'
    with zipfile.ZipFile(output, 'w') as archive:
        archive.writestr(entry, xml)
    return output.getvalue()


def parse(tmp_path, body, mode='auto'):
    path = tmp_path / 'quote.docx'
    path.write_bytes(document(body))
    return docx_file(path, tmp_path, {'mode': mode})


def quote():
    return (paragraph('Synthetic quotation') +
            table([['Item', 'Quantity', 'Unit price'],
                   ['مضخة docxquoteneedle', '001', '125.00'],
                   ['Sensor', '', '=literal']]) +
            paragraph('VAT and totals require independent review.'))


def test_main_body_order_rectangular_cells_bilingual_values_and_empty_positions(tmp_path):
    text, info = parse(tmp_path, quote())
    lines = text.splitlines()
    assert lines[0] == 'Synthetic quotation'
    assert lines[-1] == 'VAT and totals require independent review.'
    assert json.loads(lines[1].split(': ', 1)[1]) == ['Item', 'Quantity', 'Unit price']
    assert json.loads(lines[2].split(': ', 1)[1]) == ['مضخة docxquoteneedle', '001', '125.00']
    assert json.loads(lines[3].split(': ', 1)[1]) == ['Sensor', '', '=literal']
    assert lines[1].startswith('Table 1 Row 1: ')
    assert info == {'method': 'docx-text', 'pages': None, 'ocr_pages': 0,
                    'review_required': True, 'extraction_mode': 'auto',
                    'docx_tables': 1, 'docx_rows': 3, 'docx_columns': 3}
    assert normalize_result({'text': text, 'info': info}) == {'text': text, 'info': info}


def test_multiple_tables_plain_paragraphs_tabs_breaks_and_multiline_cells(tmp_path):
    body = (paragraph('before') + table([['A', 'B']]) + paragraph('between') +
            table([['C']]).replace(paragraph('C'),
                '<w:p><w:r><w:t>C</w:t><w:tab/><w:t>D</w:t><w:br/><w:t>E</w:t></w:r></w:p>' +
                paragraph('F')) + paragraph('after'))
    text, info = parse(tmp_path, body)
    assert text.splitlines() == ['before', 'Table 1 Row 1: ["A","B"]', 'between',
                                'Table 2 Row 1: ["C\\tD\\nE\\nF"]', 'after']
    assert (info['docx_tables'], info['docx_rows'], info['docx_columns']) == (2, 2, 2)
    plain, info = parse(tmp_path, paragraph('Plain Arabic نص'))
    assert plain == 'Plain Arabic نص'
    assert (info['docx_tables'], info['docx_rows'], info['docx_columns']) == (0, 0, 0)


@pytest.mark.parametrize('body,code', [
    (table([['a', 'b']]).replace('<w:tc>', '<w:tc><w:tcPr><w:gridSpan w:val="2"/></w:tcPr>', 1), 'DOCX_UNSUPPORTED_TABLE'),
    (table([['a']]).replace('<w:tc>', '<w:tc><w:tcPr><w:vMerge w:val="restart"/></w:tcPr>', 1), 'DOCX_UNSUPPORTED_TABLE'),
    (table([['a']]).replace('<w:tc>', '<w:tc><w:tcPr><w:hMerge/></w:tcPr>', 1), 'DOCX_UNSUPPORTED_TABLE'),
    (table([['a']]).replace(paragraph('a'), table([['nested']])+paragraph('a')), 'DOCX_UNSUPPORTED_TABLE'),
    (table([['a', 'b'], ['c']]), 'DOCX_UNSUPPORTED_TABLE'),
    (table([['a']], grid=2), 'DOCX_UNSUPPORTED_TABLE'),
    (table([['a']]).replace('<w:tr>', '<w:tr><w:trPr><w:gridBefore w:val="1"/></w:trPr>', 1), 'DOCX_UNSUPPORTED_TABLE'),
    ('<w:tbl/>', 'DOCX_UNSUPPORTED_TABLE'),
    ('<w:sdt>' + paragraph('wrapped') + '</w:sdt>', 'DOCX_UNSUPPORTED_CONTENT'),
    (table([['ع'*1025]]), 'DOCX_CELL_LIMIT'),
    (table([['x']*33]), 'DOCX_COLUMN_LIMIT'),
    (table([['x']])*9, 'DOCX_TABLE_LIMIT'),
    (table([['x']]*501), 'DOCX_ROW_LIMIT'),
    (table([['x']]*300) + table([['y']]*201), 'DOCX_ROW_LIMIT'),
    (table([['x'*500]]*80), 'EXTRACTED_TEXT_LIMIT'),
])
def test_unsupported_tables_and_declared_bounds_fail_without_partial_text(tmp_path, body, code):
    with pytest.raises(DocxError, match='^'+code+'$'):
        parse(tmp_path, paragraph('prefix must not be returned')+body)


def test_blank_tables_do_not_create_text_but_keep_positions_alongside_real_text(tmp_path):
    with pytest.raises(DocxError, match='NO_EXTRACTABLE_TEXT'):
        parse(tmp_path, table([[' ']]))
    text, info = parse(tmp_path, paragraph('Visible source') + table([['', ' ']]))
    assert text == 'Visible source\nTable 1 Row 1: [""," "]'
    assert info['docx_tables'] == 1 and info['docx_columns'] == 2


def test_exact_table_row_column_and_utf8_cell_limits(tmp_path):
    assert parse(tmp_path, table([['x']])*8)[1]['docx_tables'] == 8
    assert parse(tmp_path, table([['x']]*500))[1]['docx_rows'] == 500
    assert parse(tmp_path, table([['x']*32]))[1]['docx_columns'] == 32
    assert parse(tmp_path, table([['ع'*1024]]))[1]['docx_rows'] == 1
    with pytest.raises(DocxError, match='UNSUPPORTED_EXTRACTION_MODE'):
        parse(tmp_path, quote(), mode='ocr')


def test_real_child_review_search_acl_provenance_and_original_replay(ctx):
    body = payload(data=document(quote()), filename='quote.docx', language='Bilingual')
    job = create(ctx, body)
    assert create(ctx, body)['id'] == job['id']
    assert run_ingestion_once(ctx['db'], ctx['settings'])
    review = detail(ctx, job['id'])
    assert review['status'] == 'awaiting_review', review
    assert review['extraction']['docx_rows'] == 3
    assert 'Table 1 Row 2: ["مضخة docxquoteneedle","001","125.00"]' in review['extracted_text']
    assert ctx['client'].get('/v1/documents/search?q=docxquoteneedle').json()['items'] == []
    result = publish(ctx, review)
    assert result.status_code == 200, result.text
    identifier = result.json()['document_id']
    assert publish(ctx, review).json()['document_id'] == identifier
    source = ctx['client'].get('/v1/documents/'+identifier).json()
    assert source['provenance']['original_sha256'] == job['original_sha256']
    assert ctx['client'].get('/v1/documents/search?q=docxquoteneedle').json()['items'][0]['document_id'] == identifier
    auth(ctx, 'approver')
    assert ctx['client'].get('/v1/documents/'+identifier).status_code == 404
    auth(ctx, 'auditor')
    assert ctx['client'].get('/v1/documents/'+identifier).status_code == 200
    auth(ctx, org='other')
    assert ctx['client'].get('/v1/documents/'+identifier).status_code == 404
    with ctx['db']() as db:
        row = db.get(IngestionJob, job['id'])
        assert not row.original_data and not row.extracted_text
        assert db.scalar(select(func.count()).select_from(KnowledgeDocument)) == 1
        assert 'docxquoteneedle' not in str([e.detail for e in db.scalars(select(Audit))])


def test_failed_table_intake_has_fixed_code_no_publication_and_explicit_archive(ctx):
    body = table([['a', 'b'], ['c']])
    job = create(ctx, payload(data=document(body)))
    assert run_ingestion_once(ctx['db'], ctx['settings'])
    failed = detail(ctx, job['id'])
    assert failed['status'] == 'failed' and failed['error_code'] == 'DOCX_UNSUPPORTED_TABLE'
    assert 'extracted_text' not in failed
    assert publish(ctx, failed).status_code == 409
    assert control(ctx, failed, 'archive').status_code == 200
    with ctx['db']() as db:
        assert not db.get(IngestionJob, job['id']).original_data
        assert db.scalar(select(func.count()).select_from(KnowledgeDocument)) == 0


def test_cancellation_fences_a_completed_real_table_parser_result(ctx):
    job = create(ctx, payload(data=document(quote())))
    def cancel_after_extract(data, record, settings):
        result = extract_file(data, record, settings)
        assert result['info']['docx_tables'] == 1
        assert control(ctx, detail(ctx, job['id']), 'cancel').status_code == 200
        return result
    assert run_ingestion_once(ctx['db'], ctx['settings'], cancel_after_extract)
    assert detail(ctx, job['id'])['status'] == 'cancelled'
    with ctx['db']() as db:
        assert db.scalar(select(func.count()).select_from(KnowledgeDocument)) == 0


def test_capabilities_describe_review_table_limits_and_ocr_boundary(ctx):
    auth(ctx)
    caps = ctx['client'].get('/v1/ingestion-capabilities').json()
    assert caps['docx_max_tables'] == 8 and caps['docx_max_rows'] == 500
    assert caps['docx_max_columns'] == 32 and caps['docx_max_cell_bytes'] == 2048
    assert caps['review_before_publication'] is True
    assert 'merged/nested' in caps['docx_table_rendering']


@pytest.mark.parametrize('patch', [
    {'docx_tables': True}, {'docx_tables': 9}, {'docx_tables': -1},
    {'docx_rows': 501}, {'docx_rows': 0}, {'docx_columns': 33},
    {'docx_columns': 0}, {'docx_tables': 0}, {'method': 'pdf-text'},
    {'csv_rows': 1}, {'xlsx_rows': 1}, {'ocr_pages': 1},
    {'review_required': False}, {'extraction_mode': 'ocr'},
])
def test_table_metadata_is_bounded_and_cannot_claim_another_protocol(patch):
    info = {'method': 'docx-text', 'pages': None, 'ocr_pages': 0,
            'review_required': True, 'extraction_mode': 'auto',
            'docx_tables': 1, 'docx_rows': 1, 'docx_columns': 1, **patch}
    assert normalize_result({'text': 'safe', 'info': info}) == {'error_code': 'EXTRACTOR_RESULT_INVALID'}
