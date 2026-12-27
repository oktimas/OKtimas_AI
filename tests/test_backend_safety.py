import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
import tempfile
import unittest
from unittest.mock import Mock, patch

from brain import backend_agent


class BackendFileBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = self.temp_dir.name
        self.root_patch = patch("brain.backend_agent.ROOT", self.root)
        self.root_patch.start()
        self.addCleanup(self.root_patch.stop)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_project_relative_read_write_and_list_work(self):
        self.assertIn("File likhi", backend_agent.be_file_write("notes/task.txt", "hello"))
        self.assertEqual(backend_agent.be_file_read("notes/task.txt"), "hello")
        self.assertEqual(backend_agent.be_file_list("notes"), "task.txt")

    def test_absolute_and_relative_paths_cannot_escape_project(self):
        outside = os.path.join(os.path.dirname(self.root), "outside.txt")
        for path in ("..\\outside.txt", outside):
            with self.subTest(path=path):
                with self.assertRaisesRegex(ValueError, "inside the project"):
                    backend_agent.be_file_read(path)

    def test_sensitive_files_are_blocked_and_hidden_from_listing(self):
        for name in (".env", ".env.local", "firebase_key.json", "private.pem", "data.db"):
            with self.subTest(name=name):
                with self.assertRaisesRegex(ValueError, "sensitive"):
                    backend_agent.be_file_read(name)

        for name in (".env", "firebase_key.json", "visible.txt"):
            with open(os.path.join(self.root, name), "w", encoding="utf-8") as f:
                f.write("x")
        listing = backend_agent.be_file_list(".")
        self.assertEqual(listing, "visible.txt")

    def test_symlink_cannot_escape_project(self):
        outside_dir = tempfile.TemporaryDirectory()
        self.addCleanup(outside_dir.cleanup)
        link = os.path.join(self.root, "outside-link")
        realpath = os.path.realpath

        def resolve(path):
            if os.fspath(path) == link:
                return outside_dir.name
            return realpath(path)

        with patch("brain.backend_agent.os.path.realpath", side_effect=resolve):
            with self.assertRaisesRegex(ValueError, "inside the project"):
                backend_agent.be_file_list("outside-link")


class BackendCommandBoundaryTests(unittest.TestCase):
    def test_arbitrary_shell_commands_are_rejected(self):
        for command in (
            "whoami",
            "python -c print(1)",
            "python -m unittest test_x && whoami",
            "python -m unittest test_x; whoami",
        ):
            with self.subTest(command=command):
                with self.assertRaisesRegex(ValueError, "shell commands are disabled"):
                    backend_agent.be_run_command(command)

    def test_allowed_python_check_runs_without_a_shell(self):
        completed = Mock(stdout="ok", stderr="", returncode=0)
        with patch("brain.backend_agent.subprocess.run", return_value=completed) as run:
            result = backend_agent.be_run_command("python -m py_compile test_file.py")

        self.assertEqual(result, "exit=0\nok")
        self.assertEqual(run.call_args.args[0], ["python", "-m", "py_compile", "test_file.py"])
        self.assertFalse(run.call_args.kwargs["shell"])

    def test_backend_tool_rejects_unexpected_arguments(self):
        agent = backend_agent.BackendAgent(Mock(), {"id": "test"})
        result = agent._exec_tool("be_wait", {"seconds": 1, "extra": True})

        self.assertIn("Unexpected args", result)


if __name__ == "__main__":
    unittest.main()
