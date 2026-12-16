import base64
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "SourceCode"))
from BookCover import generate_covers
from catalog import CATALOG, read_books, write_books
from genMainHtml import build_site, ranking
from genPageHtml import recommendations
from recommend import Recommender
from renameImage import convert
from similarity_io import load_similarity, save_similarity


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = []

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ("href", "src"):
                self.paths.append(value.split("#")[0])


class BookTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_catalog(self):
        books = read_books(CATALOG)
        self.assertEqual(len(books), 500)
        model = Recommender(books)
        index = model.lookup("1100060")
        self.assertEqual(index, model.lookup(books[index]["Name"].upper()))
        first = model.similar(index, 1)[0][0]
        self.assertEqual(books[first]["Id"], "1100064")
        self.assertEqual(CATALOG.with_name("index.html").read_text(encoding="utf-8"),
                         ranking(books, links=False))

    def test_duplicate_names_and_zero_scores(self):
        books = [{"Id": str(i), "Name": name}
                 for i, name in enumerate(("Space", "Space", "History"))]
        model = Recommender(books)
        with self.assertRaisesRegex(ValueError, "Multiple editions"):
            model.lookup("Space")
        self.assertEqual(model.similar(1), [(0, 1.0)])
        self.assertEqual(model.similar(2), [])

    def test_ids_are_data(self):
        with self.assertRaises(ValueError):
            recommendations({"Id": "1", "recommended_ids": "call()"})
        path = self.root / "bad.csv"
        path.write_text("Id,Name\n../outside,Title\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Invalid"):
            read_books(path)

    def test_export_and_local_navigation(self):
        source = self.root / "books.csv"
        site = self.root / "site"
        model = Recommender(read_books(CATALOG))
        model.export(source, 3)
        books = read_books(source)
        for book in books:
            self.assertNotIn(book["Id"], recommendations(book))
        books[0]["Name"] = "A <test> & a title"
        build_site(books, source, site)
        self.assertIn("A &lt;test&gt; &amp; a title", (site / "index.html").read_text(encoding="utf-8"))
        pages = list(site.rglob("*.html"))
        self.assertEqual(len(pages), 501)
        for page in pages:
            links = Links()
            links.feed(page.read_text(encoding="utf-8"))
            for path in links.paths:
                self.assertTrue((page.parent / path).is_file(), path)

    def test_similarity_matrix_must_match_the_catalog(self):
        path = self.root / "scores.npy"
        expected = np.eye(2)
        save_similarity(path, expected, "original")
        np.testing.assert_array_equal(load_similarity(path, "original", 2), expected)
        with self.assertRaisesRegex(ValueError, "Rebuild scores.npy"):
            load_similarity(path, "different-order", 2)
        with self.assertRaisesRegex(ValueError, "Unexpected dimensions"):
            load_similarity(path, "original", 3)
        path.with_suffix(".sha256").unlink()
        with self.assertRaisesRegex(ValueError, "Rebuild scores.npy"):
            load_similarity(path, "original", 2)

    @patch("BookCover.requests.post")
    def test_optional_covers(self, post):
        buffer = BytesIO()
        Image.new("RGBA", (4, 6), (120, 180, 220, 255)).save(buffer, format="PNG")
        post.return_value.json.return_value = {"images": [base64.b64encode(buffer.getvalue()).decode()]}
        source = self.root / "catalog.csv"
        result = self.root / "images.csv"
        jpeg = self.root / "jpeg.csv"
        write_books([{"Id": "15", "Name": "A / B"}], source)
        generate_covers(source, result, 1)
        post.assert_called_once()
        convert(result, jpeg)
        self.assertTrue((self.root / "generated_covers" / "15.png").exists())
        with Image.open(self.root / "cover" / "15.jpg") as image:
            self.assertEqual(image.format, "JPEG")
        build_site(read_books(jpeg), jpeg, self.root / "site")
        self.assertTrue((self.root / "site" / "cover" / "15.jpg").exists())
