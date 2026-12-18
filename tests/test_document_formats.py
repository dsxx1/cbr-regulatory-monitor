import io
import unittest
import zipfile
from document_formats import docx_text


class DocumentFormatTests(unittest.TestCase):
    def test_docx_text_and_table_cells_are_preserved(self):
        stream=io.BytesIO()
        with zipfile.ZipFile(stream,'w') as z:
            z.writestr('word/document.xml','<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>Текст</w:t></w:r></w:p><w:tbl><w:tr><w:tc><w:p><w:r><w:t>Ячейка</w:t></w:r></w:p></w:tc></w:tr></w:tbl></w:body></w:document>')
        self.assertEqual(docx_text(stream.getvalue()),'Текст\nЯчейка')
