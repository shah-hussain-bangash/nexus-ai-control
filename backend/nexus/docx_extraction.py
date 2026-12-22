"""Main-body DOCX text with explicit, bounded rectangular table rows.

This is a logical text view, not a Word layout renderer or a formula engine.
The normal intake worker and separate publication review remain authoritative.
"""
import json
import zipfile
import xml.etree.ElementTree as ET

NS = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
MAX_TABLES = 8
MAX_ROWS = 500
MAX_COLUMNS = 32
MAX_CELL_BYTES = 2048
MAX_TEXT = 32768


class DocxError(Exception):
    pass


def reject(code):
    raise DocxError(code)


def paragraph_text(paragraph):
    pieces = []
    for node in paragraph.iter():
        if node.tag == NS + 'tbl':
            reject('DOCX_UNSUPPORTED_TABLE')
        if node.tag == NS + 't':
            pieces.append(node.text or '')
        elif node.tag == NS + 'tab':
            pieces.append('\t')
        elif node.tag in (NS + 'br', NS + 'cr'):
            pieces.append('\n')
    return ''.join(pieces)


def document_text(document):
    bodies = document.findall(NS + 'body')
    if document.tag != NS + 'document' or len(bodies) != 1:
        reject('UNSUPPORTED_OR_MALFORMED_FILE')
    lines = []
    size = tables = rows = columns = 0
    visible = False

    def append(value):
        nonlocal size
        size += len(value.encode('utf-8')) + bool(lines)
        if size > MAX_TEXT:
            reject('EXTRACTED_TEXT_LIMIT')
        lines.append(value)

    for block in bodies[0]:
        if block.tag == NS + 'sectPr':
            continue
        if block.tag == NS + 'p':
            value = paragraph_text(block)
            visible = visible or bool(value.strip())
            append(value)
            continue
        if block.tag != NS + 'tbl':
            reject('DOCX_UNSUPPORTED_CONTENT')
        tables += 1
        if tables > MAX_TABLES:
            reject('DOCX_TABLE_LIMIT')
        grid = None
        expected = None
        table_rows = 0
        for row in block:
            if row.tag == NS + 'tblPr':
                continue
            if row.tag == NS + 'tblGrid':
                if grid is not None or table_rows or any(c.tag != NS + 'gridCol' for c in row):
                    reject('DOCX_UNSUPPORTED_TABLE')
                grid = len(row)
                if not 1 <= grid <= MAX_COLUMNS:
                    reject('DOCX_COLUMN_LIMIT')
                continue
            if row.tag != NS + 'tr':
                reject('DOCX_UNSUPPORTED_TABLE')
            rows += 1
            table_rows += 1
            if rows > MAX_ROWS:
                reject('DOCX_ROW_LIMIT')
            cells = []
            for cell in row:
                if cell.tag == NS + 'trPr':
                    if any(n.tag in (NS + 'gridBefore', NS + 'gridAfter') for n in cell.iter()):
                        reject('DOCX_UNSUPPORTED_TABLE')
                    continue
                if cell.tag != NS + 'tc':
                    reject('DOCX_UNSUPPORTED_TABLE')
                if len(cells) >= MAX_COLUMNS:
                    reject('DOCX_COLUMN_LIMIT')
                paragraphs = []
                for child in cell:
                    if child.tag == NS + 'tcPr':
                        if any(n.tag in (NS + 'vMerge', NS + 'hMerge') or
                               (n.tag == NS + 'gridSpan' and n.get(NS + 'val') != '1')
                               for n in child.iter()):
                            reject('DOCX_UNSUPPORTED_TABLE')
                    elif child.tag == NS + 'p':
                        paragraphs.append(paragraph_text(child))
                    else:
                        # Nested tables and wrapped cell content need an explicit
                        # representation; do not silently flatten them.
                        reject('DOCX_UNSUPPORTED_TABLE')
                if not paragraphs:
                    reject('DOCX_UNSUPPORTED_TABLE')
                value = '\n'.join(paragraphs)
                if len(value.encode('utf-8')) > MAX_CELL_BYTES:
                    reject('DOCX_CELL_LIMIT')
                cells.append(value)
            if not cells or (expected is not None and len(cells) != expected) or (grid is not None and len(cells) != grid):
                reject('DOCX_UNSUPPORTED_TABLE')
            expected = len(cells)
            columns = max(columns, len(cells))
            visible = visible or any(value.strip() for value in cells)
            append('Table ' + str(tables) + ' Row ' + str(table_rows) + ': ' +
                   json.dumps(cells, ensure_ascii=False, separators=(',', ':')))
        if not table_rows:
            reject('DOCX_UNSUPPORTED_TABLE')
    if not visible:
        reject('NO_EXTRACTABLE_TEXT')
    return '\n'.join(lines).strip(), {
        'method': 'docx-text', 'pages': None, 'ocr_pages': 0,
        'review_required': True, 'extraction_mode': 'auto',
        'docx_tables': tables, 'docx_rows': rows, 'docx_columns': columns,
    }


def docx_file(path, root, config):
    if config['mode'] != 'auto':
        reject('UNSUPPORTED_EXTRACTION_MODE')
    if not 1 <= path.stat().st_size <= 1048576:
        reject('FILE_SIZE_LIMIT')
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        if len(entries) > 200 or any(e.flag_bits & 1 or e.filename.lower().endswith('vbaproject.bin') for e in entries):
            reject('DOCX_CONTAINER_REJECTED')
        item = archive.getinfo('word/document.xml')
        if item.file_size > 1048576 or item.file_size > 100 * max(1, item.compress_size):
            reject('DOCX_CONTAINER_LIMIT')
        raw = archive.read(item)
        xml = raw.decode('utf-8')
        if '<!DOCTYPE' in xml.upper() or '<!ENTITY' in xml.upper():
            reject('DOCX_XML_REJECTED')
        document = ET.fromstring(xml)
        pending = [(document, 0)]
        nodes = 0
        while pending:
            node, depth = pending.pop()
            nodes += 1
            if depth > 64 or nodes > 100000:
                reject('DOCX_CONTAINER_LIMIT')
            pending.extend((child, depth + 1) for child in node)
        return document_text(document)
