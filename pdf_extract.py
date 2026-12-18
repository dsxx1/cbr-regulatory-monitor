"""Page-aware PDF extraction. Unread pages fail closed, not as complete sources."""
import io
import os
import shutil
import subprocess
import tempfile
import sys
import re
import hashlib
from pathlib import Path


def quality_issue(text):
    """Conservative corruption gate, not a claim of OCR/legal correctness."""
    for block in re.split(r'## Страница \d+[^\n]*\n', text):
        words = re.findall(r'[A-Za-zА-Яа-яЁё]{3,}', block)
        mixed = sum(bool(re.search('[A-Za-z]', w) and re.search('[А-Яа-яЁё]', w)) for w in words)
        broken_case = sum(bool(re.search(r'[а-яё][А-ЯЁ][а-яё]', w)) for w in words)
        if mixed >= 3 and mixed / max(1, len(words)) > .025:
            return 'Повреждённый текст: смешаны кириллица и латиница внутри слов.'
        if broken_case >= 5 and broken_case / max(1, len(words)) > .05:
            return 'Повреждённый текст: массовые ошибки регистра внутри слов.'
        if block.count('\ufffd') > max(2, len(block) // 100):
            return 'Не удалось определить кодировку текста.'
    return ''


def readable(text):
    letters = sum(c.isalpha() for c in text)
    return letters >= 35 and not quality_issue(text)


def ocr_page(raw, number):
    if not shutil.which('pdftoppm') or not shutil.which('tesseract'):
        raise ValueError('Scanned PDF requires OCR tools')
    with tempfile.TemporaryDirectory(prefix='regulator-page-') as folder:
        root = Path(folder)
        source = root / 'source.pdf'
        source.write_bytes(raw)
        subprocess.run(['pdftoppm', '-f', str(number), '-l', str(number),
                        '-singlefile', '-r', '180', '-png', str(source), str(root / 'page')],
                       check=True, capture_output=True, timeout=90)
        result = subprocess.run(['tesseract', str(root / 'page.png'), 'stdout', '-l', 'rus+eng'],
                                check=True, capture_output=True, timeout=60)
        return result.stdout.decode('utf-8', errors='replace')


def extract_pages(raw, pages, ocr_enabled=False):
    missing = [i for i, text in enumerate(pages) if not readable(text)]
    if len(pages) > 200:
        raise ValueError('Scanned PDF exceeds automatic OCR page limit (200); document not truncated')
    cache = Path(os.environ.get('MONITOR_DATA', '.')) / 'document-cache' / hashlib.sha256(raw).hexdigest()
    results = []
    for number, text in enumerate(pages, 1):
        method = 'текстовый слой PDF'
        if not readable(text):
            if not ocr_enabled:
                raise ValueError(f'Scanned PDF requires OCR: page {number}')
            page_cache = cache / f'ocr-v2-{number}.txt'
            text = page_cache.read_text(encoding='utf-8') if raw.startswith(b'%PDF') and page_cache.exists() else ''
            if not readable(text):
                text = ocr_page(raw, number)
            method = 'OCR; реквизиты требуют сверки с оригиналом'
            if not readable(text):
                raise ValueError(f'OCR did not extract sufficient text: page {number}; review original')
            if raw.startswith(b'%PDF'):
                cache.mkdir(parents=True, exist_ok=True)
                temp = page_cache.with_suffix('.tmp')
                temp.write_text(text, encoding='utf-8'); temp.replace(page_cache)
        results.append(f'## Страница {number} ({method})\n\n{text.strip()}')
    return '\n\n'.join(results)


def extract_pdf(raw):
    from pypdf import PdfReader
    pdf = PdfReader(io.BytesIO(raw))
    if len(pdf.pages) > 200:
        raise ValueError('PDF exceeds 200 pages; requires split')
    pages = []
    for page in pdf.pages:
        try:
            pages.append(page.extract_text() or '')
        except Exception:
            pages.append('')
    if os.environ.get('DOCLING_ENABLED') == 'yes':
        with tempfile.TemporaryDirectory(prefix='regulator-docling-') as folder:
            source, output = Path(folder) / 'source.pdf', Path(folder) / 'source.md'
            source.write_bytes(raw)
            subprocess.run([sys.executable, str(Path(__file__).with_name('docling_convert.py')),
                            str(source), str(output)], check=True, capture_output=True, timeout=360)
            markdown = output.read_text(encoding='utf-8')
            # Fail explicitly if the converter silently lost any page.
            sections = markdown.split('## Страница ')[1:]
            if len(sections) != len(pages) or any(not readable(s.partition('\n')[2]) for s in sections):
                raise ValueError('Docling page coverage incomplete; review original')
            return markdown
    return extract_pages(raw, pages, os.environ.get('OCR_ENABLED') == 'yes')
