import asyncio
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import ask_previews
from brain import user_question
from brain.subagent_tracker import SubagentTracker, redact


class _Writer:
    def __init__(self):
        self.messages = []

    def write(self, message):
        self.messages.append(message)


class TestPreviewSanitizer(unittest.TestCase):

    def test_strips_scripts_and_styles(self):
        clean = ask_previews.sanitize_preview(
            '<script>alert("x")</script><style>body{}</style>'
            '<div class="swatch" style="background:#123456">Navy</div>'
        )
        self.assertNotIn("script", clean.casefold())
        self.assertNotIn("alert", clean.casefold())
        self.assertNotIn("<style", clean.casefold())
        self.assertIn("background: #123456", clean)
        self.assertIn("Navy", clean)

    def test_blocks_dangerous_html(self):
        for fragment in (
            '<iframe src="https://evil.example"></iframe>',
            '<object data="x"></object>',
            '<embed src="x">',
            '<img src="https://tracker.example/pixel.png">',
            '<div onclick="steal()">x</div>',
            '<a href="javascript:alert(1)">x</a>',
            '<div style="background-image:url(https://evil.example/a.png)">x</div>',
            '<div style="position:fixed;top:0">x</div>',
        ):
            clean = ask_previews.sanitize_preview(fragment)
            lowered = clean.casefold()
            self.assertNotIn("evil.example", lowered, fragment)
            self.assertNotIn("javascript:", lowered, fragment)
            self.assertNotIn("onclick", lowered, fragment)
            self.assertNotIn("position: fixed", lowered, fragment)
            self.assertNotIn("<iframe", lowered, fragment)

    def test_plain_text_and_entities(self):
        self.assertEqual(
            ask_previews.sanitize_preview("  Deep navy #001122  ").strip(),
            "Deep navy #001122",
        )
        clean = ask_previews.sanitize_preview("<b>5 &lt; 6</b>")
        self.assertIn("5 &lt; 6", clean)

    def test_unclosed_tags_are_closed(self):
        clean = ask_previews.sanitize_preview("<div><span>hi")
        self.assertTrue(clean.endswith("</span></div>"))

    def test_empty_or_garbage(self):
        self.assertEqual(ask_previews.sanitize_preview(""), "")
        self.assertEqual(ask_previews.sanitize_preview(None), "")
        self.assertEqual(ask_previews.sanitize_preview("<script>x</script>"), "")


class TestQuestionOptions(unittest.TestCase):

    def test_normalize_options_with_preview(self):
        options = ask_previews.normalize_options([
            {"label": "Navy", "description": "Corporate", "preview": '<div style="background:#001f3f">Navy</div>'},
            {"label": "Slate", "description": "Calm"},
        ])
        self.assertEqual(len(options), 2)
        self.assertIn("preview", options[0])
        self.assertIn("#001f3f", options[0]["preview"])
        self.assertNotIn("preview", options[1])

    def test_normalize_options_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            ask_previews.normalize_options(["only one"])
        with self.assertRaises(ValueError):
            ask_previews.normalize_options(["Same", "same"])
        with self.assertRaises(ValueError):
            ask_previews.normalize_options(["x" * 101, "B"])
        with self.assertRaises(ValueError):
            ask_previews.normalize_options(["A", 42])

    def test_payload_flags_previews(self):
        payload = ask_previews.question_payload(
            "Which palette?",
            [{"label": "Navy", "preview": "<div>N</div>"}, {"label": "Slate"}],
        )
        self.assertTrue(payload["has_previews"])
        self.assertEqual(payload["question"], "Which palette?")

    def test_ask_user_question_passes_safe_preview(self):
        captured = {}

        def handler(question, options):
            captured["options"] = options
            return "Navy"

        with user_question.request_handler(handler):
            answer = user_question.ask_user_question(
                "Which palette?",
                [
                    {"label": "Navy", "preview": "<script>x</script><div>Navy</div>"},
                    {"label": "Slate", "description": "Calm"},
                ],
            )
        self.assertEqual(answer, "Navy")
        self.assertIn("preview", captured["options"][0])
        self.assertNotIn("script", captured["options"][0]["preview"].casefold())
        self.assertNotIn("preview", captured["options"][1])


class TestSubagentTracker(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.writer = _Writer()

    def tearDown(self):
        self.tmp.cleanup()

    def test_spawn_calls_summary(self):
        tracker = SubagentTracker(
            transcript_writer=self.writer, session_dir=self.dir
        )
        try:
            agent_id = tracker.register_subagent_spawn(
                "task-1", "researcher", "Quantum hardware", "Research qubits"
            )
            self.assertEqual(agent_id, "RESEARCHER-1")
            tracker.set_current_context("task-1")
            tracker.record_tool_start(
                "tool-1", "web_search",
                {"query": "qubits", "api_key": "super-secret-key-123456"},
            )
            tracker.record_tool_end("tool-1", {"hits": 3})
            report = tracker.summary()
        finally:
            tracker.close()

        self.assertEqual(report["totals"], {"sessions": 1, "calls": 1, "errors": 0})
        self.assertEqual(report["sessions"][0]["id"], "RESEARCHER-1")
        self.assertIn("RESEARCHER-1", " ".join(self.writer.messages))

        lines = [
            json.loads(line)
            for line in (self.dir / "tool_calls.jsonl").read_text(encoding="utf-8").splitlines()
        ]
        events = [line["event"] for line in lines]
        self.assertEqual(events, ["subagent_spawn", "tool_call_start", "tool_call_complete"])
        self.assertNotIn("super-secret-key-123456", json.dumps(lines))
        self.assertIn("***", json.dumps(lines))

    def test_error_capture(self):
        tracker = SubagentTracker(session_dir=self.dir)
        try:
            tracker.register_subagent_spawn("task-2", "data-analyst", "Charts", "Make charts")
            tracker.set_current_context("task-2")
            tracker.record_tool_start("tool-2", "bash", {"command": "python x.py"})
            record = tracker.record_tool_end("tool-2", None, "exit code 1")
            report = tracker.summary()
        finally:
            tracker.close()
        self.assertEqual(record.error, "exit code 1")
        self.assertEqual(report["totals"]["errors"], 1)

    def test_hooks_are_async_safe(self):
        tracker = SubagentTracker(session_dir=self.dir)
        try:
            asyncio.run(tracker.pre_tool_use_hook(
                {"tool_name": "read", "tool_input": {"file_path": "a.txt"}},
                "tool-3",
            ))
            asyncio.run(tracker.post_tool_use_hook(
                {"tool_response": {"error": "boom"}}, "tool-3"
            ))
            record = tracker.tool_call_records["tool-3"]
        finally:
            tracker.close()
        self.assertEqual(record.tool_name, "read")
        self.assertEqual(record.error, "boom")

    def test_log_is_append_only_across_sessions(self):
        first = SubagentTracker(session_dir=self.dir)
        first.register_subagent_spawn("a", "researcher", "one", "p")
        first.close()
        second = SubagentTracker(session_dir=self.dir)
        second.register_subagent_spawn("b", "researcher", "two", "p")
        second.close()
        lines = (self.dir / "tool_calls.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 2)


class TestRedact(unittest.TestCase):

    def test_masks_common_secrets(self):
        payload = {
            "api_key": "abcdef1234567890",
            "token": "tok_live_abcdefghijkl",
            "headers": "Authorization: Bearer abcdefghijklmnop",
            "note": "key sk-abcdefghijklmnopqrstuv",
        }
        cleaned = json.dumps(redact(payload))
        self.assertNotIn("abcdef1234567890", cleaned)
        self.assertNotIn("tok_live_abcdefghijkl", cleaned)
        self.assertNotIn("abcdefghijklmnop", cleaned)
        self.assertNotIn("sk-abcdefghijklmnopqrstuv", cleaned)

    def test_handles_non_strings(self):
        self.assertEqual(redact(5), 5)
        self.assertEqual(redact([1, "safe"]), [1, "safe"])
        self.assertIsNone(redact(None))


if __name__ == "__main__":
    unittest.main(verbosity=2)
