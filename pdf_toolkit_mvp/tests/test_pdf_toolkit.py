import tempfile
import unittest
from pathlib import Path
from PIL import Image
from pypdf import PdfReader, PdfWriter
from app import merge_pdfs, split_pdf, parse_pages, compress_pdf, images_to_pdf

class PDFToolkitTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.pdf1 = self.root / "one.pdf"
        self.pdf2 = self.root / "two.pdf"
        for path, count in [(self.pdf1, 2), (self.pdf2, 1)]:
            writer = PdfWriter()
            for _ in range(count):
                writer.add_blank_page(width=300, height=400)
            with path.open("wb") as f:
                writer.write(f)

    def tearDown(self):
        self.tmp.cleanup()

    def test_merge(self):
        out = self.root / "merged.pdf"
        merge_pdfs([str(self.pdf1), str(self.pdf2)], str(out))
        self.assertEqual(len(PdfReader(str(out)).pages), 3)

    def test_split_selected_pages(self):
        out = self.root / "split.pdf"
        split_pdf(str(self.pdf1), str(out), "2")
        self.assertEqual(len(PdfReader(str(out)).pages), 1)

    def test_page_parser(self):
        self.assertEqual(parse_pages("1,3-4", 4), [0, 2, 3])
        with self.assertRaises(ValueError):
            parse_pages("0,5", 4)

    def test_compress_creates_valid_pdf(self):
        out = self.root / "compressed.pdf"
        compress_pdf(str(self.pdf1), str(out))
        self.assertEqual(len(PdfReader(str(out)).pages), 2)

    def test_images_to_pdf(self):
        image_path = self.root / "sample.png"
        Image.new("RGB", (80, 60), "white").save(image_path)
        out = self.root / "image.pdf"
        images_to_pdf([str(image_path)], str(out))
        self.assertEqual(len(PdfReader(str(out)).pages), 1)

if __name__ == "__main__":
    unittest.main()
