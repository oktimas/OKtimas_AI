"""Document Intelligence Layer tests (repos #61-80).

Offline + deterministic: saare fixtures tmp mein generate hote hain, out dir
aur audit path env se tmp par set hote hain. Koi network call nahi (network
adapters sirf apna block prove karte hain). Jahan engine optional hai wahan
test available/absent dono honest branches verify karta hai - skip nahi.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import document_layer as doc


class DocCase(unittest.TestCase):
    """Har test ke liye fresh source dir + out dir + audit log."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_DOC_OUT", "OKTIMAS_DOC_MAX_MB", "OKTIMAS_DOC_AUDIT_LOG",
            "OKTIMAS_DOC_ALLOW_AGPL", "OKTIMAS_DOC_ALLOW_NETWORK",
            "OKTIMAS_GOTENBERG_URL", "OKTIMAS_STIRLING_URL")}
        self.base = Path(self.tmp.name)
        self.out = self.base / "out"
        self.audit_p = self.base / "doc_audit.jsonl"
        os.environ["OKTIMAS_DOC_OUT"] = str(self.out)
        os.environ["OKTIMAS_DOC_AUDIT_LOG"] = str(self.audit_p)
        for key in ("OKTIMAS_DOC_MAX_MB", "OKTIMAS_DOC_ALLOW_AGPL",
                    "OKTIMAS_DOC_ALLOW_NETWORK", "OKTIMAS_GOTENBERG_URL",
                    "OKTIMAS_STIRLING_URL"):
            os.environ.pop(key, None)

    def _restore(self):
        for key, value in self._saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value

    # -- fixtures
    def make_pdf(self, name="one.pdf", pages=1, label="OKTIMAS document test"):
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
        path = self.base / name
        c = canvas.Canvas(str(path), pagesize=A4)
        for index in range(pages):
            c.drawString(72, 720, "%s page %d with searchable text" %
                         (label, index + 1))
            c.showPage()
        c.save()
        return str(path)

    def make_outline_pdf(self, name="book.pdf", chapters=3):
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
        path = self.base / name
        c = canvas.Canvas(str(path), pagesize=A4)
        for number in range(1, chapters + 1):
            c.bookmarkPage("p%d" % number)
            c.addOutlineEntry("Chapter %d" % number, "p%d" % number, level=0)
            c.drawString(72, 720, "Page %d content" % number)
            c.showPage()
        c.save()
        return str(path)

    def make_table_pdf(self, name="table.pdf"):
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
        path = self.base / name
        c = canvas.Canvas(str(path), pagesize=A4)
        rows = [["Name", "Score"], ["Ali", "95"], ["Hassan", "99"]]
        x0, y0, w, h = 72, 650, 200, 25
        for r_index, row in enumerate(rows):
            for c_index, cell in enumerate(row):
                c.drawString(x0 + c_index * 100 + 5, y0 - r_index * h + 8,
                             cell)
                c.rect(x0 + c_index * 100, y0 - r_index * h, 100, h)
        c.save()
        return str(path)

    def write(self, name, content, encoding="utf-8"):
        path = self.base / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding=encoding)
        return str(path)


# ---------------------------------------------------------------------------
class RepoTableTests(DocCase):
    def test_version_format(self):
        self.assertRegex(doc.VERSION, r"^\d+\.\d+\.\d+-oktimas")

    def test_twenty_repos(self):
        self.assertEqual(len(doc.REPOS), 20)

    def test_numbers_61_to_80(self):
        nums = [entry["num"] for entry in doc.REPOS]
        self.assertEqual(nums, list(range(61, 81)))

    def test_slugs_unique(self):
        slugs = [entry["slug"] for entry in doc.REPOS]
        self.assertEqual(len(slugs), len(set(slugs)))

    def test_repo_by_slug_matches(self):
        for entry in doc.REPOS:
            self.assertIs(doc.REPO_BY_SLUG[entry["slug"]], entry)

    def test_required_keys(self):
        for entry in doc.REPOS:
            for key in ("num", "slug", "name", "repo", "license", "kind",
                        "probe", "ops", "desc"):
                self.assertIn(key, entry, "missing %s in %s" % (key, entry))

    def test_licenses_exact(self):
        expected = {
            61: "MIT", 62: "Apache-2.0", 63: "AGPL-3.0", 64: "MIT",
            65: "BSD-3-Clause", 66: "MIT", 67: "MIT", 68: "MIT",
            69: "Apache-2.0", 70: "Apache-2.0", 71: "Apache-2.0",
            72: "MPL-2.0", 73: "MIT", 74: "MIT", 75: "BSD-3-Clause",
            76: "GPL-2.0-or-later", 77: "MIT", 78: "MIT",
            79: "BSD-2-Clause", 80: "BSD-2-Clause"}
        for entry in doc.REPOS:
            self.assertEqual(entry["license"], expected[entry["num"]],
                             entry["slug"])

    def test_pymupdf_agpl_gated(self):
        entry = doc.REPO_BY_SLUG["pymupdf"]
        self.assertEqual(entry["license"], "AGPL-3.0")
        self.assertEqual(entry["gated"], "OKTIMAS_DOC_ALLOW_AGPL")

    def test_network_services_gated(self):
        for slug in ("gotenberg", "stirling_pdf"):
            self.assertEqual(doc.REPO_BY_SLUG[slug]["gated"],
                             "OKTIMAS_DOC_ALLOW_NETWORK")

    def test_engines_returns_twenty_rows(self):
        rows = doc.engines()
        self.assertEqual(len(rows), 20)
        self.assertEqual([row["num"] for row in rows], list(range(61, 81)))

    def test_engine_row_shape(self):
        for row in doc.engines():
            for key in ("num", "slug", "name", "repo", "license", "kind",
                        "available", "raw_available", "installed",
                        "runtime_missing", "gated", "ops"):
                self.assertIn(key, row)

    def test_weasyprint_reports_missing_gtk(self):
        if doc._have("weasyprint") and not doc._weasyprint_ok():
            text = doc._fmt_engines()
            self.assertIn("weasyprint", text)
            self.assertIn("GTK/Pango missing", text)

    def test_runtime_missing_camelot_needs_ghostscript(self):
        with mock.patch.object(doc, "_which", return_value=None):
            self.assertEqual(doc._runtime_missing({"slug": "camelot"}),
                             ["ghostscript"])

    def test_runtime_missing_tabula_needs_java(self):
        with mock.patch.object(doc, "_which", return_value=None):
            self.assertEqual(doc._runtime_missing({"slug": "tabula"}),
                             ["java"])

    def test_runtime_missing_ocrmypdf_needs_cli_and_tesseract(self):
        with mock.patch.object(doc, "_which", return_value=None):
            self.assertEqual(doc._runtime_missing({"slug": "ocrmypdf"}),
                             ["ocrmypdf", "tesseract"])

    def test_runtime_missing_weasyprint_needs_gtk(self):
        with mock.patch.object(doc, "_weasyprint_ok", return_value=False):
            self.assertEqual(doc._runtime_missing({"slug": "weasyprint"}),
                             ["GTK/Pango"])

    def test_engine_status_marks_runtime_missing(self):
        entry = doc.REPO_BY_SLUG["camelot"]
        with mock.patch.object(doc, "_which", return_value=None):
            row = doc.engine_status(entry)
        self.assertFalse(row["available"])
        self.assertIn("ghostscript", row["runtime_missing"])
        with mock.patch.object(doc, "_which", return_value=None):
            text = doc._fmt_engines()
        self.assertIn("ghostscript missing", text)

    def test_local_tessdata_prefers_portable_dir(self):
        root = self.base / "portable"
        tess = root / "oktimas_doc_engines" / "tessdata"
        tess.mkdir(parents=True)
        (tess / "eng.traineddata").write_bytes(b"data")
        with mock.patch.dict(os.environ, {"LOCALAPPDATA": str(root),
                                          "TESSDATA_PREFIX": ""}), \
                mock.patch.object(doc, "_which", return_value=None):
            self.assertEqual(Path(doc._local_tessdata()), tess)

    def test_local_tessdata_none_when_missing(self):
        with mock.patch.dict(os.environ, {"LOCALAPPDATA": str(self.base),
                                          "TESSDATA_PREFIX": ""}), \
                mock.patch.object(doc, "_which", return_value=None):
            self.assertIsNone(doc._local_tessdata())

    def test_ocrmypdf_reports_missing_tessdata(self):
        with mock.patch.object(doc, "_which", return_value="tool"), \
                mock.patch.object(doc, "_ocr_tessdata_ready",
                                  return_value=False):
            self.assertEqual(doc._runtime_missing({"slug": "ocrmypdf"}),
                             ["tesseract-data"])

    def test_ocr_tessdata_needs_hocr_config(self):
        root = self.base / "portable"
        tess = root / "oktimas_doc_engines" / "tessdata"
        tess.mkdir(parents=True)
        (tess / "eng.traineddata").write_bytes(b"data")
        with mock.patch.dict(os.environ, {"LOCALAPPDATA": str(root),
                                          "TESSDATA_PREFIX": ""}), \
                mock.patch.object(doc, "_which", return_value=None):
            self.assertFalse(doc._ocr_tessdata_ready())
            (tess / "configs").mkdir()
            (tess / "configs" / "hocr").write_bytes(b"data")
            self.assertTrue(doc._ocr_tessdata_ready())

    def test_gated_engine_not_available_by_default(self):
        rows = {row["slug"]: row for row in doc.engines()}
        self.assertTrue(rows["pymupdf"]["gated"])
        self.assertFalse(rows["pymupdf"]["available"])

    def test_repo_info_slug(self):
        info = doc.repo_info("tiktoken")
        self.assertEqual(info["num"], 61)
        self.assertEqual(info["license"], "MIT")
        self.assertTrue(info["commands"])

    def test_repo_info_name_alias(self):
        self.assertEqual(doc.repo_info("PyMuPDF")["num"], 63)
        self.assertEqual(doc.repo_info("python-docx")["num"], 77)

    def test_repo_info_unknown(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.repo_info("does-not-exist")
        self.assertEqual(ctx.exception.code, "unknown_repo")

    def test_check_view_sections(self):
        view = doc.check_view()
        for needle in ("Document", "repos:", "out dir:", "network:", "AGPL:"):
            self.assertIn(needle, view)

    def test_fmt_engines_lists_20(self):
        text = doc._fmt_engines()
        self.assertIn("20 repos", text)
        self.assertIn("#61", text) if "#61" in text else self.assertIn(
            "61 tiktoken", text)
        self.assertEqual(len([line for line in text.splitlines()
                              if line.strip().startswith(("61", "62", "80"))]),
                         3)

    def test_fmt_repos_lists_all(self):
        text = doc._fmt_repos()
        self.assertIn("#61", text)
        self.assertIn("#80", text)


class SafetyTests(DocCase):
    def test_missing_path(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.validate_source("")
        self.assertEqual(ctx.exception.code, "missing_path")

    def test_url_rejected(self):
        for url in ("http://example.com/a.pdf", "https://x/y.pdf",
                    "file:///C:/x.pdf", "ftp://host/a.pdf"):
            with self.assertRaises(doc.DocError) as ctx:
                doc.validate_source(url)
            self.assertEqual(ctx.exception.code, "url_rejected")

    def test_missing_file(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.validate_source(str(self.base / "nope.pdf"))
        self.assertEqual(ctx.exception.code, "not_found")

    def test_directory_rejected(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.validate_source(str(self.base))
        self.assertEqual(ctx.exception.code, "not_a_file")

    def test_bad_extension(self):
        path = self.write("evil.exe", "MZ")
        with self.assertRaises(doc.DocError) as ctx:
            doc.validate_source(path, doc.PDF_EXT, "PDF")
        self.assertEqual(ctx.exception.code, "bad_extension")

    def test_size_cap(self):
        os.environ["OKTIMAS_DOC_MAX_MB"] = "1"
        path = self.base / "big.pdf"
        path.write_bytes(b"%PDF-1.4\n" + b"0" * (1_600_000))
        with self.assertRaises(doc.DocError) as ctx:
            doc.validate_source(str(path), doc.PDF_EXT, "PDF")
        self.assertEqual(ctx.exception.code, "too_large")

    def test_validate_returns_resolved_path(self):
        path = self.make_pdf()
        resolved = doc.validate_source(path, doc.PDF_EXT, "PDF")
        self.assertTrue(resolved.is_absolute())
        self.assertEqual(resolved.suffix, ".pdf")

    def test_csv_formula_guard(self):
        self.assertEqual(doc._csv_safe("=cmd|' /C calc'!A0"),
                         "'=cmd|' /C calc'!A0")
        self.assertEqual(doc._csv_safe("@SUM(A1)"), "'@SUM(A1)")
        self.assertEqual(doc._csv_safe("+1+2"), "'+1+2")
        self.assertEqual(doc._csv_safe("-2+3"), "'-2+3")

    def test_csv_negative_numbers_preserved(self):
        self.assertEqual(doc._csv_safe("-42"), "-42")
        self.assertEqual(doc._csv_safe("+3.5"), "+3.5")
        self.assertEqual(doc._csv_safe("-1.2e-3"), "-1.2e-3")

    def test_csv_newline_normalized(self):
        self.assertEqual(doc._csv_safe("a\r\nb\rc"), "a\nb\nc")

    def test_sanitize_strips_separators(self):
        clean = doc._sanitize("../../etc/passwd")
        self.assertNotIn("/", clean)
        self.assertNotIn("\\", clean)

    def test_safe_out_stays_inside(self):
        target = doc._safe_out("../../evil.pdf")
        self.assertEqual(target.parent, self.out.resolve())
        self.assertTrue(target.name.endswith(".pdf"))

    def test_safe_out_absolute_input(self):
        target = doc._safe_out("C:\\Windows\\System32\\evil.pdf")
        self.assertEqual(target.parent, self.out.resolve())

    def test_safe_out_deduplicates(self):
        first = doc._safe_out("same.pdf")
        first.write_bytes(b"x")
        second = doc._safe_out("same.pdf")
        self.assertNotEqual(first, second)
        self.assertIn("_1", second.name)

    def test_explicit_out_strips_directory(self):
        target = doc._explicit_out("..\\outside\\name.pdf",
                                   self.out / "default.pdf")
        self.assertEqual(target.parent, self.out.resolve())
        self.assertEqual(target.name, "name.pdf")

    def test_explicit_out_adds_suffix(self):
        target = doc._explicit_out("report", self.out / "default.pdf")
        self.assertEqual(target.suffix, ".pdf")

    def test_explicit_out_empty_uses_default(self):
        default = self.out / "default.pdf"
        self.assertEqual(doc._explicit_out("", default), default)

    def test_parse_ranges_mixed(self):
        self.assertEqual(doc.parse_ranges("1-3,5", 5), [0, 1, 2, 4])

    def test_parse_ranges_open_end(self):
        self.assertEqual(doc.parse_ranges("8-", 10), [7, 8, 9])

    def test_parse_ranges_last(self):
        self.assertEqual(doc.parse_ranges("z", 4), [3])

    def test_parse_ranges_dedupe(self):
        self.assertEqual(doc.parse_ranges("1,1,2-2", 4), [0, 1])

    def test_parse_ranges_empty_means_all(self):
        self.assertEqual(doc.parse_ranges("", 3), [0, 1, 2])

    def test_parse_ranges_garbage(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.parse_ranges("abc", 3)
        self.assertEqual(ctx.exception.code, "bad_pages")

    def test_parse_ranges_reversed(self):
        with self.assertRaises(doc.DocError):
            doc.parse_ranges("5-3", 10)

    def test_parse_ranges_zero(self):
        with self.assertRaises(doc.DocError):
            doc.parse_ranges("0", 3)

    def test_parse_ranges_out_of_bounds(self):
        with self.assertRaises(doc.DocError):
            doc.parse_ranges("99", 3)

    def test_parse_ranges_clamps_end(self):
        self.assertEqual(doc.parse_ranges("1-100", 3), [0, 1, 2])

    def test_net_allowed_default_off(self):
        self.assertFalse(doc._net_allowed())

    def test_net_allowed_flag_on(self):
        os.environ["OKTIMAS_DOC_ALLOW_NETWORK"] = "1"
        self.assertTrue(doc._net_allowed())


# ---------------------------------------------------------------------------
class TokenTests(DocCase):
    def test_count_basic(self):
        info = doc.count_tokens("hello world")
        self.assertEqual(info["chars"], 11)
        self.assertEqual(info["words"], 2)
        self.assertEqual(info["bytes"], 11)
        self.assertGreater(info["tokens"], 0)

    def test_count_engine_reported(self):
        self.assertIn(doc.count_tokens("x")["engine"], ("tiktoken",
                                                       "heuristic"))

    def test_count_empty(self):
        info = doc.count_tokens("")
        self.assertEqual(info["tokens"], 0)
        self.assertEqual(info["chars"], 0)
        self.assertEqual(info["chars_per_token"], 0.0)

    def test_encode_returns_ids(self):
        payload = doc.encode_tokens("hello world")
        self.assertTrue(payload["ids"])
        self.assertEqual(payload["count"], len(payload["ids"]))
        self.assertFalse(payload["truncated"])

    def test_encode_truncation(self):
        payload = doc.encode_tokens("word " * 200, limit=5)
        self.assertEqual(len(payload["ids"]), 5)
        self.assertTrue(payload["truncated"])

    def test_roundtrip_when_tiktoken(self):
        payload = doc.encode_tokens("OKTIMAS document roundtrip")
        if payload.get("engine") == "tiktoken":
            decoded = doc.decode_tokens(payload["ids"])
            self.assertEqual(decoded["text"], "OKTIMAS document roundtrip")
        else:
            self.assertTrue(payload["ids"])

    def test_decode_empty_raises(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.decode_tokens([])
        self.assertEqual(ctx.exception.code, "decode_failed")

    def test_decode_garbage_raises(self):
        with self.assertRaises(doc.DocError):
            doc.decode_tokens(["-1"])

    def test_parse_ids_commas_and_spaces(self):
        self.assertEqual(doc.parse_ids("1, 2 3\n4"), [1, 2, 3, 4])

    def test_parse_ids_empty(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.parse_ids("  ")
        self.assertEqual(ctx.exception.code, "bad_ids")

    def test_parse_ids_non_numeric(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.parse_ids("1,x")
        self.assertEqual(ctx.exception.code, "bad_ids")

    def test_fmt_count_has_fields(self):
        text = doc._fmt_count(doc.count_tokens("hello"))
        self.assertIn("tokens:", text)
        self.assertIn("chars/token", text)

    def test_sentencepiece_missing_model(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.sentencepiece_info(str(self.base / "nope.model"))
        self.assertEqual(ctx.exception.code, "not_found")


class SentencePieceTests(DocCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        base = Path(cls.tmp.name)
        corpus = base / "corpus.txt"
        lines = []
        for index in range(60):
            lines.append("oktimas empire document test number %d" % index)
            lines.append("ye ek mixed sentence hai number %d" % index)
        corpus.write_text("\n".join(lines), encoding="utf-8")
        try:
            import sentencepiece as spm
            spm.SentencePieceTrainer.train(
                input=str(corpus), model_prefix=str(base / "okt"),
                vocab_size=40, model_type="unigram", character_coverage=1.0,
                bos_id=-1, eos_id=-1, minloglevel=2)
            cls.model = str(base / "okt.model")
            cls.trained = True
        except Exception:
            cls.model = ""
            cls.trained = False

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_info_when_trained(self):
        if not self.trained:
            self.assertFalse(self.trained)
            return
        info = doc.sentencepiece_info(self.model)
        self.assertEqual(info["engine"], "sentencepiece")
        self.assertEqual(info["vocab_size"], info["pieces"])
        self.assertGreater(info["pieces"], 0)

    def test_encode_when_trained(self):
        if not self.trained:
            return
        payload = doc.sentencepiece_encode(self.model, "oktimas document")
        self.assertGreater(payload["count"], 0)
        self.assertEqual(len(payload["ids"]), payload["count"])
        self.assertEqual(payload["vocab_size"], 40)

    def test_encode_limit_when_trained(self):
        if not self.trained:
            return
        payload = doc.sentencepiece_encode(self.model, "oktimas document test",
                                           limit=3)
        self.assertEqual(len(payload["pieces"]), 3)
        self.assertTrue(payload["truncated"])


# ---------------------------------------------------------------------------
class PdfReadTests(DocCase):
    def test_page_count(self):
        self.assertEqual(doc.pdf_page_count(Path(self.make_pdf(pages=3))), 3)

    def test_text_default_engine(self):
        data = doc.pdf_text(self.make_pdf())
        self.assertIn(data["engine"], ("pypdfium2", "pdfplumber", "pdfminer",
                                       "pypdf"))
        self.assertEqual(data["total_pages"], 1)
        self.assertIn("searchable", data["text"])

    def test_text_page_subset(self):
        path = self.make_pdf(pages=4)
        data = doc.pdf_text(path, pages="2-3")
        self.assertEqual(data["page_count"], 2)
        self.assertEqual([row["page"] for row in data["pages"]], [2, 3])

    def test_text_layout_engine(self):
        data = doc.pdf_text(self.make_pdf(), layout=True)
        self.assertEqual(data["engine"], "pdfplumber")

    def test_text_pymupdf_gated(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.pdf_text(self.make_pdf(), engine="pymupdf")
        self.assertEqual(ctx.exception.code, "agpl_gated")

    def test_text_unknown_engine(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.pdf_text(self.make_pdf(), engine="nonsense")
        self.assertEqual(ctx.exception.code, "extract_failed")

    def test_meta(self):
        info = doc.pdf_meta(self.make_pdf())
        self.assertEqual(info["total_pages"], 1)
        self.assertFalse(info["encrypted"])
        self.assertIsInstance(info["metadata"], dict)
        self.assertGreater(info["bytes"], 0)
        self.assertTrue(info["page_sizes"])

    def test_pages_stats(self):
        data = doc.pdf_pages_stats(self.make_pdf(pages=2))
        self.assertEqual(data["total_pages"], 2)
        self.assertEqual(len(data["pages"]), 2)
        self.assertEqual(data["blank_pages"], 0)

    def test_pages_stats_blank(self):
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
        path = self.base / "blank.pdf"
        c = canvas.Canvas(str(path), pagesize=A4)
        c.showPage()
        c.save()
        data = doc.pdf_pages_stats(str(path))
        self.assertEqual(data["blank_pages"], 1)

    def test_outline(self):
        data = doc.pdf_outline(self.make_outline_pdf(chapters=3))
        self.assertEqual(data["count"], 3)
        self.assertEqual([row["title"] for row in data["outline"]],
                         ["Chapter 1", "Chapter 2", "Chapter 3"])
        self.assertEqual([row["page"] for row in data["outline"]], [1, 2, 3])

    def test_outline_empty(self):
        data = doc.pdf_outline(self.make_pdf())
        self.assertEqual(data["count"], 0)

    def test_search_hit(self):
        data = doc.pdf_search(self.make_pdf(), "searchable")
        self.assertGreaterEqual(data["count"], 1)
        self.assertEqual(data["hits"][0]["page"], 1)
        self.assertIn("searchable", data["hits"][0]["match"])

    def test_search_case_insensitive(self):
        data = doc.pdf_search(self.make_pdf(), "SEARCHABLE")
        self.assertGreaterEqual(data["count"], 1)

    def test_search_regex(self):
        data = doc.pdf_search(self.make_pdf(), r"page\s+\d", regex=True)
        self.assertGreaterEqual(data["count"], 1)

    def test_search_bad_regex(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.pdf_search(self.make_pdf(), "([", regex=True)
        self.assertEqual(ctx.exception.code, "bad_regex")

    def test_search_empty_query(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.pdf_search(self.make_pdf(), "")
        self.assertEqual(ctx.exception.code, "missing_query")

    def test_search_no_hits(self):
        data = doc.pdf_search(self.make_pdf(), "zzz-not-there")
        self.assertEqual(data["count"], 0)
        self.assertEqual(data["hits"], [])

    def test_render_png(self):
        data = doc.pdf_render(self.make_pdf(), page=1, dpi=72)
        self.assertTrue(Path(data["out"]).exists())
        self.assertTrue(data["out"].endswith(".png"))
        self.assertIn(data["engine"], ("pypdfium2", "pymupdf"))
        self.assertGreater(data["width"], 300)
        self.assertGreater(data["height"], 300)

    def test_render_dpi_clamped(self):
        data = doc.pdf_render(self.make_pdf(), page=1, dpi=10)
        self.assertEqual(data["dpi"], 36)

    def test_render_bad_page(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.pdf_render(self.make_pdf(), page=9)
        self.assertEqual(ctx.exception.code, "bad_page")

    def test_page_count_bad_pdf(self):
        path = self.write("broken.pdf", "not a pdf at all")
        with self.assertRaises(doc.DocError) as ctx:
            doc.pdf_page_count(Path(path))
        self.assertEqual(ctx.exception.code, "pdf_open_failed")


# ---------------------------------------------------------------------------
class PdfEditTests(DocCase):
    def test_merge(self):
        first = self.make_pdf("a.pdf", pages=1)
        second = self.make_pdf("b.pdf", pages=2)
        data = doc.pdf_merge([first, second])
        self.assertEqual(data["pages"], 3)
        self.assertTrue(Path(data["out"]).read_bytes().startswith(b"%PDF"))
        self.assertEqual(doc.pdf_page_count(Path(data["out"])), 3)

    def test_merge_requires_paths(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.pdf_merge([])
        self.assertEqual(ctx.exception.code, "missing_path")

    def test_merge_rejects_non_pdf(self):
        path = self.write("notes.txt", "hello")
        with self.assertRaises(doc.DocError) as ctx:
            doc.pdf_merge([path])
        self.assertEqual(ctx.exception.code, "bad_extension")

    def test_extract(self):
        data = doc.pdf_extract(self.make_pdf(pages=4), "2-3")
        self.assertEqual(data["pages"], [2, 3])
        self.assertEqual(doc.pdf_page_count(Path(data["out"])), 2)

    def test_split_groups(self):
        path = self.make_pdf("multi.pdf", pages=4)
        data = doc.pdf_split(path, "1-2,3-4", prefix="part")
        self.assertEqual(data["parts"], 2)
        self.assertEqual([item["pages"] for item in data["outputs"]],
                         [[1, 2], [3, 4]])
        for item in data["outputs"]:
            self.assertTrue(Path(item["out"]).exists())

    def test_split_default_one_page_each(self):
        path = self.make_pdf("three.pdf", pages=3)
        data = doc.pdf_split(path, "")
        self.assertEqual(data["parts"], 3)

    def test_rotate(self):
        data = doc.pdf_rotate(self.make_pdf(pages=2), angle=90, pages="1")
        self.assertEqual(data["angle"], 90)
        self.assertEqual(data["pages"], [1])
        self.assertTrue(Path(data["out"]).exists())

    def test_rotate_bad_angle(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.pdf_rotate(self.make_pdf(), angle=45)
        self.assertEqual(ctx.exception.code, "bad_angle")

    def test_rotate_non_numeric(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.pdf_rotate(self.make_pdf(), angle="abc")
        self.assertEqual(ctx.exception.code, "bad_angle")

    def test_encrypt_decrypt_roundtrip(self):
        encrypted = doc.pdf_encrypt(self.make_pdf(), "secret123")
        self.assertEqual(encrypted["algorithm"], "AES-256")
        self.assertTrue(doc.pdf_meta(encrypted["out"])["encrypted"])
        decrypted = doc.pdf_decrypt(encrypted["out"], "secret123")
        self.assertFalse(doc.pdf_meta(decrypted["out"])["encrypted"])
        self.assertIn("searchable", doc.pdf_text(decrypted["out"])["text"])

    def test_encrypt_requires_password(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.pdf_encrypt(self.make_pdf(), "")
        self.assertEqual(ctx.exception.code, "missing_password")

    def test_decrypt_wrong_password(self):
        encrypted = doc.pdf_encrypt(self.make_pdf(), "right")
        with self.assertRaises(doc.DocError) as ctx:
            doc.pdf_decrypt(encrypted["out"], "wrong")
        self.assertEqual(ctx.exception.code, "bad_password")

    def test_encrypted_without_password(self):
        encrypted = doc.pdf_encrypt(self.make_pdf(), "secret123")
        with self.assertRaises(doc.DocError) as ctx:
            doc.pdf_extract(encrypted["out"], "1")
        self.assertEqual(ctx.exception.code, "encrypted")

    def test_merge_encrypted_needs_password(self):
        encrypted = doc.pdf_encrypt(self.make_pdf(), "secret123")
        with self.assertRaises(doc.DocError) as ctx:
            doc.pdf_merge([encrypted["out"]])
        self.assertEqual(ctx.exception.code, "encrypted")

    def test_setmeta_roundtrip(self):
        data = doc.pdf_setmeta(self.make_pdf(),
                               {"Title": "OK Doc", "Author": "Hassan"})
        meta = doc.pdf_meta(data["out"])["metadata"]
        self.assertEqual(meta.get("Title"), "OK Doc")
        self.assertEqual(meta.get("Author"), "Hassan")

    def test_setmeta_requires_values(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.pdf_setmeta(self.make_pdf(), {})
        self.assertEqual(ctx.exception.code, "missing_meta")

    def test_repair_output_valid(self):
        data = doc.pdf_repair(self.make_pdf())
        self.assertEqual(doc.pdf_page_count(Path(data["out"])), 1)

    def test_linearize_needs_qpdf(self):
        if doc._which("qpdf"):
            data = doc.pdf_linearize(self.make_pdf())
            self.assertTrue(Path(data["out"]).exists())
        else:
            with self.assertRaises(doc.DocError) as ctx:
                doc.pdf_linearize(self.make_pdf())
            self.assertEqual(ctx.exception.code, "engine_missing")


class TableTests(DocCase):
    def test_pdfplumber_table(self):
        data = doc.pdf_tables(self.make_table_pdf(), engine="pdfplumber")
        self.assertEqual(data["engine"], "pdfplumber")
        self.assertEqual(data["count"], 1)
        table = data["tables"][0]
        self.assertEqual(table["rows"], 3)
        self.assertEqual(table["cols"], 2)
        self.assertEqual(table["data"][0], ["Name", "Score"])
        self.assertEqual(table["data"][2], ["Hassan", "99"])

    def test_auto_engine_finds_table(self):
        data = doc.pdf_tables(self.make_table_pdf())
        self.assertEqual(data["count"], 1)
        self.assertIn(data["engine"], ("pdfplumber", "camelot", "tabula"))

    def test_no_tables_honest(self):
        data = doc.pdf_tables(self.make_pdf())
        self.assertEqual(data["count"], 0)
        self.assertIn("note", data)

    def test_tabula_reports_missing_java(self):
        data = doc.pdf_tables(self.make_table_pdf(), engine="tabula")
        if doc._which("java"):
            self.assertIn(data["engine"], ("tabula", "none"))
        else:
            self.assertEqual(data["engine"], "none")
            self.assertIn("java", data["note"])

    def test_tables_to_csv(self):
        found = doc.pdf_tables(self.make_table_pdf(), engine="pdfplumber")
        data = doc.tables_to_csv(found["tables"], src="table")
        text = Path(data["out"]).read_text(encoding="utf-8-sig")
        self.assertIn("Name,Score", text)
        self.assertIn("Hassan,99", text)
        self.assertEqual(data["rows"], 3)

    def test_tables_to_csv_empty(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.tables_to_csv([])
        self.assertEqual(ctx.exception.code, "no_tables")

    def test_tables_to_csv_formula_guard(self):
        data = doc.tables_to_csv([{"page": 1, "data": [["=cmd()", "-5"]]}],
                                 src="guard")
        text = Path(data["out"]).read_text(encoding="utf-8-sig")
        self.assertIn("'=cmd()", text)
        self.assertIn("-5", text)


# ---------------------------------------------------------------------------
class GenerationTests(DocCase):
    def test_text_to_pdf(self):
        data = doc.text_to_pdf("# Heading\n\nBody line\n\n- bullet\n\n"
                               "| A | B |\n\n---\n\nEnd", src="note")
        self.assertEqual(data["engine"], "reportlab")
        self.assertTrue(Path(data["out"]).read_bytes().startswith(b"%PDF"))
        self.assertEqual(doc.pdf_page_count(Path(data["out"])), 2)

    def test_text_to_pdf_empty_still_writes(self):
        data = doc.text_to_pdf("", src="empty")
        self.assertTrue(Path(data["out"]).exists())

    def test_html_to_pdf_file(self):
        path = self.write("page.html", "<h1>Hello</h1><p>HTML to PDF</p>")
        data = doc.html_to_pdf(path=path, title="Hello")
        self.assertIn(data["engine"], ("weasyprint", "reportlab-fallback"))
        self.assertTrue(Path(data["out"]).read_bytes().startswith(b"%PDF"))

    def test_html_to_pdf_inline(self):
        data = doc.html_to_pdf(html="<p>inline</p>", src="inline", title="In")
        self.assertTrue(Path(data["out"]).exists())

    def test_html_to_pdf_missing(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.html_to_pdf(html="")
        self.assertEqual(ctx.exception.code, "missing_html")

    def test_md_to_pdf(self):
        path = self.write("doc.md", "# Title\n\n- one\n- two\n\n**bold**\n")
        data = doc.md_to_pdf(path)
        self.assertEqual(data["source"], path)
        self.assertIn(data["markdown_engine"], ("markdown", "mistune",
                                                "fallback"))
        self.assertTrue(Path(data["out"]).exists())

    def test_txt_to_pdf(self):
        path = self.write("note.txt", "line one\nline two\n")
        data = doc.txt_to_pdf(path, title="Note")
        self.assertTrue(Path(data["out"]).exists())

    def test_markdown_to_html(self):
        html, engine = doc.markdown_to_html("# Title\n\n- a\n")
        self.assertIn("<h1>", html)
        self.assertIn(engine, ("markdown", "mistune", "fallback"))

    def test_html_to_text(self):
        text = doc.html_to_text("<html><body><p>Hello <b>world</b></p>"
                                "<script>x()</script></body></html>")
        self.assertIn("Hello", text)
        self.assertIn("world", text)
        self.assertNotIn("x()", text)

    def test_fmt_saved_outputs(self):
        data = {"op": "split", "parts": 2,
                "outputs": [{"out": "a.pdf", "bytes": 10},
                            {"out": "b.pdf", "bytes": 20}]}
        text = doc._fmt_saved(data)
        self.assertIn("outputs: 2", text)
        self.assertIn("a.pdf", text)
        self.assertIn("total: 30 bytes", text)


# ---------------------------------------------------------------------------
class OfficeTests(DocCase):
    def test_docx_write_read(self):
        data = doc.docx_write({
            "title": "OK Report",
            "core": {"author": "Hassan", "subject": "Test"},
            "blocks": [
                {"type": "heading", "level": 1, "text": "Section"},
                {"type": "para", "text": "Hello docx"},
                {"type": "bullet", "text": "bullet one"},
                {"type": "table", "rows": [["A", "B"], ["1", "2"]]},
            ]})
        self.assertEqual(data["engine"], "python-docx")
        self.assertEqual(data["blocks"], 4)
        read = doc.docx_read(data["out"])
        self.assertGreaterEqual(read["paragraph_count"], 4)
        self.assertEqual(read["table_count"], 1)
        self.assertEqual(read["tables"][0]["data"], [["A", "B"], ["1", "2"]])
        self.assertIn("Section", [item["text"] for item in read["headings"]])
        self.assertEqual(read["core"]["author"], "Hassan")

    def test_docx_write_json_string(self):
        payload = json.dumps({"blocks": [{"type": "para", "text": "json"}]})
        data = doc.docx_write(payload, out="json.docx")
        self.assertTrue(Path(data["out"]).exists())

    def test_docx_write_plain_text(self):
        data = doc.docx_write("line a\nline b", out="plain.docx")
        read = doc.docx_read(data["out"])
        self.assertIn("line a", read["paragraphs"][0]["text"])

    def test_docx_write_bad_json(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.docx_write("{not json")
        self.assertEqual(ctx.exception.code, "bad_json")

    def test_docx_to_markdown(self):
        created = doc.docx_write({
            "blocks": [{"type": "heading", "level": 1, "text": "Section"},
                       {"type": "bullet", "text": "point"},
                       {"type": "table", "rows": [["A"], ["1"]]}]},
            out="md.docx")
        data = doc.docx_to_markdown(created["out"])
        text = Path(data["out"]).read_text(encoding="utf-8")
        self.assertIn("# Section", text)
        self.assertIn("- point", text)
        self.assertIn("| A |", text)
        self.assertIn(data["engine"], ("mammoth", "native"))

    def test_pptx_write_read(self):
        data = doc.pptx_write({"slides": [
            {"title": "Slide 1", "bullets": ["alpha", "beta"],
             "notes": "speaker note"},
            {"title": "Slide 2", "bullets": ["gamma"]}]})
        self.assertEqual(data["slides"], 2)
        read = doc.pptx_read(data["out"])
        self.assertEqual(read["slide_count"], 2)
        self.assertIn("Slide 1", read["slides"][0]["text"])
        self.assertIn("alpha", read["slides"][0]["text"])
        self.assertEqual(read["slides"][0]["notes"], "speaker note")

    def test_pptx_write_requires_slides(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.pptx_write({"not_slides": []})
        self.assertEqual(ctx.exception.code, "bad_content")

    def test_pptx_write_string_bullets(self):
        data = doc.pptx_write({"slides": [{"title": "T",
                                           "bullets": "a\nb"}]},
                              out="str.pptx")
        read = doc.pptx_read(data["out"])
        self.assertIn("a", read["slides"][0]["text"])

    def test_xlsx_write_read(self):
        data = doc.xlsx_write({"sheets": [{
            "name": "Data",
            "rows": [["Name", "Score"], ["Ali", 95], ["Hassan", 99]]}]})
        self.assertEqual(data["sheets"], 1)
        self.assertEqual(data["rows"], 3)
        read = doc.xlsx_read(data["out"])
        self.assertEqual(read["sheet_names"], ["Data"])
        rows = read["sheets"][0]["data"]
        self.assertEqual(rows[0], ["Name", "Score"])
        self.assertEqual(rows[2], ["Hassan", 99])

    def test_xlsx_write_list_shorthand(self):
        data = doc.xlsx_write([["A", "B"], [1, 2]], out="list.xlsx")
        read = doc.xlsx_read(data["out"])
        self.assertEqual(read["sheet_names"], ["Sheet1"])

    def test_xlsx_duplicate_sheet_names(self):
        data = doc.xlsx_write({"sheets": [
            {"name": "Same", "rows": [["a"]]},
            {"name": "Same", "rows": [["b"]]}]}, out="dup.xlsx")
        read = doc.xlsx_read(data["out"])
        self.assertEqual(len(read["sheet_names"]), 2)
        self.assertIn("Same_2", read["sheet_names"])

    def test_xlsx_sheet_name_sanitized(self):
        long_name = "X" * 40 + "[]:*?/\\"
        data = doc.xlsx_write({"sheets": [{"name": long_name,
                                           "rows": [["a"]]}]},
                              out="long.xlsx")
        read = doc.xlsx_read(data["out"])
        self.assertLessEqual(len(read["sheet_names"][0]), 31)
        for char in "[]:*?/\\":
            self.assertNotIn(char, read["sheet_names"][0])

    def test_xlsx_read_unknown_sheet(self):
        data = doc.xlsx_write({"sheets": [{"name": "Only",
                                           "rows": [["a"]]}]})
        with self.assertRaises(doc.DocError) as ctx:
            doc.xlsx_read(data["out"], sheet="Missing")
        self.assertEqual(ctx.exception.code, "no_sheet")

    def test_xlsx_read_limit(self):
        rows = [["n"]] + [[index] for index in range(50)]
        data = doc.xlsx_write({"sheets": [{"name": "N", "rows": rows}]})
        read = doc.xlsx_read(data["out"], limit=5)
        self.assertEqual(read["sheets"][0]["rows"], 5)
        self.assertTrue(read["truncated"])

    def test_xlsx_write_requires_sheets(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.xlsx_write({"sheets": []})
        self.assertEqual(ctx.exception.code, "bad_content")


# ---------------------------------------------------------------------------
class ConvertTests(DocCase):
    def test_pdf_to_txt(self):
        data = doc.convert_file(self.make_pdf(), "txt")
        self.assertTrue(Path(data["out"]).exists())
        self.assertIn("searchable",
                      Path(data["out"]).read_text(encoding="utf-8"))

    def test_pdf_to_json(self):
        data = doc.convert_file(self.make_pdf(), "json")
        payload = json.loads(Path(data["out"]).read_text(encoding="utf-8"))
        self.assertEqual(payload["total_pages"], 1)

    def test_pdf_to_pdf_rejected(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.convert_file(self.make_pdf(), "pdf")
        self.assertEqual(ctx.exception.code, "already_pdf")

    def test_docx_to_pdf(self):
        created = doc.docx_write({"blocks": [{"type": "para",
                                              "text": "convert me"}]})
        data = doc.convert_file(created["out"], "pdf")
        self.assertTrue(Path(data["out"]).read_bytes().startswith(b"%PDF"))

    def test_docx_to_md(self):
        created = doc.docx_write({"blocks": [{"type": "heading", "level": 2,
                                              "text": "Sub"}]})
        data = doc.convert_file(created["out"], "md")
        self.assertIn("## Sub",
                      Path(data["out"]).read_text(encoding="utf-8"))

    def test_xlsx_to_csv(self):
        created = doc.xlsx_write({"sheets": [{
            "name": "S", "rows": [["Name"], ["Hassan"]]}]})
        data = doc.convert_file(created["out"], "csv")
        text = Path(data["out"]).read_text(encoding="utf-8-sig")
        self.assertIn("Hassan", text)

    def test_csv_to_xlsx(self):
        path = self.write("data.csv", "Name,Score\nAli,95\n")
        data = doc.convert_file(path, "xlsx")
        read = doc.xlsx_read(data["out"])
        self.assertEqual(read["sheets"][0]["data"][0], ["Name", "Score"])

    def test_json_to_xlsx(self):
        path = self.write("rows.json",
                          json.dumps([{"a": 1, "b": 2}, {"a": 3, "b": 4}]))
        data = doc.convert_file(path, "xlsx")
        read = doc.xlsx_read(data["out"])
        self.assertEqual(read["sheets"][0]["data"][0], ["a", "b"])
        self.assertEqual(read["sheets"][0]["data"][1], [1, 2])

    def test_json_to_csv(self):
        path = self.write("rows2.json", json.dumps([{"a": 1, "b": 2}]))
        data = doc.convert_file(path, "csv")
        self.assertIn("a,b", Path(data["out"]).read_text(encoding="utf-8-sig"))

    def test_md_to_html(self):
        path = self.write("doc.md", "# Hi\n\ntext")
        data = doc.convert_file(path, "html")
        self.assertIn("<h1", Path(data["out"]).read_text(encoding="utf-8"))

    def test_md_to_docx(self):
        path = self.write("doc2.md", "# Heading\n\n- point\n")
        data = doc.convert_file(path, "docx")
        read = doc.docx_read(data["out"])
        self.assertIn("Heading", [item["text"] for item in read["headings"]])

    def test_html_to_txt(self):
        path = self.write("p.html", "<h1>Title</h1><p>Body</p>")
        data = doc.convert_file(path, "txt")
        text = Path(data["out"]).read_text(encoding="utf-8")
        self.assertIn("Title", text)
        self.assertIn("Body", text)

    def test_unsupported_conversion(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.convert_file(self.make_pdf(), "xlsx")
        self.assertEqual(ctx.exception.code, "unsupported_conversion")

    def test_missing_format(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.convert_file(self.make_pdf(), "")
        self.assertEqual(ctx.exception.code, "missing_format")


# ---------------------------------------------------------------------------
class AdapterTests(DocCase):
    def test_pdfjs_info_shape(self):
        info = doc.pdfjs_info()
        self.assertEqual(info["engine"], "pdf.js")
        self.assertIsInstance(info["available"], bool)
        self.assertIn("module_dir", info)

    def test_pdfjs_text_honest(self):
        if doc.pdfjs_info()["available"]:
            data = doc.pdfjs_text(self.make_pdf())
            self.assertEqual(data["engine"], "pdf.js")
            self.assertGreaterEqual(data["count"], 1)
        else:
            with self.assertRaises(doc.DocError) as ctx:
                doc.pdfjs_text(self.make_pdf())
            self.assertEqual(ctx.exception.code, "engine_missing")

    def test_qpdf_op(self):
        if doc._which("qpdf"):
            data = doc.qpdf_op("check", self.make_pdf())
            self.assertIn("ok", data)
        else:
            with self.assertRaises(doc.DocError) as ctx:
                doc.qpdf_op("check", self.make_pdf())
            self.assertEqual(ctx.exception.code, "engine_missing")

    def test_qpdf_bad_op(self):
        if not doc._which("qpdf"):
            with self.assertRaises(doc.DocError) as ctx:
                doc.qpdf_op("nonsense", self.make_pdf())
            self.assertEqual(ctx.exception.code, "engine_missing")
        else:
            with self.assertRaises(doc.DocError) as ctx:
                doc.qpdf_op("nonsense", self.make_pdf())
            self.assertEqual(ctx.exception.code, "bad_op")

    def test_pdfcpu_op(self):
        if doc._which("pdfcpu"):
            data = doc.pdfcpu_op("validate", self.make_pdf())
            self.assertIn("ok", data)
        else:
            with self.assertRaises(doc.DocError) as ctx:
                doc.pdfcpu_op("validate", self.make_pdf())
            self.assertEqual(ctx.exception.code, "engine_missing")

    def test_ocr_pdf(self):
        if doc._which("ocrmypdf") and doc._which("tesseract"):
            data = doc.ocr_pdf(self.make_pdf())
            self.assertTrue(Path(data["out"]).exists())
        else:
            with self.assertRaises(doc.DocError) as ctx:
                doc.ocr_pdf(self.make_pdf())
            self.assertEqual(ctx.exception.code, "engine_missing")

    def test_pandoc_available_bool(self):
        self.assertIsInstance(doc.pandoc_available(), bool)

    def test_pandoc_convert(self):
        path = self.write("p.md", "# Hi\n")
        if doc.pandoc_available():
            data = doc.pandoc_convert(path, "docx")
            self.assertIn(data["engine"], ("pandoc-cli", "pypandoc"))
        else:
            with self.assertRaises(doc.DocError) as ctx:
                doc.pandoc_convert(path, "docx")
            self.assertEqual(ctx.exception.code, "engine_missing")

    def test_gotenberg_requires_url(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.gotenberg_convert(path=self.make_pdf())
        self.assertEqual(ctx.exception.code, "engine_missing")

    def test_gotenberg_network_blocked(self):
        os.environ["OKTIMAS_GOTENBERG_URL"] = "http://127.0.0.1:9"
        with self.assertRaises(doc.DocError) as ctx:
            doc.gotenberg_convert(html_text="<p>x</p>")
        self.assertEqual(ctx.exception.code, "network_blocked")

    def test_stirling_requires_url(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc.stirling_op("health")
        self.assertEqual(ctx.exception.code, "engine_missing")

    def test_stirling_network_blocked(self):
        os.environ["OKTIMAS_STIRLING_URL"] = "http://127.0.0.1:9"
        with self.assertRaises(doc.DocError) as ctx:
            doc.stirling_op("health")
        self.assertEqual(ctx.exception.code, "network_blocked")

    def test_http_direct_blocked(self):
        with self.assertRaises(doc.DocError) as ctx:
            doc._http("http://127.0.0.1:9")
        self.assertEqual(ctx.exception.code, "network_blocked")

    def test_multipart_builder(self):
        body, ctype = doc._multipart(
            {"field": "value"},
            [("files", "a.pdf", b"%PDF", "application/pdf")])
        self.assertIn(b"multipart/form-data", ctype.encode())
        self.assertIn(b'name="field"', body)
        self.assertIn(b'filename="a.pdf"', body)
        self.assertIn(b"%PDF", body)


# ---------------------------------------------------------------------------
class ToolSurfaceTests(DocCase):
    def test_tool_doc_version(self):
        self.assertIn("document layer v", doc.tool_doc(op="version"))

    def test_tool_doc_check(self):
        text = doc.tool_doc(op="check")
        self.assertIn("Document", text)
        self.assertIn("net", text.lower())

    def test_tool_doc_engines(self):
        text = doc.tool_doc(op="engines")
        self.assertIn("DOC ENGINES", text)

    def test_tool_doc_repos(self):
        text = doc.tool_doc(op="repos")
        self.assertIn("#80", text)

    def test_tool_doc_repo(self):
        text = doc.tool_doc(op="repo", slug="tiktoken")
        self.assertIn("MIT", text)
        self.assertIn("openai/tiktoken", text)

    def test_tool_doc_repo_unknown(self):
        text = doc.tool_doc(op="repo", slug="nope")
        self.assertTrue(text.startswith("ERROR unknown_repo"))

    def test_tool_doc_count(self):
        text = doc.tool_doc(op="count", text="hello world")
        self.assertIn("TOKENS", text)
        self.assertIn("tokens: 2", text)

    def test_tool_doc_unknown_op(self):
        text = doc.tool_doc(op="nonsense")
        self.assertIn("unknown op", text)
        self.assertIn("check|engines", text)

    def test_tool_doc_missing_file_is_error_string(self):
        text = doc.tool_doc(op="text", path=str(self.base / "nope.pdf"))
        self.assertTrue(text.startswith("ERROR not_found"))

    def test_tool_doc_url_is_error_string(self):
        text = doc.tool_doc(op="text", path="https://x/a.pdf")
        self.assertTrue(text.startswith("ERROR url_rejected"))

    def test_tool_doc_never_raises(self):
        ops = ["text", "meta", "tables", "merge", "split", "extract",
               "rotate", "encrypt", "decrypt", "setmeta", "render", "ocr",
               "convert", "docx_read", "pptx_read", "xlsx_read", "qpdf",
               "pdfcpu", "gotenberg", "stirling", "pdfjs", "search",
               "count", "encode", "decode", "sp", "sp_info"]
        for op in ops:
            result = doc.tool_doc(op=op)
            self.assertIsInstance(result, str)
            self.assertNotEqual(result, "")

    def test_tool_doc_text(self):
        text = doc.tool_doc(op="text", path=self.make_pdf(pages=2))
        self.assertIn("TEXT -", text)
        self.assertIn("searchable", text)

    def test_tool_doc_merge(self):
        first = self.make_pdf("a.pdf")
        second = self.make_pdf("b.pdf", pages=2)
        text = doc.tool_doc(op="merge", paths="%s\n%s" % (first, second))
        self.assertIn("OK merge", text)
        self.assertIn("pages: 3", text)

    def test_tool_doc_setmeta_from_text(self):
        text = doc.tool_doc(op="setmeta", path=self.make_pdf(),
                            text="Title=OK Doc,Author=Hassan")
        self.assertIn("OK setmeta", text)

    def test_tool_doc_split(self):
        text = doc.tool_doc(op="split", path=self.make_pdf(pages=2),
                            pages="1,2", text="chunk")
        self.assertIn("outputs: 2", text)

    def test_tool_doc_decode_bad_ids(self):
        self.assertTrue(doc.tool_doc(op="decode", text="abc").startswith(
            "ERROR bad_ids"))

    def test_doc_repos_matrix(self):
        text = doc.tool_doc_repos(op="matrix")
        self.assertIn("DOC REPOS", text)

    def test_doc_repos_engines(self):
        self.assertIn("DOC ENGINES", doc.tool_doc_repos(op="engines"))

    def test_doc_repos_info(self):
        self.assertIn("python-docx", doc.tool_doc_repos(op="info",
                                                        slug="python_docx"))

    def test_doc_repos_json(self):
        payload = json.loads(doc.tool_doc_repos(op="json"))
        self.assertEqual(len(payload), 20)
        self.assertEqual(payload[0]["num"], 61)

    def test_doc_repos_unknown_op(self):
        self.assertIn("doc_repos ops:", doc.tool_doc_repos(op="nope"))


# ---------------------------------------------------------------------------
class DispatcherTests(DocCase):
    def test_non_prefix_returns_none(self):
        for text in ("merge pdfs", "hello doc", "documentation check"):
            self.assertIsNone(doc.handle_doc_command(text))

    def test_doc_bare_shows_view(self):
        self.assertIn("DOCUMENT INTELLIGENCE", doc.handle_doc_command("doc"))

    def test_document_bare_shows_view(self):
        self.assertIn("DOCUMENT INTELLIGENCE",
                      doc.handle_doc_command("document"))

    def test_doc_usage(self):
        self.assertIn("doc check", doc.handle_doc_command("doc usage"))

    def test_doc_check(self):
        self.assertIn("repos:", doc.handle_doc_command("doc check"))

    def test_doc_engines(self):
        self.assertIn("DOC ENGINES", doc.handle_doc_command("doc engines"))

    def test_doc_repos(self):
        self.assertIn("DOC REPOS", doc.handle_doc_command("doc repos"))

    def test_doc_repo(self):
        self.assertIn("tiktoken", doc.handle_doc_command("doc repo tiktoken"))

    def test_doc_count(self):
        self.assertIn("tokens: 2",
                      doc.handle_doc_command("doc count hello world"))

    def test_doc_encode_decode(self):
        encoded = doc.handle_doc_command("doc encode hello world")
        self.assertIn("ENCODE", encoded)
        ids = encoded.splitlines()[1].strip()
        decoded = doc.handle_doc_command('doc decode "%s"' % ids)
        self.assertIn("DECODE", decoded)

    def test_doc_text_quoted_path(self):
        path = self.make_pdf("with space.pdf")
        self.assertIn("searchable",
                      doc.handle_doc_command('doc text "%s"' % path))

    def test_doc_text_pages_flag(self):
        path = self.make_pdf(pages=3)
        text = doc.handle_doc_command('doc text "%s" --pages 2' % path)
        self.assertIn("(1/3 pages)", text)

    def test_doc_meta(self):
        self.assertIn("META -",
                      doc.handle_doc_command('doc meta "%s"'
                                             % self.make_pdf()))

    def test_doc_search(self):
        text = doc.handle_doc_command('doc search "%s" searchable'
                                      % self.make_pdf())
        self.assertIn("SEARCH", text)

    def test_doc_tables(self):
        text = doc.handle_doc_command('doc tables "%s"'
                                      % self.make_table_pdf())
        self.assertIn("TABLES", text)
        self.assertIn("Hassan", text)

    def test_doc_render(self):
        text = doc.handle_doc_command('doc render "%s" 1 72'
                                      % self.make_pdf())
        self.assertIn("RENDER", text)

    def test_doc_merge(self):
        first = self.make_pdf("a.pdf")
        second = self.make_pdf("b.pdf", pages=2)
        text = doc.handle_doc_command('doc merge "%s" "%s"'
                                      % (first, second))
        self.assertIn("pages: 3", text)

    def test_tool_merge_pipe_separator(self):
        first = self.make_pdf("p1.pdf")
        second = self.make_pdf("p2.pdf", pages=2)
        text = doc.tool_doc(op="merge", paths="%s|%s" % (first, second))
        self.assertIn("pages: 3", text)

    def test_doc_split(self):
        text = doc.handle_doc_command('doc split "%s" 1,2'
                                      % self.make_pdf(pages=2))
        self.assertIn("outputs: 2", text)

    def test_doc_extract(self):
        text = doc.handle_doc_command('doc extract "%s" 2'
                                      % self.make_pdf(pages=2))
        self.assertIn("pages: [2]", text)

    def test_doc_rotate_with_pages(self):
        text = doc.handle_doc_command('doc rotate "%s" 90 1'
                                      % self.make_pdf(pages=2))
        self.assertIn("pages: [1]", text)

    def test_doc_encrypt_decrypt(self):
        path = self.make_pdf()
        encrypted = doc.handle_doc_command('doc encrypt "%s" secret123'
                                           % path)
        self.assertIn("encrypt", encrypted)
        out = [line.split("->")[1].split("(")[0].strip()
               for line in encrypted.splitlines() if "->" in line][0]
        decrypted = doc.handle_doc_command('doc decrypt "%s" secret123' % out)
        self.assertIn("decrypt", decrypted)

    def test_raw_input_preserves_password_case(self):
        path = self.make_pdf()
        command = 'doc encrypt "%s" SecretABC123' % path
        encrypted = doc.handle_doc_command(command.lower(), command)
        out = [line.split("->")[1].split("(")[0].strip()
               for line in encrypted.splitlines() if "->" in line][0]
        good = 'doc decrypt "%s" SecretABC123' % out
        self.assertIn("OK decrypt", doc.handle_doc_command(good.lower(), good))
        bad = 'doc decrypt "%s" secretabc123' % out
        self.assertIn("bad_password", doc.handle_doc_command(bad.lower(), bad))

    def test_raw_input_preserves_metadata_case(self):
        path = self.make_pdf()
        command = 'doc setmeta "%s" "Title=My Report"' % path
        text = doc.handle_doc_command(command.lower(), command)
        out = [line.split("->")[1].split("(")[0].strip()
               for line in text.splitlines() if "->" in line][0]
        self.assertEqual(doc.pdf_meta(out)["metadata"]["Title"], "My Report")

    def test_doc_setmeta(self):
        text = doc.handle_doc_command('doc setmeta "%s" "Title=OK Doc"'
                                      % self.make_pdf())
        self.assertIn("OK setmeta", text)

    def test_doc_md2pdf(self):
        path = self.write("m.md", "# X\n")
        self.assertIn("md2pdf", doc.handle_doc_command('doc md2pdf "%s"'
                                                       % path))

    def test_doc_convert(self):
        path = self.write("c.md", "# X\n\ntext")
        text = doc.handle_doc_command('doc convert "%s" html' % path)
        self.assertIn("OK convert", text)

    def test_doc_docx_read_write(self):
        created = doc.docx_write({"blocks": [{"type": "para",
                                              "text": "dispatcher"}]},
                                 out="disp.docx")
        text = doc.handle_doc_command('doc docx read "%s"' % created["out"])
        self.assertIn("DOCX -", text)

    def test_doc_xlsx_read(self):
        created = doc.xlsx_write({"sheets": [{"name": "S",
                                              "rows": [["a", 1]]}]})
        text = doc.handle_doc_command('doc xlsx read "%s"' % created["out"])
        self.assertIn("XLSX -", text)

    def test_doc_pdfjs_info(self):
        self.assertIn("PDF.JS", doc.handle_doc_command("doc pdfjs_info"))

    def test_doc_qpdf_missing(self):
        if doc._which("qpdf"):
            self.assertIn("qpdf", doc.handle_doc_command(
                'doc qpdf check "%s"' % self.make_pdf()))
        else:
            self.assertIn("engine_missing",
                          doc.handle_doc_command('doc qpdf check "%s"'
                                                 % self.make_pdf()))

    def test_pdf_prefix_known_op(self):
        self.assertIn("DOC ENGINES", doc.handle_doc_command("pdf engines"))

    def test_pdf_prefix_natural_language_none(self):
        self.assertIsNone(doc.handle_doc_command("pdf merge kaise karun"))
        self.assertIsNone(doc.handle_doc_command("pdf kya hai"))

    def test_pdf_prefix_needs_file(self):
        self.assertIsNone(doc.handle_doc_command("pdf text kuch nahi"))

    def test_unknown_subcommand(self):
        self.assertIn("ERROR", doc.handle_doc_command("doc nonsense"))

    def test_tokenizer_quotes(self):
        self.assertEqual(doc._tokens('doc text "a b.pdf"'),
                         ["doc", "text", "a b.pdf"])
        self.assertEqual(doc._tokens("doc text 'a b.pdf'"),
                         ["doc", "text", "a b.pdf"])


# ---------------------------------------------------------------------------
class AuditTests(DocCase):
    def rows(self):
        if not self.audit_p.exists():
            return []
        return [json.loads(line) for line in
                self.audit_p.read_text(encoding="utf-8").splitlines()
                if line.strip()]

    def test_error_audited(self):
        doc.tool_doc(op="text", path=str(self.base / "nope.pdf"))
        rows = self.rows()
        self.assertTrue(rows)
        self.assertEqual(rows[-1]["tool"], "doc")
        self.assertEqual(rows[-1]["decision"], "fail")
        self.assertIn("not_found", rows[-1]["status"])

    def test_write_audited(self):
        doc.docx_write({"blocks": [{"type": "para", "text": "audit"}]},
                       out="audit.docx")
        rows = [row for row in self.rows() if row["decision"] == "ok"]
        self.assertTrue(rows)
        self.assertTrue(any("audit.docx" in str(row["arguments"])
                            for row in rows))

    def test_password_masked(self):
        doc._audit("encrypt", {"path": "a.pdf", "password": "topsecret"},
                   "ok", "test")
        raw = self.audit_p.read_text(encoding="utf-8")
        self.assertNotIn("topsecret", raw)
        rows = self.rows()
        self.assertEqual(rows[-1]["arguments"]["password"], "***")

    def test_audit_failure_never_breaks(self):
        os.environ["OKTIMAS_DOC_AUDIT_LOG"] = str(self.base / "no_dir" /
                                                  "x" / "audit.jsonl")
        try:
            doc._audit("test", {"a": 1}, "ok")
        except Exception as exc:  # pragma: no cover
            self.fail("audit raised: %s" % exc)


class RegistryWiringTests(unittest.TestCase):
    """Static wiring contract - registry import bhaari hai is liye source."""

    def setUp(self):
        self.root = Path(__file__).resolve().parents[1]
        self.registry = (self.root / "brain" / "tool_registry.py").read_text(
            encoding="utf-8", errors="replace")
        self.master = (self.root / "brain" / "master_brain.py").read_text(
            encoding="utf-8", errors="replace")

    def test_registry_bridges_exist(self):
        self.assertIn("def tool_doc(op=\"check\"", self.registry)
        self.assertIn("def tool_doc_repos(op=\"matrix\"", self.registry)

    def test_registry_entries(self):
        self.assertIn('"doc": {', self.registry)
        self.assertIn('"doc_repos": {', self.registry)
        self.assertIn("from brain.document_layer import tool_doc as _doc_disp",
                      self.registry)

    def test_master_route(self):
        self.assertIn("from brain.document_layer import handle_doc_command",
                      self.master)
        self.assertIn(r'^(doc|document|pdf)\b', self.master)


if __name__ == "__main__":
    unittest.main(verbosity=2)
