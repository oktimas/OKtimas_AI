"""CV layer tests (feature #8, opencv Apache-2.0 port).

Offline + deterministic: sab images tmp mein generate hoti hain, out dir aur
audit path env se tmp par set hote hain. Koi network call nahi.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import cv_layer as cv


class CvCase(unittest.TestCase):
    """Har test ke liye fresh tmp source dir + out dir + audit log."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_CV_OUT", "OKTIMAS_CV_MAX_MB", "OKTIMAS_CV_AUDIT_LOG")}
        base = Path(self.tmp.name)
        self.out = base / "out"
        self.audit_p = base / "cv_audit.jsonl"
        os.environ["OKTIMAS_CV_OUT"] = str(self.out)
        os.environ["OKTIMAS_CV_AUDIT_LOG"] = str(self.audit_p)
        os.environ.pop("OKTIMAS_CV_MAX_MB", None)

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    # -- helpers
    def make_image(self, name="img.png", size=(100, 80), mode="RGB",
                   color=(120, 130, 140), pattern=None):
        from PIL import Image, ImageDraw
        img = Image.new(mode, size, color)
        if pattern == "checker":
            draw = ImageDraw.Draw(img)
            for y in range(0, size[1], 8):
                for x in range(0, size[0], 8):
                    if (x // 8 + y // 8) % 2 == 0:
                        draw.rectangle([x, y, x + 7, y + 7], fill=(0, 0, 0))
        path = Path(self.tmp.name) / name
        img.save(str(path))
        return str(path)


class ValidatePathTests(CvCase):
    def test_empty_path(self):
        with self.assertRaises(cv.CvError) as ctx:
            cv.validate_path("")
        self.assertEqual(ctx.exception.code, "empty_path")

    def test_url_rejected(self):
        for url in ("http://example.com/a.png", "https://x/y.jpg",
                    "file:///z.png", "ftp://host/a.png"):
            with self.assertRaises(cv.CvError) as ctx:
                cv.validate_path(url)
            self.assertEqual(ctx.exception.code, "url_rejected")

    def test_missing_file(self):
        with self.assertRaises(cv.CvError) as ctx:
            cv.validate_path(str(Path(self.tmp.name) / "ghost.png"))
        self.assertEqual(ctx.exception.code, "not_found")

    def test_directory_rejected(self):
        with self.assertRaises(cv.CvError) as ctx:
            cv.validate_path(str(Path(self.tmp.name)))
        self.assertEqual(ctx.exception.code, "not_a_file")

    def test_bad_extension(self):
        p = Path(self.tmp.name) / "notes.txt"
        p.write_text("hello", encoding="utf-8")
        with self.assertRaises(cv.CvError) as ctx:
            cv.validate_path(str(p))
        self.assertEqual(ctx.exception.code, "bad_ext")

    def test_size_cap(self):
        os.environ["OKTIMAS_CV_MAX_MB"] = "1"
        p = Path(self.tmp.name) / "big.png"
        p.write_bytes(b"\x00" * (1_500_000))
        with self.assertRaises(cv.CvError) as ctx:
            cv.validate_path(str(p))
        self.assertEqual(ctx.exception.code, "too_big")

    def test_quotes_stripped(self):
        p = self.make_image()
        self.assertEqual(cv.validate_path('"%s"' % p), str(Path(p)))
        self.assertEqual(cv.validate_path("'%s'" % p), str(Path(p)))

    def test_ok_path(self):
        p = self.make_image()
        self.assertEqual(cv.validate_path(p), str(Path(p)))


class OpenImageTests(CvCase):
    def test_engine_missing(self):
        p = self.make_image()
        orig = cv._pil
        cv._pil = lambda: None
        try:
            with self.assertRaises(cv.CvError) as ctx:
                cv.open_image(p)
            self.assertEqual(ctx.exception.code, "engine_missing")
        finally:
            cv._pil = orig

    def test_decode_fail(self):
        p = Path(self.tmp.name) / "broken.png"
        p.write_bytes(b"not an image at all")
        with self.assertRaises(cv.CvError) as ctx:
            cv.open_image(str(p))
        self.assertEqual(ctx.exception.code, "decode_fail")

    def test_pixel_bomb(self):
        p = self.make_image(size=(20, 20))
        orig = cv.MAX_PIXELS
        cv.MAX_PIXELS = 100
        try:
            with self.assertRaises(cv.CvError) as ctx:
                cv.open_image(p)
            self.assertEqual(ctx.exception.code, "pixel_bomb")
        finally:
            cv.MAX_PIXELS = orig

    def test_rgba_converted_to_rgb(self):
        p = self.make_image(mode="RGBA", color=(1, 2, 3, 128))
        img = cv.open_image(p)
        self.assertEqual(img.mode, "RGB")

    def test_l_mode_preserved(self):
        p = self.make_image(mode="L", color=90)
        self.assertEqual(cv.open_image(p).mode, "L")


class InfoTests(CvCase):
    def test_dimensions_and_aspect(self):
        p = self.make_image(size=(200, 100))
        d = cv.image_info(p)
        self.assertEqual((d["width"], d["height"]), (200, 100))
        self.assertEqual(d["aspect"], 2.0)
        self.assertEqual(d["megapixels"], 0.02)

    def test_bytes_and_format(self):
        p = self.make_image()
        d = cv.image_info(p)
        self.assertGreater(d["bytes"], 0)
        self.assertEqual(d["format"], "PNG")

    def test_portrait_aspect(self):
        p = self.make_image(size=(50, 100))
        self.assertEqual(cv.image_info(p)["aspect"], 0.5)


class QualityTests(CvCase):
    def test_sharp_checker_high_blur(self):
        p = self.make_image(size=(200, 200), pattern="checker")
        d = cv.quality_report(p)
        self.assertIsNotNone(d["blur_score"])
        self.assertGreater(d["blur_score"], 0)
        self.assertIn(d["verdict"], ("soft", "sharp ✅", "blurry ⚠️"))

    def test_flat_image_brightness(self):
        p = self.make_image(color=(255, 255, 255))
        d = cv.quality_report(p)
        self.assertAlmostEqual(d["brightness"], 1.0, places=2)
        self.assertAlmostEqual(d["contrast"], 0.0, places=2)

    def test_verdict_thresholds(self):
        self.assertIn("blurry", cv._verdict(10.0))
        self.assertEqual(cv._verdict(100.0), "soft")
        self.assertIn("sharp", cv._verdict(500.0))
        self.assertIn("unknown", cv._verdict(None))

    def test_numpy_missing_blur_none(self):
        p = self.make_image()
        orig = cv._np
        cv._np = lambda: None
        try:
            d = cv.quality_report(p)
            self.assertIsNone(d["blur_score"])
            self.assertIn("unknown", d["verdict"])
            self.assertNotIn("brightness", d)
        finally:
            cv._np = orig

    def test_cv2_missing_uses_numpy_fallback(self):
        p = self.make_image(size=(120, 120), pattern="checker")
        orig = cv._cv2
        cv._cv2 = lambda: None
        try:
            self.assertIsNotNone(cv.blur_score(cv.open_image(p)))
        finally:
            cv._cv2 = orig


class DiffTests(CvCase):
    def test_identical_images(self):
        p1 = self.make_image("a.png")
        p2 = self.make_image("b.png")
        d = cv.diff_images(p1, p2)
        self.assertEqual(d["mean_abs_diff"], 0.0)
        self.assertEqual(d["changed_pct"], 0.0)
        self.assertTrue(d.get("identical"))

    def test_different_images(self):
        p1 = self.make_image("a.png", color=(0, 0, 0))
        p2 = self.make_image("b.png", color=(255, 255, 255))
        d = cv.diff_images(p1, p2)
        self.assertGreater(d["mean_abs_diff"], 0.5)
        self.assertGreater(d["changed_pct"], 99.0)
        self.assertFalse(d.get("identical"))

    def test_size_mismatch_resized(self):
        p1 = self.make_image("a.png", size=(100, 80))
        p2 = self.make_image("b.png", size=(50, 40))
        d = cv.diff_images(p1, p2)
        self.assertFalse(d["same_size"])

    def test_pillow_fallback_engine(self):
        p1 = self.make_image("a.png")
        p2 = self.make_image("b.png")
        orig = cv._np
        cv._np = lambda: None
        try:
            d = cv.diff_images(p1, p2)
            self.assertEqual(d["engine"], "pillow")
            self.assertEqual(d["mean_abs_diff"], 0.0)
        finally:
            cv._np = orig


class EdgesTests(CvCase):
    def test_checker_has_edges(self):
        p = self.make_image(size=(200, 200), pattern="checker")
        d = cv.edge_density(p)
        self.assertEqual(d["engine"], "cv2-canny")
        self.assertGreater(d["edge_pct"], 1.0)
        self.assertGreater(d["edge_pixels"], 0)

    def test_flat_has_no_edges(self):
        p = self.make_image(color=(128, 128, 128))
        self.assertEqual(cv.edge_density(p)["edge_pct"], 0.0)

    def test_cv2_missing_unavailable(self):
        p = self.make_image()
        orig = cv._cv2
        cv._cv2 = lambda: None
        try:
            d = cv.edge_density(p)
            self.assertIsNone(d["edge_pct"])
            self.assertEqual(d["engine"], "unavailable")
        finally:
            cv._cv2 = orig


class FaceQrSkewTests(CvCase):
    def test_blank_no_faces(self):
        p = self.make_image(size=(200, 200), color=(200, 200, 200))
        d = cv.detect_faces(p)
        self.assertEqual(d["faces"], 0)
        self.assertEqual(d["boxes"], [])

    def test_faces_engine_missing(self):
        p = self.make_image()
        orig = cv._cv2
        cv._cv2 = lambda: None
        try:
            with self.assertRaises(cv.CvError) as ctx:
                cv.detect_faces(p)
            self.assertEqual(ctx.exception.code, "engine_missing")
        finally:
            cv._cv2 = orig

    def test_blank_no_qr(self):
        p = self.make_image(size=(200, 200), color=(255, 255, 255))
        d = cv.decode_qr(p)
        self.assertFalse(d["found"])
        self.assertEqual(d["text"], "")

    def test_qr_engine_missing(self):
        p = self.make_image()
        orig = cv._cv2
        cv._cv2 = lambda: None
        try:
            with self.assertRaises(cv.CvError) as ctx:
                cv.decode_qr(p)
            self.assertEqual(ctx.exception.code, "engine_missing")
        finally:
            cv._cv2 = orig

    def test_blank_skew_zero(self):
        p = self.make_image(size=(200, 200), color=(255, 255, 255))
        d = cv.estimate_skew(p)
        self.assertEqual(d["angle"], 0.0)

    def test_deskew_straight_no_write(self):
        p = self.make_image(size=(200, 200), color=(255, 255, 255))
        d = cv.deskew_image(p)
        self.assertFalse(d["rotated"])
        self.assertIn("straight", d["note"])

    def test_skew_engine_missing(self):
        p = self.make_image()
        orig = cv._cv2
        cv._cv2 = lambda: None
        try:
            with self.assertRaises(cv.CvError) as ctx:
                cv.estimate_skew(p)
            self.assertEqual(ctx.exception.code, "engine_missing")
        finally:
            cv._cv2 = orig


class ResizeTests(CvCase):
    def test_width_only_keeps_aspect(self):
        p = self.make_image(size=(100, 80))
        d = cv.resize_image(p, width=50)
        self.assertEqual(d["to"], [50, 40])
        self.assertTrue(Path(d["out"]).exists())

    def test_height_only_keeps_aspect(self):
        p = self.make_image(size=(100, 80))
        self.assertEqual(cv.resize_image(p, height=40)["to"], [50, 40])

    def test_both_exact(self):
        p = self.make_image(size=(100, 80))
        self.assertEqual(cv.resize_image(p, width=33, height=77)["to"],
                         [33, 77])

    def test_fit_long_edge(self):
        p = self.make_image(size=(100, 80))
        self.assertEqual(cv.resize_image(p, fit=40)["to"], [40, 32])

    def test_no_args_rejected(self):
        p = self.make_image()
        with self.assertRaises(cv.CvError) as ctx:
            cv.resize_image(p)
        self.assertEqual(ctx.exception.code, "bad_args")

    def test_target_cap(self):
        p = self.make_image()
        with self.assertRaises(cv.CvError) as ctx:
            cv.resize_image(p, width=20001, height=10)
        self.assertEqual(ctx.exception.code, "too_big")

    def test_output_written_in_out_dir(self):
        p = self.make_image()
        d = cv.resize_image(p, width=20)
        self.assertEqual(Path(d["out"]).parent.resolve(),
                         self.out.resolve())

    def test_extension_preserved(self):
        p = self.make_image("photo.jpg")
        d = cv.resize_image(p, width=30)
        self.assertTrue(d["out"].casefold().endswith(".jpg"))


class ThumbTests(CvCase):
    def test_long_edge_capped(self):
        p = self.make_image(size=(400, 200))
        d = cv.thumbnail_image(p, 100)
        self.assertEqual(d["to"], [100, 50])

    def test_min_size_clamp(self):
        p = self.make_image(size=(400, 200))
        d = cv.thumbnail_image(p, 1)
        self.assertEqual(d["to"], [16, 8])

    def test_large_size_clamp(self):
        p = self.make_image(size=(100, 50))
        d = cv.thumbnail_image(p, 99999)
        self.assertEqual(d["to"], [100, 50])


class CropRotateGrayTests(CvCase):
    def test_crop_ok(self):
        p = self.make_image(size=(100, 80))
        d = cv.crop_image(p, 10, 10, 60, 50)
        self.assertEqual(d["size"], [50, 40])
        self.assertTrue(Path(d["out"]).exists())

    def test_crop_invalid_box(self):
        p = self.make_image()
        for box in ((50, 10, 50, 50), (10, 40, 60, 40)):
            with self.assertRaises(cv.CvError) as ctx:
                cv.crop_image(p, *box)
            self.assertEqual(ctx.exception.code, "bad_box")

    def test_crop_out_of_bounds(self):
        p = self.make_image(size=(100, 80))
        with self.assertRaises(cv.CvError) as ctx:
            cv.crop_image(p, 0, 0, 200, 50)
        self.assertEqual(ctx.exception.code, "bad_box")

    def test_rotate_90_swaps_dims(self):
        p = self.make_image(size=(100, 80))
        d = cv.rotate_image(p, 90)
        w, h = cv.open_image(d["out"]).size
        self.assertEqual((w, h), (80, 100))

    def test_rotate_bad_angle(self):
        p = self.make_image()
        with self.assertRaises(cv.CvError) as ctx:
            cv.rotate_image(p, "abc")
        self.assertEqual(ctx.exception.code, "bad_angle")

    def test_gray_output_mode(self):
        p = self.make_image()
        d = cv.grayscale_image(p)
        self.assertEqual(cv.open_image(d["out"]).mode, "L")
        self.assertEqual(d["mode"], "L")


class AuditTests(CvCase):
    def test_resize_writes_audit_row(self):
        p = self.make_image()
        cv.resize_image(p, width=20)
        self.assertTrue(self.audit_p.exists())
        row = json.loads(self.audit_p.read_text(
            encoding="utf-8").splitlines()[-1])
        self.assertEqual(row["tool"], "cv")
        self.assertEqual(row["status"], "ok")
        self.assertEqual(row["risk"], "local-file")

    def test_failure_not_written_as_ok(self):
        # audit sirf successful writes par likhta hai; error path audit nahi
        # karta — check karo ke koi stray row na bane
        p = self.make_image()
        cv.tool_cv(op="info", path="http://x/y.png")
        self.assertFalse(self.audit_p.exists())

    def test_check_view(self):
        out = cv.check_view()
        self.assertIn("CV LAYER", out)
        self.assertIn("local-only", out)
        self.assertIn("limits:", out)

    def test_engine_status_keys(self):
        st = cv.engine_status()
        for key in ("cv2", "numpy", "pillow", "faces", "qr", "out_dir"):
            self.assertIn(key, st)


class ToolTests(CvCase):
    def test_check_op(self):
        self.assertIn("CV LAYER", cv.tool_cv(op="check"))

    def test_info_op(self):
        p = self.make_image(size=(200, 100))
        out = cv.tool_cv(op="info", path=p)
        self.assertIn("200x100", out)
        self.assertIn("0.02 MP", out)

    def test_quality_op(self):
        p = self.make_image()
        out = cv.tool_cv(op="quality", path=p)
        self.assertIn("QUALITY", out)
        self.assertIn("blur score", out)

    def test_diff_op(self):
        p1 = self.make_image("a.png", color=(0, 0, 0))
        p2 = self.make_image("b.png", color=(255, 255, 255))
        out = cv.tool_cv(op="diff", path=p1, path2=p2)
        self.assertIn("DIFF", out)
        self.assertIn("changed pixels", out)

    def test_resize_op(self):
        p = self.make_image()
        out = cv.tool_cv(op="resize", path=p, width=40)
        self.assertIn("✅ resize", out)
        self.assertIn("40x32", out)

    def test_thumb_op(self):
        p = self.make_image()
        self.assertIn("✅ thumbnail", cv.tool_cv(op="thumb", path=p, size=32))

    def test_crop_op(self):
        p = self.make_image(size=(100, 80))
        self.assertIn("✅ crop", cv.tool_cv(op="crop", path=p,
                                           box="0,0,50,40"))

    def test_crop_op_bad_box(self):
        p = self.make_image()
        self.assertIn("bad_box", cv.tool_cv(op="crop", path=p, box="nope"))

    def test_rotate_op(self):
        p = self.make_image()
        self.assertIn("✅ rotate", cv.tool_cv(op="rotate", path=p, angle=90))

    def test_gray_op(self):
        p = self.make_image()
        self.assertIn("✅ grayscale", cv.tool_cv(op="gray", path=p))

    def test_edges_op(self):
        p = self.make_image(size=(200, 200), pattern="checker")
        out = cv.tool_cv(op="edges", path=p)
        self.assertIn("EDGES", out)
        self.assertIn("edge density", out)

    def test_faces_op_no_face(self):
        p = self.make_image(size=(200, 200), color=(200, 200, 200))
        self.assertIn("koi face", cv.tool_cv(op="faces", path=p))

    def test_qr_op_no_qr(self):
        p = self.make_image(size=(200, 200), color=(255, 255, 255))
        self.assertIn("koi QR", cv.tool_cv(op="qr", path=p))

    def test_deskew_op_straight(self):
        p = self.make_image(size=(200, 200), color=(255, 255, 255))
        self.assertIn("deskew", cv.tool_cv(op="deskew", path=p))

    def test_unknown_op_usage(self):
        self.assertIn("cv ops", cv.tool_cv(op="bogus"))

    def test_url_rejected_via_tool(self):
        out = cv.tool_cv(op="info", path="https://x/y.png")
        self.assertIn("url_rejected", out)

    def test_missing_file_via_tool(self):
        out = cv.tool_cv(op="info", path=str(Path(self.tmp.name) / "no.png"))
        self.assertIn("not_found", out)

    def test_empty_path_via_tool(self):
        self.assertIn("empty_path", cv.tool_cv(op="info", path=""))

    def test_never_raises_on_none(self):
        for op in ("info", "quality", "resize", "thumb", "crop", "rotate",
                   "gray", "edges", "faces", "qr", "deskew", "diff"):
            out = cv.tool_cv(op=op, path=None, path2=None)
            self.assertIn("❌", out, "op %s raised/leaked" % op)

    def test_never_raises_bad_types(self):
        out = cv.tool_cv(op=123, path=456, size="big")
        self.assertIsInstance(out, str)


class DispatcherTests(CvCase):
    def test_non_cv_returns_none(self):
        self.assertIsNone(cv.handle_cv_command("media check"))
        self.assertIsNone(cv.handle_cv_command("letta blocks"))

    def test_check_route(self):
        self.assertIn("CV LAYER", cv.handle_cv_command("cv"))
        self.assertIn("CV LAYER", cv.handle_cv_command("cv check"))
        self.assertIn("CV LAYER", cv.handle_cv_command("opencv status"))

    def test_info_route(self):
        p = self.make_image(size=(200, 100))
        self.assertIn("200x100", cv.handle_cv_command("cv info %s" % p))

    def test_quality_route(self):
        p = self.make_image()
        self.assertIn("QUALITY", cv.handle_cv_command("cv quality %s" % p))

    def test_diff_route_missing_arg(self):
        out = cv.handle_cv_command("cv diff only-one.png")
        self.assertIn("cv diff", out)

    def test_diff_route(self):
        p1 = self.make_image("a.png", color=(0, 0, 0))
        p2 = self.make_image("b.png", color=(255, 255, 255))
        out = cv.handle_cv_command("cv diff %s %s" % (p1, p2))
        self.assertIn("DIFF", out)

    def test_resize_route(self):
        p = self.make_image()
        out = cv.handle_cv_command("cv resize %s 40 20" % p)
        self.assertIn("40x20", out)

    def test_resize_route_missing_path(self):
        self.assertIn("cv resize", cv.handle_cv_command("cv resize"))

    def test_thumb_route(self):
        p = self.make_image()
        self.assertIn("thumbnail", cv.handle_cv_command(
            "cv thumb %s 32" % p))

    def test_crop_route(self):
        p = self.make_image(size=(100, 80))
        self.assertIn("✅ crop", cv.handle_cv_command(
            "cv crop %s 0,0,50,40" % p))

    def test_crop_route_missing_box(self):
        p = self.make_image()
        self.assertIn("l,t,r,b", cv.handle_cv_command("cv crop %s" % p))

    def test_rotate_route(self):
        p = self.make_image()
        self.assertIn("✅ rotate", cv.handle_cv_command(
            "cv rotate %s 45" % p))

    def test_rotate_route_bad_angle(self):
        p = self.make_image()
        self.assertIn("numeric", cv.handle_cv_command("cv rotate %s abc" % p))

    def test_rotate_route_missing_angle(self):
        p = self.make_image()
        self.assertIn("degrees", cv.handle_cv_command("cv rotate %s" % p))

    def test_gray_route(self):
        p = self.make_image()
        self.assertIn("grayscale", cv.handle_cv_command("cv gray %s" % p))

    def test_analysis_routes(self):
        p = self.make_image(size=(200, 200), color=(255, 255, 255))
        self.assertIn("deskew", cv.handle_cv_command("cv deskew %s" % p))
        self.assertIn("koi QR", cv.handle_cv_command("cv qr %s" % p))

    def test_unknown_sub_usage(self):
        self.assertIn("cv ops", cv.handle_cv_command("cv bogus"))


if __name__ == "__main__":
    unittest.main()
