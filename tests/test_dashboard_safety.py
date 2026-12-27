import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import unittest
import threading
import time
import json
import os
from contextlib import nullcontext
import tempfile
import urllib.request
from types import SimpleNamespace
from unittest.mock import Mock, patch
from http.server import ThreadingHTTPServer

from brain.approval_system import ApprovalSystem
from brain.approval_system import approval_system
from brain.web_dashboard import (
    _Handler,
    _api_pending_approval,
    _api_pending_questions,
    _request_dashboard_approval,
    _request_dashboard_question,
    _resolve_dashboard_approval,
    _resolve_dashboard_question,
)


class DashboardRequestSafetyTests(unittest.TestCase):
    def _handler(self, host, origin=None):
        handler = _Handler.__new__(_Handler)
        headers = {"Host": host}
        if origin is not None:
            headers["Origin"] = origin
        handler.headers = headers
        handler.server = SimpleNamespace(server_port=8766)
        return handler

    def test_local_same_origin_request_is_allowed(self):
        handler = self._handler(
            "localhost:8766", "http://localhost:8766"
        )
        self.assertTrue(handler._is_local_request())

    def test_non_local_host_is_rejected(self):
        handler = self._handler("192.168.1.20:8766")
        self.assertFalse(handler._is_local_request())

    def test_cross_origin_local_request_is_rejected(self):
        handler = self._handler(
            "127.0.0.1:8766", "http://attacker.example"
        )
        self.assertFalse(handler._is_local_request())

    def test_host_must_target_dashboard_port(self):
        handler = self._handler("localhost:1234")
        self.assertFalse(handler._is_local_request())


class DashboardApprovalWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNone(_api_pending_approval()["pending"])

    def _start_request(self, results):
        thread = threading.Thread(
            target=lambda: results.append(
                _request_dashboard_approval("file_create", "create file", {"path": "x"})
            )
        )
        thread.start()
        deadline = time.time() + 2
        while _api_pending_approval()["pending"] is None and time.time() < deadline:
            time.sleep(0.01)
        self.assertIsNotNone(_api_pending_approval()["pending"])
        return thread, _api_pending_approval()["pending"]

    def test_browser_can_approve_a_pending_action(self):
        results = []
        thread, request = self._start_request(results)

        self.assertTrue(_resolve_dashboard_approval(request["id"], True))
        thread.join(timeout=2)

        self.assertFalse(thread.is_alive())
        self.assertEqual(results, [True])
        self.assertIsNone(_api_pending_approval()["pending"])

    def test_unknown_or_expired_request_cannot_be_approved(self):
        self.assertFalse(_resolve_dashboard_approval("not-a-token", True))

    def test_only_one_dashboard_approval_can_be_pending(self):
        results = []
        thread, request = self._start_request(results)
        with self.assertRaisesRegex(RuntimeError, "already pending"):
            _request_dashboard_approval("file_create", "second", {})

        self.assertTrue(_resolve_dashboard_approval(request["id"], False))
        thread.join(timeout=2)
        self.assertEqual(results, [False])

    def test_approval_system_uses_dashboard_requester_without_console_input(self):
        approvals = ApprovalSystem()
        requester = Mock(return_value=True)
        with approvals.request_handler(requester):
            with patch("builtins.input", side_effect=AssertionError("console prompt")):
                with patch.object(approvals, "_save_log", return_value=True):
                    result = approvals.ask("file_create", "create file", {"path": "x"})

        self.assertEqual(result, (True, "haan"))
        requester.assert_called_once_with("file_create", "create file", {"path": "x"})


class DashboardQuestionWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.assertEqual(_api_pending_questions("session-a")["pending"], [])

    def test_browser_can_select_a_safe_choice_card(self):
        results = []
        options = [
            {"label": "Compact", "description": "Shorter report"},
            {"label": "Detailed", "description": "More context"},
        ]
        thread = threading.Thread(
            target=lambda: results.append(
                _request_dashboard_question("Which report format?", options, "session-a")
            )
        )
        thread.start()
        deadline = time.time() + 2
        pending = []
        while not pending and time.time() < deadline:
            pending = _api_pending_questions("session-a")["pending"]
            if not pending:
                time.sleep(0.01)

        self.assertEqual(pending[0]["question"], "Which report format?")
        self.assertEqual(pending[0]["options"], options)
        self.assertEqual(_api_pending_questions("session-b")["pending"], [])
        self.assertFalse(_resolve_dashboard_question(pending[0]["id"], 1, "session-b"))
        self.assertFalse(_resolve_dashboard_question(pending[0]["id"], 8, "session-a"))
        self.assertTrue(_resolve_dashboard_question(pending[0]["id"], 1, "session-a"))
        thread.join(timeout=2)

        self.assertFalse(thread.is_alive())
        self.assertEqual(results, ["Detailed"])
        self.assertEqual(_api_pending_questions("session-a")["pending"], [])

    def test_question_resolution_rejects_unknown_id(self):
        self.assertFalse(_resolve_dashboard_question("missing", 0, "session-a"))

    def test_user_can_submit_bounded_custom_answer(self):
        results = []
        thread = threading.Thread(
            target=lambda: results.append(_request_dashboard_question(
                "What should the title be?",
                [{"label": "Short"}, {"label": "Detailed"}],
                "session-a",
            ))
        )
        thread.start()
        deadline = time.time() + 2
        pending = []
        while not pending and time.time() < deadline:
            pending = _api_pending_questions("session-a")["pending"]
            if not pending:
                time.sleep(0.01)

        question_id = pending[0]["id"]
        self.assertFalse(_resolve_dashboard_question(
            question_id, session_id="session-b", answer="My own title"
        ))
        self.assertFalse(_resolve_dashboard_question(
            question_id, session_id="session-a", answer="x" * 1001
        ))
        self.assertTrue(_resolve_dashboard_question(
            question_id, session_id="session-a", answer="  My own title  "
        ))
        thread.join(timeout=2)
        self.assertFalse(thread.is_alive())
        self.assertEqual(results, ["My own title"])


class DashboardApprovalHttpTests(unittest.TestCase):
    def test_question_http_api_accepts_bounded_custom_answer(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        server_thread = threading.Thread(target=server.serve_forever, daemon=True)
        server_thread.start()
        base_url = f"http://127.0.0.1:{server.server_port}"
        results = []
        question_thread = threading.Thread(
            target=lambda: results.append(_request_dashboard_question(
                "What should the project be called?",
                [{"label": "A"}, {"label": "B"}],
                "test-session-id",
            ))
        )
        question_thread.start()
        try:
            deadline = time.time() + 2
            pending = []
            while not pending and time.time() < deadline:
                request = urllib.request.Request(
                    base_url + "/api/questions?session_id=test-session-id",
                    headers={"Host": f"127.0.0.1:{server.server_port}"},
                )
                with urllib.request.urlopen(request, timeout=2) as response:
                    pending = json.loads(response.read())["pending"]
                if not pending:
                    time.sleep(0.01)

            self.assertEqual(len(pending), 1)
            bad_request = urllib.request.Request(
                base_url + "/api/questions/resolve",
                data=json.dumps({
                    "id": pending[0]["id"], "session_id": "test-session-id",
                    "answer": "x" * 1001,
                }).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with self.assertRaises(urllib.error.HTTPError) as error:
                urllib.request.urlopen(bad_request, timeout=2)
            self.assertEqual(error.exception.code, 400)
            error.exception.close()

            answer_request = urllib.request.Request(
                base_url + "/api/questions/resolve",
                data=json.dumps({
                    "id": pending[0]["id"], "session_id": "test-session-id",
                    "answer": "  My project name  ",
                }).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(answer_request, timeout=2) as response:
                self.assertTrue(json.loads(response.read())["ok"])
            question_thread.join(timeout=2)
            self.assertFalse(question_thread.is_alive())
            self.assertEqual(results, ["My project name"])
        finally:
            question_thread.join(timeout=2)
            server.shutdown()
            server.server_close()
            server_thread.join(timeout=2)

    def test_quick_actions_http_api_persists_add_list_and_remove(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        server_thread = threading.Thread(target=server.serve_forever, daemon=True)
        server_thread.start()
        base_url = f"http://127.0.0.1:{server.server_port}"

        def post_action(payload):
            request = urllib.request.Request(
                base_url + "/api/quick-actions",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            return urllib.request.urlopen(request, timeout=2)

        try:
            with tempfile.TemporaryDirectory() as directory:
                with patch(
                    "tools.dashboard_quick_actions._ACTIONS_FILE",
                    os.path.join(directory, "quick_actions.json"),
                ):
                    with urllib.request.urlopen(
                        base_url + "/api/quick-actions", timeout=2
                    ) as response:
                        self.assertEqual(json.loads(response.read())["actions"], [])
                    with post_action({
                        "action": "add", "label": "Daily status",
                        "command": "backend status",
                    }) as response:
                        created = json.loads(response.read())
                    action_id = created["action"]["id"]
                    with urllib.request.urlopen(
                        base_url + "/api/quick-actions", timeout=2
                    ) as response:
                        actions = json.loads(response.read())["actions"]
                    self.assertEqual(actions[0]["id"], action_id)

                    with post_action({
                        "action": "remove", "id": action_id,
                    }) as response:
                        self.assertTrue(json.loads(response.read())["ok"])
                    with urllib.request.urlopen(
                        base_url + "/api/quick-actions", timeout=2
                    ) as response:
                        self.assertEqual(json.loads(response.read())["actions"], [])
        finally:
            server.shutdown()
            server.server_close()
            server_thread.join(timeout=2)

    def test_streaming_chat_sends_only_answer_chunks_and_completion(self):
        class FakeBrain:
            def process(self, message, on_chunk=None):
                self.asserted = message
                on_chunk("Hello ")
                on_chunk("<world>")
                return "Hello <world>"

        server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        server_thread = threading.Thread(target=server.serve_forever, daemon=True)
        server_thread.start()
        request = urllib.request.Request(
            f"http://127.0.0.1:{server.server_port}/chat/stream",
            data=json.dumps({
                "message": "Say hello",
                "session_id": "test-session-id",
            }).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with (
                patch("brain.web_dashboard._get_brain", return_value=FakeBrain()),
                patch(
                    "brain.conversation_memory.conversation_memory.get_dashboard_session",
                    return_value={"id": "test-session-id", "messages": []},
                ),
                patch(
                    "brain.conversation_memory.conversation_memory.dashboard_session",
                    return_value=nullcontext(),
                ),
            ):
                with urllib.request.urlopen(request, timeout=3) as response:
                    self.assertEqual(response.headers.get_content_type(), "text/event-stream")
                    body = response.read().decode("utf-8")

            self.assertLess(body.index('"text": "Hello "'), body.index('"text": "<world>"'))
            self.assertIn('event: done', body)
            self.assertIn('"reply": "Hello <world>"', body)
            self.assertNotIn('"plan"', body)
            self.assertIn('Transfer-Encoding: chunked', response.headers.as_string())
        finally:
            server.shutdown()
            server.server_close()
            server_thread.join(timeout=2)

    def test_user_task_board_http_api_lists_adds_and_updates_tasks(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        server_thread = threading.Thread(target=server.serve_forever, daemon=True)
        server_thread.start()
        base_url = f"http://127.0.0.1:{server.server_port}"

        def post_task(payload):
            request = urllib.request.Request(
                base_url + "/api/user-tasks",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            return urllib.request.urlopen(request, timeout=2)

        try:
            with tempfile.TemporaryDirectory() as directory:
                with patch(
                    "tools.task_board._TASKS_FILE",
                    os.path.join(directory, "tasks.json"),
                ):
                    with urllib.request.urlopen(
                        base_url + "/api/user-tasks", timeout=2
                    ) as response:
                        self.assertEqual(json.loads(response.read())["tasks"], [])

                    with post_task({
                        "action": "add",
                        "title": "Prepare demo",
                        "description": "Review slides",
                        "priority": "high",
                        "due_date": "2026-12-01",
                    }) as response:
                        created = json.loads(response.read())
                    task_id = created["task"]["id"]
                    self.assertEqual(created["task"]["title"], "Prepare demo")

                    with post_task({
                        "action": "update", "id": task_id, "status": "done",
                    }) as response:
                        updated = json.loads(response.read())
                    self.assertEqual(updated["task"]["status"], "done")

                    with urllib.request.urlopen(
                        base_url + "/api/user-tasks", timeout=2
                    ) as response:
                        tasks = json.loads(response.read())["tasks"]
                    self.assertEqual(tasks[0]["status"], "done")

                    with self.assertRaises(urllib.error.HTTPError) as error:
                        post_task({
                            "action": "update", "id": task_id, "status": "delete",
                        })
                    self.assertEqual(error.exception.code, 400)
                    error.exception.close()
        finally:
            server.shutdown()
            server.server_close()
            server_thread.join(timeout=2)

    def test_streaming_chat_reports_processing_errors_as_sse_events(self):
        class FakeBrain:
            def process(self, message, on_chunk=None):
                raise ValueError("processing failed")

        server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        server_thread = threading.Thread(target=server.serve_forever, daemon=True)
        server_thread.start()
        request = urllib.request.Request(
            f"http://127.0.0.1:{server.server_port}/chat/stream",
            data=json.dumps({
                "message": "Say hello",
                "session_id": "test-session-id",
            }).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with (
                patch("brain.web_dashboard._get_brain", return_value=FakeBrain()),
                patch(
                    "brain.conversation_memory.conversation_memory.get_dashboard_session",
                    return_value={"id": "test-session-id", "messages": []},
                ),
                patch(
                    "brain.conversation_memory.conversation_memory.dashboard_session",
                    return_value=nullcontext(),
                ),
            ):
                with urllib.request.urlopen(request, timeout=3) as response:
                    body = response.read().decode("utf-8")
            self.assertIn("event: error", body)
            self.assertIn("processing failed", body)
            self.assertNotIn("event: done", body)
        finally:
            server.shutdown()
            server.server_close()
            server_thread.join(timeout=2)

    def test_chat_choice_question_renders_options_and_returns_selected_answer(self):
        # Cold `brain.tool_registry` import can take tens of seconds.  Load it
        # before starting `/chat` + the short pending-question probe; otherwise
        # an isolated test times out before `ask_user_question` is registered.
        from brain.tool_registry import run_tool

        class FakeBrain:
            def process(self, message):
                return run_tool(
                    "ask_user_question",
                    question="Which design?",
                    options=[
                        {"label": "Calm", "description": "Soft blue palette"},
                        {"label": "Bold", "description": "High contrast"},
                    ],
                )

        server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        server_thread = threading.Thread(target=server.serve_forever, daemon=True)
        server_thread.start()
        base_url = f"http://127.0.0.1:{server.server_port}"
        chat_results = []
        request = urllib.request.Request(
            base_url + "/chat",
            data=json.dumps({
                "message": "Help me choose a design",
                "session_id": "test-session-id",
            }).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        def send_chat():
            with urllib.request.urlopen(request, timeout=5) as response:
                chat_results.append(json.loads(response.read()))

        try:
            with (
                patch("brain.web_dashboard._get_brain", return_value=FakeBrain()),
                patch(
                    "brain.conversation_memory.conversation_memory.get_dashboard_session",
                    return_value={"id": "test-session-id", "messages": []},
                ),
                patch(
                    "brain.conversation_memory.conversation_memory.dashboard_session",
                    return_value=nullcontext(),
                ),
            ):
                chat_thread = threading.Thread(target=send_chat)
                chat_thread.start()
                # Honest wait: don't index pending[0] blindly. Poll until a
                # pending choice is actually registered (or fail with a clear
                # message); pending[0] is only touched after assertTrue.
                deadline = time.time() + 10
                pending = []
                while time.time() < deadline:
                    with urllib.request.urlopen(
                        base_url + "/api/questions?session_id=test-session-id",
                        timeout=2,
                    ) as response:
                        pending = json.loads(response.read())["pending"]
                    if pending:
                        break
                    time.sleep(0.01)

                self.assertTrue(
                    pending,
                    "no pending choice question was registered in time",
                )
                self.assertEqual(pending[0]["question"], "Which design?")
                self.assertEqual(len(pending[0]["options"]), 2)
                resolve_request = urllib.request.Request(
                    base_url + "/api/questions/resolve",
                    data=json.dumps({
                        "id": pending[0]["id"],
                        "option_index": 1,
                        "session_id": "test-session-id",
                    }).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(resolve_request, timeout=2) as response:
                    self.assertTrue(json.loads(response.read())["ok"])
                chat_thread.join(timeout=3)
                self.assertFalse(chat_thread.is_alive())
                self.assertTrue(chat_results[0]["ok"])
                self.assertIn("Bold", chat_results[0]["reply"])
        finally:
            server.shutdown()
            server.server_close()
            server_thread.join(timeout=2)

    def test_chat_session_http_api_creates_lists_and_loads_persistent_sessions(self):
        from brain.conversation_memory import conversation_memory

        server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        server_thread = threading.Thread(target=server.serve_forever, daemon=True)
        server_thread.start()
        base_url = f"http://127.0.0.1:{server.server_port}"
        try:
            with tempfile.TemporaryDirectory() as directory:
                with (
                    patch.object(conversation_memory, "sessions", {}),
                    patch.object(
                        conversation_memory,
                        "DASHBOARD_SESSIONS_FILE",
                        os.path.join(directory, "dashboard_sessions.json"),
                    ),
                ):
                    create_request = urllib.request.Request(
                        base_url + "/api/chat-sessions",
                        data=b"{}",
                        headers={"Content-Type": "application/json"},
                        method="POST",
                    )
                    with urllib.request.urlopen(create_request, timeout=2) as response:
                        self.assertEqual(response.status, 201)
                        created = json.loads(response.read())

                    session_id = created["session"]["id"]
                    self.assertEqual(created["session"]["messages"], [])
                    with urllib.request.urlopen(
                        base_url + "/api/chat-sessions", timeout=2
                    ) as response:
                        sessions = json.loads(response.read())["sessions"]
                    self.assertEqual(sessions[0]["id"], session_id)

                    with urllib.request.urlopen(
                        base_url + "/api/chat-sessions?id=" + session_id, timeout=2
                    ) as response:
                        loaded = json.loads(response.read())["session"]
                    self.assertEqual(loaded["id"], session_id)
                    self.assertEqual(loaded["title"], "Nayi chat")
        finally:
            server.shutdown()
            server.server_close()
            server_thread.join(timeout=2)

    def test_chat_waits_for_browser_approval_before_returning(self):
        class FakeBrain:
            def process(self, message):
                approved, _ = approval_system.ask(
                    "file_create", "create file", {"path": "test.txt"}
                )
                return "approved" if approved else "denied"

        server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        server_thread = threading.Thread(target=server.serve_forever, daemon=True)
        server_thread.start()
        base_url = f"http://127.0.0.1:{server.server_port}"
        chat_results = []
        request_body = json.dumps({"message": "create a file"}).encode("utf-8")

        def send_chat():
            request = urllib.request.Request(
                base_url + "/chat",
                data=json.dumps({
                    "message": "create a file",
                    "session_id": "test-session-id",
                }).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(request, timeout=3) as response:
                chat_results.append(json.loads(response.read()))

        try:
            with patch(
                "brain.web_dashboard._get_brain", return_value=FakeBrain()
            ):
                with (
                    patch.object(approval_system, "_save_log", return_value=True),
                    patch(
                        "brain.conversation_memory.conversation_memory.get_dashboard_session",
                        return_value={"id": "test-session-id", "messages": []},
                    ),
                    patch(
                        "brain.conversation_memory.conversation_memory.dashboard_session",
                        return_value=nullcontext(),
                    ),
                ):
                    chat_thread = threading.Thread(target=send_chat)
                    chat_thread.start()
                    deadline = time.time() + 2
                    pending = None
                    while time.time() < deadline:
                        with urllib.request.urlopen(
                            base_url + "/api/approval", timeout=2
                        ) as response:
                            pending = json.loads(response.read())["pending"]
                        if pending:
                            break
                        time.sleep(0.01)

                    self.assertIsNotNone(pending)
                    approve_request = urllib.request.Request(
                        base_url + "/api/approval/resolve",
                        data=json.dumps({
                            "id": pending["id"],
                            "approved": True,
                        }).encode("utf-8"),
                        headers={"Content-Type": "application/json"},
                        method="POST",
                    )
                    with urllib.request.urlopen(
                        approve_request, timeout=2
                    ) as response:
                        self.assertTrue(json.loads(response.read())["ok"])
                    chat_thread.join(timeout=2)
                    self.assertFalse(chat_thread.is_alive())
                    self.assertTrue(chat_results[0]["ok"])
                    self.assertIn("approved", chat_results[0]["reply"])
        finally:
            server.shutdown()
            server.server_close()
            server_thread.join(timeout=2)

    def test_chat_requires_an_existing_session(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        server_thread = threading.Thread(target=server.serve_forever, daemon=True)
        server_thread.start()
        request = urllib.request.Request(
            f"http://127.0.0.1:{server.server_port}/chat",
            data=json.dumps({
                "message": "hello",
                "session_id": "missing-session-id",
            }).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with patch(
                "brain.conversation_memory.conversation_memory.get_dashboard_session",
                return_value=None,
            ):
                with self.assertRaises(urllib.error.HTTPError) as error:
                    urllib.request.urlopen(request, timeout=2)
            self.assertEqual(error.exception.code, 404)
            try:
                self.assertIn("chat session not found", error.exception.read().decode("utf-8"))
            finally:
                error.exception.close()
        finally:
            server.shutdown()
            server.server_close()
            server_thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
