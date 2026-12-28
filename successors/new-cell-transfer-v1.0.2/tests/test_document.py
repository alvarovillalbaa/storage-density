"""Source-name controls on inert bytes before new numeric decoding."""
import io
from pathlib import Path
import sys
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1])); import run


class Document(unittest.TestCase):
    def archive(self, document='README_45_46_47_48.txt', extra=None):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, 'w') as z:
            z.writestr(document, b'invented source text\r\n')
            for cell in ('B0045', 'B0046', 'B0047', 'B0048'): z.writestr(cell+'.mat', b'inert')
            if extra: z.writestr(extra, b'inert')
        return stream.getvalue()

    def test_exact_document_name(self):
        members, raw = run.inspect_package(self.archive(), ['B0045', 'B0046', 'B0047', 'B0048'], 1024)
        self.assertEqual(len(members), 4); self.assertEqual(raw, b'invented source text\r\n')

    def test_original_gate_refuses_document_name(self):
        with self.assertRaises(ValueError): run.science.acquire.inspect_package(self.archive(), ['B0045', 'B0046', 'B0047', 'B0048'], 1024)

    def test_wrong_document_name(self):
        with self.assertRaises(ValueError): run.inspect_package(self.archive('README.txt'), ['B0045', 'B0046', 'B0047', 'B0048'], 1024)

    def test_extra_member_refused(self):
        with self.assertRaises(ValueError): run.inspect_package(self.archive(extra='extra.txt'), ['B0045', 'B0046', 'B0047', 'B0048'], 1024)

    def test_wrong_cell_refused(self):
        with self.assertRaises(ValueError): run.inspect_package(self.archive(), ['B0045', 'B0046', 'B0047', 'B0049'], 1024)

    def test_traversal_refused(self):
        with self.assertRaises(ValueError): run.inspect_package(self.archive('../README_45_46_47_48.txt'), ['B0045', 'B0046', 'B0047', 'B0048'], 1024)

    def test_unchanged_member_budget(self):
        with self.assertRaises(ValueError): run.inspect_package(self.archive(), ['B0045', 'B0046', 'B0047', 'B0048'], 4)


if __name__ == '__main__': unittest.main()
