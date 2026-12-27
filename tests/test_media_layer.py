"""Media layer tests — yt-dlp port (argv, guards, run flow, audit/history).

Deterministic + offline: RUNNER ko fake karte hain, env paths tmp mein.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import media_layer as ml


class FakeResult:
    def __init__(self, code=0, stdout="", stderr=""):
        self.returncode = code
        self.stdout = stdout
        self.stderr = stderr


class EnvCase(unittest.TestCase):
    """Har test ke liye tmp history/audit + clean media env."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore_env)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_MEDIA_HISTORY", "OKTIMAS_MEDIA_AUDIT_LOG",
            "OKTIMAS_MEDIA_DIR", "OKTIMAS_MEDIA_MAX_MB")}
        self.hist = Path(self.tmp.name) / "hist.jsonl"
        self.audit = Path(self.tmp.name) / "audit.jsonl"
        self.media_dir = str(Path(self.tmp.name) / "dl")
        os.environ["OKTIMAS_MEDIA_HISTORY"] = str(self.hist)
        os.environ["OKTIMAS_MEDIA_AUDIT_LOG"] = str(self.audit)
        os.environ["OKTIMAS_MEDIA_DIR"] = self.media_dir
        os.environ.pop("OKTIMAS_MEDIA_MAX_MB", None)

    def _restore_env(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class EngineTests(EnvCase):
    def test_ytdlp_missing_reported(self):
        with patch.object(ml, "_yt_dlp_cmd", return_value=None):
            r = ml.media_check()
        self.assertIn("missing", r)
        self.assertIn("yt-dlp", r)

    def test_ffmpeg_status_shown(self):
        with patch.object(ml, "_yt_dlp_cmd", return_value=["yt-dlp"]), \
             patch.object(ml, "_ffmpeg_ok", return_value=False):
            r = ml.media_check()
        self.assertIn("ffmpeg", r)
        self.assertIn("missing", r)

    def test_download_dir_in_status(self):
        os.environ.pop("OKTIMAS_MEDIA_DIR", None)
        with patch.object(ml, "_yt_dlp_cmd", return_value=["yt-dlp"]), \
             patch.object(ml, "_ffmpeg_ok", return_value=True):
            r = ml.media_check()
        self.assertIn("OKTIMAS_media", r)
        self.assertIn("max", r)
        self.assertIn("history", r)


class ValidationTests(EnvCase):
    def test_invalid_url_rejected(self):
        with patch.object(ml, "_yt_dlp_cmd", return_value=["yt-dlp"]):
            self.assertIn("❌", ml.media_info("notaurl"))
            self.assertIn("❌", ml.media_download("ftp://x"))

    def test_engine_missing_blocks_all(self):
        with patch.object(ml, "_yt_dlp_cmd", return_value=None):
            self.assertIn("yt-dlp", ml.media_info("https://x.com"))
            self.assertIn("yt-dlp", ml.media_download("https://x.com"))

    def test_audio_requires_ffmpeg(self):
        with patch.object(ml, "_yt_dlp_cmd", return_value=["yt-dlp"]), \
             patch.object(ml, "_ffmpeg_ok", return_value=False):
            r = ml.media_download("https://x.com/v", "audio")
        self.assertIn("ffmpeg", r)

    def test_localhost_blocked(self):
        self.assertIn("localhost", ml.validate_url("http://localhost:8080/a"))
        self.assertIn("localhost", ml.validate_url("https://x.localhost/a"))

    def test_private_ip_blocked(self):
        for u in ("http://127.0.0.1/a", "http://10.1.2.3/a",
                  "http://192.168.1.5/a", "http://169.254.169.254/meta",
                  "http://172.16.0.9/a", "http://[::1]/a"):
            self.assertIsNotNone(ml.validate_url(u), u)

    def test_public_ip_allowed(self):
        self.assertIsNone(ml.validate_url("https://93.184.216.34/x"))

    def test_scheme_guard(self):
        for u in ("javascript:alert(1)", "file:///c:/x.mp4", "ftp://a/b",
                  "data:text/plain,hi"):
            self.assertIsNotNone(ml.validate_url(u), u)

    def test_empty_and_overlong_url(self):
        self.assertIsNotNone(ml.validate_url(""))
        self.assertIsNotNone(ml.validate_url("https://a.com/" + "x" * 3000))

    def test_sanitize_basic(self):
        out = ml.sanitize_filename('report<>:"|?*.mp4')
        for bad in '<>:"|?*':
            self.assertNotIn(bad, out)
        self.assertTrue(out.startswith("report"))
        self.assertTrue(out.endswith(".mp4"))
        self.assertEqual(ml.sanitize_filename("  spaced   name  "),
                         "spaced name")

    def test_sanitize_reserved_and_paths(self):
        self.assertEqual(ml.sanitize_filename("CON"), "_CON")
        self.assertEqual(ml.sanitize_filename("C:\\tmp\\evil.mp4"),
                         "evil.mp4")
        self.assertEqual(ml.sanitize_filename("..."), "media")

    def test_sanitize_caps_length(self):
        self.assertLessEqual(len(ml.sanitize_filename("x" * 500, maxlen=20)),
                             20)


class BuildArgsTests(EnvCase):
    def test_defaults_single_item(self):
        args = ml.build_args("https://x.com/v")
        self.assertIn("--no-playlist", args)
        self.assertIn("--windows-filenames", args)
        self.assertIn("--max-filesize", args)
        self.assertEqual(args[-1], "https://x.com/v")
        self.assertIn("2048M", args)

    def test_playlist_opt_in(self):
        self.assertNotIn("--no-playlist", ml.build_args("https://x.com/v",
                                                        playlist=True))

    def test_subs_flag(self):
        args = ml.build_args("https://x.com/v", subs=True)
        for flag in ("--write-subs", "--write-auto-subs", "--convert-subs"):
            self.assertIn(flag, args)
        self.assertIn("srt", args)

    def test_thumb_flag(self):
        args = ml.build_args("https://x.com/v", thumb=True)
        self.assertIn("--write-thumbnail", args)
        self.assertIn("jpg", args)

    def test_audio_mode_args(self):
        args = ml.build_args("https://x.com/v", mode="audio")
        self.assertIn("-x", args)
        self.assertIn("mp3", args)
        self.assertNotIn("-f", args)

    def test_quality_ladder(self):
        self.assertIn("height<=720", ml.quality_selector("720"))
        self.assertIn("height<=360", ml.quality_selector("360"))
        self.assertEqual(ml.quality_selector("bogus"),
                         ml.QUALITY_MAP["best"])

    def test_output_template_uses_dir(self):
        args = ml.build_args("https://x.com/v")
        tpl = args[args.index("-o") + 1]
        self.assertTrue(tpl.endswith("%(title).80s.%(ext)s"))
        self.assertIn("dl", tpl)

    def test_env_max_mb_respected(self):
        os.environ["OKTIMAS_MEDIA_MAX_MB"] = "10"
        args = ml.build_args("https://x.com/v")
        self.assertIn("10M", args)


class RunFlowTests(EnvCase):
    def _run_download(self, result, **kw):
        with patch.object(ml, "_yt_dlp_cmd", return_value=["yt-dlp"]), \
             patch.object(ml, "_ffmpeg_ok", return_value=True), \
             patch.object(ml, "RUNNER", return_value=result) as runner:
            out = ml.media_download("https://x.com/v", **kw)
        return out, runner

    def test_success_parses_destination(self):
        out, runner = self._run_download(
            FakeResult(stdout="[download] Destination: C:\\dl\\clip.mp4\n"))
        self.assertIn("✅", out)
        self.assertIn("clip.mp4", out)
        self.assertEqual(runner.call_count, 1)

    def test_already_downloaded_reported(self):
        out, _ = self._run_download(FakeResult(
            stdout="[download] C:\\dl\\clip.mp4 has already been downloaded\n"))
        self.assertIn("✅", out)
        self.assertIn("pehle se mojood", out)

    def test_failure_returns_stderr(self):
        out, _ = self._run_download(FakeResult(code=1, stderr="ERROR: 404"))
        self.assertIn("❌", out)
        self.assertIn("404", out)

    def test_size_cap_message(self):
        out, _ = self._run_download(FakeResult(
            code=1, stderr="ERROR: File is larger than max-filesize"))
        self.assertIn("size cap", out)
        self.assertIn("OKTIMAS_MEDIA_MAX_MB", out)

    def test_timeout_message(self):
        with patch.object(ml, "_yt_dlp_cmd", return_value=["yt-dlp"]), \
             patch.object(ml, "_ffmpeg_ok", return_value=True), \
             patch.object(ml, "RUNNER",
                          side_effect=subprocess.TimeoutExpired("yt-dlp", 1)):
            out = ml.media_download("https://x.com/v")
        self.assertIn("⏰", out)

    def test_missing_binary_message(self):
        with patch.object(ml, "_yt_dlp_cmd", return_value=["yt-dlp"]), \
             patch.object(ml, "_ffmpeg_ok", return_value=True), \
             patch.object(ml, "RUNNER",
                          side_effect=FileNotFoundError("nope")):
            out = ml.media_download("https://x.com/v")
        self.assertIn("executable nahi mila", out)

    def test_dry_run_does_not_execute(self):
        with patch.object(ml, "_yt_dlp_cmd", return_value=["yt-dlp"]), \
             patch.object(ml, "_ffmpeg_ok", return_value=True), \
             patch.object(ml, "RUNNER") as runner:
            out = ml.media_download("https://x.com/v", dry_run=True)
        self.assertIn("DRY-RUN", out)
        self.assertIn("yt-dlp", out)
        runner.assert_not_called()

    def test_dry_run_works_without_engine(self):
        with patch.object(ml, "_yt_dlp_cmd", return_value=None), \
             patch.object(ml, "RUNNER") as runner:
            out = ml.media_download("https://x.com/v", dry_run=True)
        self.assertIn("DRY-RUN", out)
        self.assertIn("installed nahi", out)
        runner.assert_not_called()

    def test_ssrf_guard_runs_before_engine_check(self):
        with patch.object(ml, "_yt_dlp_cmd", return_value=None):
            out = ml.media_download("http://127.0.0.1/x")
        self.assertIn("SSRF", out)

    def test_history_row_written(self):
        self._run_download(FakeResult(
            stdout="[download] Destination: C:\\dl\\a.mp4\n"), quality="720")
        rows = [json.loads(x) for x in
                self.hist.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["status"], "success")
        self.assertEqual(rows[0]["quality"], "720")
        self.assertIn("a.mp4", rows[0]["path"])

    def test_history_row_on_failure(self):
        self._run_download(FakeResult(code=1, stderr="boom"))
        rows = [json.loads(x) for x in
                self.hist.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(rows[0]["status"], "error")

    def test_audit_row_written(self):
        self._run_download(FakeResult(
            stdout="[download] Destination: C:\\dl\\b.mp4\n"))
        self.assertTrue(self.audit.exists())
        last = json.loads(self.audit.read_text(
            encoding="utf-8").splitlines()[-1])
        self.assertEqual(last["tool"], "media")
        self.assertEqual(last["status"], "success")

    def test_audit_failure_is_isolated(self):
        with patch.object(ml, "_yt_dlp_cmd", return_value=["yt-dlp"]), \
             patch.object(ml, "_ffmpeg_ok", return_value=True), \
             patch("brain.super_guard.AuditLog",
                   side_effect=RuntimeError("audit down")), \
             patch.object(ml, "RUNNER", return_value=FakeResult(
                 stdout="[download] Destination: C:\\dl\\c.mp4\n")):
            out = ml.media_download("https://x.com/v")
        self.assertIn("✅", out)


class InfoFormatsTests(EnvCase):
    PAYLOAD = {
        "title": "Demo Clip",
        "uploader": "Tester",
        "duration": 125,
        "view_count": 1234,
        "formats": [
            {"format_id": "137", "ext": "mp4", "width": 1920,
             "height": 1080, "fps": 30, "vcodec": "avc1",
             "filesize": 10485760},
            {"format_id": "18", "ext": "mp4", "width": 640, "height": 360,
             "fps": 30, "vcodec": "avc1", "filesize_approx": 2097152},
        ],
    }

    def _dump(self, payload=None, stdout=None):
        return FakeResult(stdout=stdout if stdout is not None
                          else json.dumps(payload or self.PAYLOAD))

    def test_info_fields(self):
        with patch.object(ml, "_yt_dlp_cmd", return_value=["yt-dlp"]), \
             patch.object(ml, "RUNNER", return_value=self._dump()):
            out = ml.media_info("https://x.com/v")
        self.assertIn("Demo Clip", out)
        self.assertIn("Tester", out)
        self.assertIn("2m 5s", out)
        self.assertIn("1,234", out)

    def test_formats_table_sorted(self):
        with patch.object(ml, "_yt_dlp_cmd", return_value=["yt-dlp"]), \
             patch.object(ml, "RUNNER", return_value=self._dump()):
            out = ml.media_formats("https://x.com/v")
        self.assertIn("FORMATS", out)
        self.assertLess(out.index("137"), out.index("18"))
        self.assertIn("10.0MB", out)

    def test_dump_json_failure(self):
        with patch.object(ml, "_yt_dlp_cmd", return_value=["yt-dlp"]), \
             patch.object(ml, "RUNNER", return_value=FakeResult(
                 code=1, stderr="ERROR: private video")):
            out = ml.media_info("https://x.com/v")
        self.assertIn("❌", out)
        self.assertIn("private video", out)

    def test_dump_json_bad_payload(self):
        with patch.object(ml, "_yt_dlp_cmd", return_value=["yt-dlp"]), \
             patch.object(ml, "RUNNER", return_value=FakeResult(
                 stdout="not json")):
            out = ml.media_formats("https://x.com/v")
        self.assertIn("parse", out)

    def test_dump_json_uses_flags(self):
        with patch.object(ml, "_yt_dlp_cmd", return_value=["yt-dlp"]), \
             patch.object(ml, "RUNNER", return_value=self._dump()) as runner:
            ml.media_info("https://x.com/v")
        argv = runner.call_args[0][0]
        self.assertIn("--dump-json", argv)
        self.assertIn("--no-playlist", argv)


class HistoryTests(EnvCase):
    def test_empty_history(self):
        self.assertIn("khaali", ml.media_history())

    def test_history_lists_latest(self):
        with self.hist.open("w", encoding="utf-8") as fh:
            for i in range(3):
                fh.write(json.dumps({"ts": "t%d" % i,
                                     "status": "success",
                                     "mode": "video", "quality": "best",
                                     "title": "t%d" % i}) + "\n")
        out = ml.media_history(2)
        self.assertIn("t2", out)
        self.assertNotIn("t0", out)


class DispatcherTests(EnvCase):
    def test_non_media_returns_none(self):
        self.assertIsNone(ml.handle_media_command("aos hire z"))

    def test_unknown_subcommand(self):
        r = ml.handle_media_command("media bogus")
        self.assertIn("media commands", r)

    def test_check_route(self):
        with patch.object(ml, "_yt_dlp_cmd", return_value=["yt-dlp"]), \
             patch.object(ml, "_ffmpeg_ok", return_value=True):
            r = ml.handle_media_command("media check")
        self.assertIn("MEDIA TOOLKIT", r)

    def test_quality_passed_through(self):
        captured = {}

        def fake_download(url, mode, quality):
            captured["q"] = quality
            return "ok"

        with patch.object(ml, "media_download", side_effect=fake_download):
            ml.handle_media_command("media video https://x.com 720")
        self.assertEqual(captured["q"], "720")

    def test_playlist_route(self):
        captured = {}

        def fake_download(url, mode="video", quality="best", **kw):
            captured.update(kw)
            return "ok"

        with patch.object(ml, "media_download", side_effect=fake_download):
            ml.handle_media_command("media playlist https://x.com 480")
        self.assertTrue(captured.get("playlist"))

    def test_subs_and_thumb_routes(self):
        captured = []

        def fake_download(url, mode="video", quality="best", **kw):
            captured.append(kw)
            return "ok"

        with patch.object(ml, "media_download", side_effect=fake_download):
            ml.handle_media_command("media subs https://x.com/v")
            ml.handle_media_command("media thumb https://x.com/v")
        self.assertTrue(captured[0].get("subs"))
        self.assertTrue(captured[1].get("thumb"))

    def test_history_route(self):
        self.assertIn("history", ml.handle_media_command("media history 5"))


class ToolTests(EnvCase):
    def test_tool_check(self):
        with patch.object(ml, "_yt_dlp_cmd", return_value=["yt-dlp"]), \
             patch.object(ml, "_ffmpeg_ok", return_value=True):
            self.assertIn("MEDIA TOOLKIT", ml.tool_media(op="check"))

    def test_tool_unknown_op(self):
        self.assertIn("media commands", ml.tool_media(op="nope"))

    def test_tool_dry_run_download(self):
        with patch.object(ml, "_yt_dlp_cmd", return_value=["yt-dlp"]), \
             patch.object(ml, "_ffmpeg_ok", return_value=True), \
             patch.object(ml, "RUNNER") as runner:
            out = ml.tool_media(op="download", url="https://x.com/v",
                                dry_run=True)
        self.assertIn("DRY-RUN", out)
        runner.assert_not_called()

    def test_tool_audio_op(self):
        with patch.object(ml, "_yt_dlp_cmd", return_value=["yt-dlp"]), \
             patch.object(ml, "_ffmpeg_ok", return_value=True), \
             patch.object(ml, "RUNNER", return_value=FakeResult(
                 stdout="[download] Destination: C:\\dl\\s.mp3\n")):
            out = ml.tool_media(op="audio", url="https://x.com/v")
        self.assertIn("(audio", out)

    def test_tool_never_raises(self):
        with patch.object(ml, "media_check", side_effect=RuntimeError("boom")):
            out = ml.tool_media(op="check")
        self.assertIn("❌", out)


if __name__ == "__main__":
    unittest.main()
