"""导入器只处理用户选择的目录，遇到冲突应保留原书。"""

import tempfile
import unittest
from pathlib import Path

from scripts.import_books import prepare


class ImportTests(unittest.TestCase):
    def test_merge(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "中文 样本"
            source.mkdir()
            books = Path(tmp) / "books"
            with self.assertRaises(ValueError):
                prepare(source, books)
            pdf = source / "产品.pdf"
            pdf.write_bytes(b"first")
            prepare(source, books)
            prepare(source, books)
            pdf.write_bytes(b"second")
            with self.assertRaises(ValueError):
                prepare(source, books)
            self.assertEqual((books / pdf.name).read_bytes(), b"first")
