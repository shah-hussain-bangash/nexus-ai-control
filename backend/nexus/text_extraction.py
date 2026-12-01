"""Literal UTF-8 text intake; Markdown is never rendered or followed."""
import unicodedata

MAX_FILE = 1048576
MAX_TEXT = 32768


class TextError(Exception):
    pass


def text_file(path, root, config):
    if config['mode'] != 'auto':
        raise TextError('UNSUPPORTED_EXTRACTION_MODE')
    if config['format'] not in ('txt', 'md'):
        raise TextError('UNSUPPORTED_OR_MALFORMED_FILE')
    with path.open('rb') as stream:
        raw = stream.read(MAX_FILE + 1)
    if not 1 <= len(raw) <= MAX_FILE:
        raise TextError('FILE_SIZE_LIMIT')
    try:
        text = raw.decode('utf-8-sig')
    except UnicodeError:
        raise TextError('TEXT_ENCODING') from None
    if any(unicodedata.category(char) == 'Cc' and char not in '\r\n\t' for char in text):
        raise TextError('TEXT_CONTROL_CHARACTERS')
    text = text.replace('\r\n', '\n').replace('\r', '\n').strip()
    if not text:
        raise TextError('NO_EXTRACTABLE_TEXT')
    if len(text.encode('utf-8')) > MAX_TEXT:
        raise TextError('EXTRACTED_TEXT_LIMIT')
    return text, {'method': 'markdown-text' if config['format'] == 'md' else 'plain-text',
        'pages': None, 'ocr_pages': 0, 'review_required': True, 'extraction_mode': 'auto',
        'text_encoding': 'UTF-8', 'text_rendering': 'literal'}
