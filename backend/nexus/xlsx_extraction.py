"""Bounded table-only XLSX extraction. Stored values only; no spreadsheet engine."""
import json
import math
import posixpath
import re
import zipfile
import xml.etree.ElementTree as ET

NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
REL = 'http://schemas.openxmlformats.org/package/2006/relationships'
RID = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
CTYPE = 'http://schemas.openxmlformats.org/package/2006/content-types'
OFFICE = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/'
MAX_FILE = 1048576
MAX_TEXT = 32768
MAX_ROWS = 500
MAX_COLUMNS = 32
MAX_CELL_BYTES = 2048
MAX_SHEETS = 4
MAX_PART_BYTES = 1048576
MAX_TOTAL_BYTES = 4194304
ALLOWED_RELS = {OFFICE + name for name in ('officeDocument', 'worksheet', 'styles', 'theme', 'sharedStrings', 'extended-properties')}
ALLOWED_RELS.add('http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties')


class XlsxError(Exception):
    pass


def reject(code='XLSX_UNSUPPORTED_CONTENT'):
    raise XlsxError(code)


def visible_text(value, maximum=MAX_CELL_BYTES):
    if any((ord(c) < 32 and c not in '\r\n\t') or ord(c) == 127 for c in value):
        reject('XLSX_MALFORMED')
    if len(value.encode('utf-8')) > maximum:
        reject('XLSX_CELL_LIMIT')
    return value


def check_dimension(element, name):
    value = element.get(name)
    if value is None:
        return
    try:
        number = float(value)
    except (ValueError, OverflowError):
        reject('XLSX_MALFORMED')
    if not math.isfinite(number):
        reject('XLSX_MALFORMED')
    if number <= 0:
        reject('XLSX_HIDDEN_CONTENT')


def string_value(element):
    # Plain and rich text runs only. Phonetic annotations/extension payloads
    # are rejected instead of silently changing the source representation.
    pieces = []
    for child in element:
        if child.tag == '{' + NS + '}t':
            if list(child):
                reject()
            pieces.append(child.text or '')
        elif child.tag == '{' + NS + '}r':
            for run in child:
                if run.tag == '{' + NS + '}t':
                    if list(run):
                        reject()
                    pieces.append(run.text or '')
                elif run.tag != '{' + NS + '}rPr':
                    reject()
        else:
            reject()
    return visible_text(''.join(pieces))


def resolve_target(source, target):
    if not target or any(c in target for c in ('\\', ':', '%', '?', '#')) or any(ord(c) < 32 for c in target):
        reject('XLSX_CONTAINER_REJECTED')
    result = posixpath.normpath(posixpath.join(posixpath.dirname(source), target)) if not target.startswith('/') else posixpath.normpath(target[1:])
    if result in ('', '.', '..') or result.startswith('../'):
        reject('XLSX_CONTAINER_REJECTED')
    return result


def xlsx_file(path, root, config):
    if config['mode'] != 'auto':
        reject('UNSUPPORTED_EXTRACTION_MODE')
    if not 1 <= path.stat().st_size <= MAX_FILE:
        reject('FILE_SIZE_LIMIT')
    try:
        with zipfile.ZipFile(path) as archive:
            entries = archive.infolist()
            if not 1 <= len(entries) <= 200:
                reject('XLSX_CONTAINER_LIMIT')
            names = {}
            total = 0
            for item in entries:
                name = item.filename
                if name in names or '..' in name.split('/') or name != posixpath.normpath(name) or name.startswith('/') or any(c in name for c in ('\\', ':', '%')) or any(ord(c) < 32 for c in name):
                    reject('XLSX_CONTAINER_REJECTED')
                if item.is_dir() or item.flag_bits & 1 or item.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED) or (item.external_attr >> 16) & 0o170000 == 0o120000:
                    reject('XLSX_CONTAINER_REJECTED')
                if not name.endswith(('.xml', '.rels')) or any(part.lower() in ('embeddings', 'externallinks', 'querytables', 'pivotcache', 'activeX'.lower()) for part in name.split('/')):
                    reject('XLSX_CONTAINER_REJECTED')
                total += item.file_size
                if item.file_size > MAX_PART_BYTES or total > MAX_TOTAL_BYTES or item.file_size > 100 * max(1, item.compress_size):
                    reject('XLSX_CONTAINER_LIMIT')
                names[name] = item
            xmls = {}
            nodes = 0
            for name, item in names.items():
                with archive.open(item) as stream:
                    raw = stream.read(MAX_PART_BYTES + 1)
                if len(raw) != item.file_size:
                    reject('XLSX_CONTAINER_LIMIT')
                try:
                    text = raw.decode('utf-8-sig')
                    if '\x00' in text or '<!DOCTYPE' in text.upper() or '<!ENTITY' in text.upper():
                        reject('XLSX_XML_REJECTED')
                    element = ET.fromstring(text)
                except (UnicodeError, ET.ParseError):
                    reject('XLSX_MALFORMED')
                pending = [(element, 0)]
                while pending:
                    node, depth = pending.pop()
                    nodes += 1
                    if depth > 64 or nodes > 100000:
                        reject('XLSX_CONTAINER_LIMIT')
                    pending.extend((child, depth + 1) for child in node)
                xmls[name] = element
            if not {'[Content_Types].xml', '_rels/.rels', 'xl/workbook.xml', 'xl/_rels/workbook.xml.rels'}.issubset(xmls):
                reject('XLSX_MALFORMED')
            types = xmls['[Content_Types].xml']
            if types.tag != '{' + CTYPE + '}Types':
                reject('XLSX_MALFORMED')
            main_type = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml'
            if not any(e.get('PartName') == '/xl/workbook.xml' and e.get('ContentType') == main_type for e in types):
                reject('XLSX_CONTAINER_REJECTED')
            if any('macro' in e.get('ContentType', '').lower() or 'vba' in e.get('ContentType', '').lower() for e in types):
                reject('XLSX_CONTAINER_REJECTED')
            relationships = {}
            for name, element in xmls.items():
                if not name.endswith('.rels'):
                    continue
                if element.tag != '{' + REL + '}Relationships':
                    reject('XLSX_MALFORMED')
                source = '' if name == '_rels/.rels' else posixpath.join(posixpath.dirname(posixpath.dirname(name)), posixpath.basename(name)[:-5])
                links = {}
                for link in element:
                    key = link.get('Id')
                    if link.tag != '{' + REL + '}Relationship' or not key or key in links or link.get('TargetMode', 'Internal') != 'Internal' or link.get('Type') not in ALLOWED_RELS:
                        reject('XLSX_CONTAINER_REJECTED')
                    target = resolve_target(source, link.get('Target', ''))
                    if target not in xmls:
                        reject('XLSX_MALFORMED')
                    links[key] = (link.get('Type'), target)
                relationships[name] = links
            if [v for v in relationships['_rels/.rels'].values() if v[0] == OFFICE + 'officeDocument'] != [(OFFICE + 'officeDocument', 'xl/workbook.xml')]:
                reject('XLSX_MALFORMED')
            workbook = xmls['xl/workbook.xml']
            if workbook.tag != '{' + NS + '}workbook':
                reject('XLSX_MALFORMED')
            if workbook.find('{' + NS + '}externalReferences') is not None:
                reject()
            sheets_parent = workbook.find('{' + NS + '}sheets')
            sheets = list(sheets_parent) if sheets_parent is not None else []
            if not 1 <= len(sheets) <= MAX_SHEETS:
                reject('XLSX_SHEET_LIMIT')
            links = relationships['xl/_rels/workbook.xml.rels']
            shared_links = [v[1] for v in links.values() if v[0] == OFFICE + 'sharedStrings']
            if len(shared_links) > 1:
                reject('XLSX_MALFORMED')
            shared = []
            if shared_links:
                sst = xmls[shared_links[0]]
                if sst.tag != '{' + NS + '}sst' or len(sst) > 16000:
                    reject('XLSX_CONTAINER_LIMIT')
                for si in sst:
                    if si.tag != '{' + NS + '}si':
                        reject()
                    shared.append(string_value(si))
            lines = []
            size = 0
            count = 0
            max_column = 0
            used_targets = set()
            used_names = set()
            visible = False

            def append(value):
                nonlocal size
                size += len(value.encode('utf-8')) + (1 if lines else 0)
                if size > MAX_TEXT:
                    reject('EXTRACTED_TEXT_LIMIT')
                lines.append(value)

            for sheet in sheets:
                label = sheet.get('name', '')
                if sheet.tag != '{' + NS + '}sheet' or not label.strip() or len(label) > 80 or label.casefold() in used_names:
                    reject('XLSX_MALFORMED')
                visible_text(label)
                if sheet.get('state', 'visible') != 'visible':
                    reject('XLSX_HIDDEN_CONTENT')
                used_names.add(label.casefold())
                link = links.get(sheet.get(RID))
                if not link or link[0] != OFFICE + 'worksheet' or link[1] in used_targets:
                    reject('XLSX_MALFORMED')
                used_targets.add(link[1])
                worksheet = xmls[link[1]]
                if worksheet.tag != '{' + NS + '}worksheet':
                    reject('XLSX_MALFORMED')
                if any(e.tag == '{' + NS + '}f' for e in worksheet.iter()):
                    reject('XLSX_FORMULA_REJECTED')
                if any(e.tag == '{' + NS + '}' + tag for e in worksheet.iter() for tag in ('mergeCells', 'autoFilter', 'drawing', 'legacyDrawing', 'oleObjects', 'extLst')):
                    reject()
                for column in worksheet.findall('./{' + NS + '}cols/{' + NS + '}col'):
                    check_dimension(column, 'width')
                    if column.get('hidden', '0') not in ('0', 'false'):
                        reject('XLSX_HIDDEN_CONTENT')
                defaults = worksheet.find('{' + NS + '}sheetFormatPr')
                if defaults is not None:
                    check_dimension(defaults, 'defaultRowHeight')
                    if defaults.get('zeroHeight', '0') not in ('0', 'false'):
                        reject('XLSX_HIDDEN_CONTENT')
                data = worksheet.findall('{' + NS + '}sheetData')
                if len(data) != 1:
                    reject('XLSX_MALFORMED')
                append('Sheet: ' + json.dumps(label, ensure_ascii=False))
                prior_row = 0
                for row in data[0]:
                    if row.tag != '{' + NS + '}row' or not re.fullmatch(r'[1-9][0-9]{0,2}', row.get('r', '')):
                        reject('XLSX_MALFORMED')
                    number = int(row.get('r'))
                    if number > MAX_ROWS:
                        reject('XLSX_ROW_LIMIT')
                    if number <= prior_row:
                        reject('XLSX_MALFORMED')
                    prior_row = number
                    check_dimension(row, 'ht')
                    if row.get('hidden', '0') not in ('0', 'false'):
                        reject('XLSX_HIDDEN_CONTENT')
                    cells = []
                    prior_column = 0
                    for cell in row:
                        match = re.fullmatch(r'([A-Z]{1,3})([1-9][0-9]{0,2})', cell.get('r', ''))
                        if cell.tag != '{' + NS + '}c' or not match or int(match[2]) != number:
                            reject('XLSX_MALFORMED')
                        column = 0
                        for letter in match[1]:
                            column = column * 26 + ord(letter) - 64
                        if column > MAX_COLUMNS:
                            reject('XLSX_COLUMN_LIMIT')
                        if column <= prior_column:
                            reject('XLSX_MALFORMED')
                        prior_column = column
                        kind = cell.get('t', 'n')
                        values = cell.findall('{' + NS + '}v')
                        inline = cell.findall('{' + NS + '}is')
                        if kind == 'inlineStr':
                            if values or len(inline) != 1 or len(cell) != 1:
                                reject('XLSX_MALFORMED')
                            value = string_value(inline[0])
                        else:
                            if inline or len(values) > 1 or any(child.tag != '{' + NS + '}v' for child in cell):
                                reject('XLSX_MALFORMED')
                            if values and list(values[0]):
                                reject('XLSX_MALFORMED')
                            value = (values[0].text or '') if values else ''
                            if kind == 's':
                                if not re.fullmatch(r'[0-9]{1,5}', value) or int(value) >= len(shared):
                                    reject('XLSX_MALFORMED')
                                value = shared[int(value)]
                            elif kind == 'b':
                                if value not in ('0', '1'):
                                    reject('XLSX_MALFORMED')
                                value = 'TRUE' if value == '1' else 'FALSE'
                            elif kind not in ('n', 'str', 'd'):
                                reject()
                        visible_text(value)
                        cells.extend([''] * (column - len(cells) - 1))
                        cells.append(value)
                    if not cells:
                        continue
                    count += 1
                    if count > MAX_ROWS:
                        reject('XLSX_ROW_LIMIT')
                    max_column = max(max_column, len(cells))
                    visible = visible or any(cell.strip() for cell in cells)
                    append('Row ' + str(number) + ': ' + json.dumps(cells, ensure_ascii=False, separators=(',', ':')))
            if not visible:
                reject('NO_EXTRACTABLE_TEXT')
            return '\n'.join(lines), {'method': 'xlsx-stored-values', 'pages': None, 'ocr_pages': 0, 'review_required': True, 'extraction_mode': 'auto', 'xlsx_sheets': len(sheets), 'xlsx_rows': count, 'xlsx_columns': max_column}
    except (zipfile.BadZipFile, KeyError, RuntimeError, NotImplementedError):
        reject('XLSX_MALFORMED')
