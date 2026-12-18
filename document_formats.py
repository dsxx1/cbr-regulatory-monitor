"""Small local converters. Never execute macros or retrieve external references."""
import io
import zipfile
from xml.etree import ElementTree

DOCX_MIME = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'


def docx_text(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        if sum(entry.file_size for entry in archive.infolist()) > 20_000_000:
            raise ValueError('DOCX exceeds uncompressed size limit')
        if 'word/document.xml' not in archive.namelist():
            raise ValueError('Invalid DOCX')
        xml = archive.read('word/document.xml')
    if b'<!DOCTYPE' in xml.upper() or b'<!ENTITY' in xml.upper():
        raise ValueError('DOCX contains unsupported XML entities')
    root = ElementTree.fromstring(xml)
    ns = {'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    return '\n'.join(''.join(p.itertext()) for p in root.findall('.//w:p', ns))
