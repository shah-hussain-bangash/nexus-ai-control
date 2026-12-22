"""Normalize the extraction process protocol before persisting its output."""
import unicodedata
ERROR_CODES=frozenset({
    'MALWARE_SCAN_BLOCKED','MALWARE_SCAN_UNAVAILABLE','MALWARE_SCAN_TIMEOUT','MALWARE_DEFINITIONS_STALE',
    'MALWARE_SCAN_RESULT_INVALID','MALWARE_DATABASE_NOT_ACCEPTED','MALWARE_SCAN_CLEANUP_FAILED','MALWARE_SCAN_REQUIRED',
    'FILE_SIZE_LIMIT','PDF_PAGE_LIMIT','EXTRACTED_TEXT_LIMIT','OCR_REQUIRED','OCR_DISABLED',
    'OCR_LANGUAGE_UNAVAILABLE','OCR_ENGINE_UNAVAILABLE','OCR_TIMEOUT','OCR_ENGINE_FAILED','IMAGE_LIMIT',
    'DOCX_CONTAINER_REJECTED','DOCX_CONTAINER_LIMIT','DOCX_XML_REJECTED','UNSUPPORTED_EXTRACTION_MODE',
    'DOCX_UNSUPPORTED_CONTENT','DOCX_UNSUPPORTED_TABLE','DOCX_TABLE_LIMIT','DOCX_ROW_LIMIT','DOCX_COLUMN_LIMIT','DOCX_CELL_LIMIT',
    'CSV_TEXT_ENCODING','CSV_MALFORMED','CSV_ROW_LIMIT','CSV_COLUMN_LIMIT','CSV_COLUMN_MISMATCH','CSV_CELL_LIMIT',
    'TEXT_ENCODING','TEXT_CONTROL_CHARACTERS',
    'XLSX_CONTAINER_REJECTED','XLSX_CONTAINER_LIMIT','XLSX_XML_REJECTED','XLSX_MALFORMED',
    'XLSX_UNSUPPORTED_CONTENT','XLSX_FORMULA_REJECTED','XLSX_HIDDEN_CONTENT',
    'XLSX_SHEET_LIMIT','XLSX_ROW_LIMIT','XLSX_COLUMN_LIMIT','XLSX_CELL_LIMIT',
    'NO_EXTRACTABLE_TEXT','UNSUPPORTED_OR_MALFORMED_FILE','EXTRACTION_TIMEOUT',
    'EXTRACTOR_CONTAINER_UNAVAILABLE','EXTRACTOR_CONTAINER_CLEANUP_FAILED',
    'EXTRACTOR_RESOURCE_OR_PROCESS_FAILURE','EXTRACTOR_RESULT_INVALID','REQUESTER_REVOKED','EXTRACTION_UNAVAILABLE',
})
INFO_FIELDS=frozenset({'method','pages','ocr_pages','review_required','extraction_mode','csv_rows','csv_columns','xlsx_sheets','xlsx_rows','xlsx_columns','text_encoding','text_rendering','docx_tables','docx_rows','docx_columns'})


def normalize_result(value):
    """Return a bounded success or a fixed failure code, without raw error details."""
    invalid={'error_code':'EXTRACTOR_RESULT_INVALID'}
    if type(value) is not dict or not set(value).issubset({'text','info','error_code'}):return invalid
    error=value.get('error_code')
    if error is not None:
        if type(error) is not str or (error and error not in ERROR_CODES):return invalid
        if error:return {'error_code':error}  # Never save text/metadata accompanying failure.
    if 'text' not in value or type(value['text']) is not str:return invalid
    text=value['text'];info=value.get('info',{})
    if type(info) is not dict or not set(info).issubset(INFO_FIELDS):return invalid
    try:
        if '\x00' in text or len(text.encode('utf-8'))>32768:return invalid
        if any(k.startswith('docx_') for k in info):
            if info.get('method')!='docx-text' or any(k.startswith(('csv_','xlsx_')) for k in info):return invalid
            for key,maximum in (('docx_tables',8),('docx_rows',500),('docx_columns',32)):
                if type(info.get(key)) is not int or not 0<=info[key]<=maximum:return invalid
            if info['docx_tables']==0:
                if info['docx_rows'] or info['docx_columns']:return invalid
            elif not info['docx_columns'] or info['docx_rows']<info['docx_tables']:return invalid
            if info.get('pages') is not None or type(info.get('ocr_pages')) is not int or info['ocr_pages']!=0 or info.get('review_required') is not True or info.get('extraction_mode')!='auto':return invalid
        if info.get('method') in ('plain-text','markdown-text') or 'text_encoding' in info or 'text_rendering' in info:
            if info.get('method') not in ('plain-text','markdown-text') or any(k.startswith(('csv_','xlsx_')) for k in info):return invalid
            if info.get('text_encoding')!='UTF-8' or info.get('text_rendering')!='literal':return invalid
            if any(unicodedata.category(char)=='Cc' and char not in '\r\n\t' for char in text):return invalid
            if info.get('pages') is not None or type(info.get('ocr_pages')) is not int or info['ocr_pages']!=0 or info.get('review_required') is not True or info.get('extraction_mode')!='auto':return invalid
        if info.get('method')=='xlsx-stored-values' or any(k.startswith('xlsx_') for k in info):
            if info.get('method')!='xlsx-stored-values' or any(k.startswith('csv_') for k in info):return invalid
            for key,maximum in (('xlsx_sheets',4),('xlsx_rows',500),('xlsx_columns',32)):
                if type(info.get(key)) is not int or not 1<=info[key]<=maximum:return invalid
            if info.get('pages') is not None or type(info.get('ocr_pages')) is not int or info['ocr_pages']!=0 or info.get('review_required') is not True or info.get('extraction_mode')!='auto':return invalid
        if info.get('method')=='csv-text' or 'csv_rows' in info or 'csv_columns' in info:
            if any(k.startswith('xlsx_') for k in info):return invalid
            if info.get('method')!='csv-text' or type(info.get('csv_rows')) is not int or not 1<=info['csv_rows']<=500 or type(info.get('csv_columns')) is not int or not 1<=info['csv_columns']<=32:return invalid
            if info.get('pages') is not None or info.get('ocr_pages')!=0 or info.get('review_required') is not True or info.get('extraction_mode')!='auto':return invalid
        if 'method' in info:
            method=info['method']
            if type(method) is not str or not method.strip() or len(method)>64 or any(ord(char)<32 or ord(char)==127 for char in method):return invalid
            method.encode('utf-8')
        if 'pages' in info and info['pages'] is not None and (type(info['pages']) is not int or not 1<=info['pages']<=12):return invalid
        if 'ocr_pages' in info:
            pages=info['ocr_pages']
            if type(pages) is not int or not 0<=pages<=12:return invalid
            if info.get('pages') is not None and pages>info['pages']:return invalid
        if 'review_required' in info and info['review_required'] is not True:return invalid
        if 'extraction_mode' in info and (type(info['extraction_mode']) is not str or info['extraction_mode'] not in ('auto','ocr')):return invalid
    except (TypeError,ValueError,UnicodeError):return invalid
    return {'text':text,'info':dict(info)}
