import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""
Tests for OKTIMAS GitHub Pro v100 Engine & Cloner
"""
import os
import io
import unittest
import tempfile
import zipfile
from unittest.mock import patch, MagicMock

from tools.github_pro import (
    search_repositories,
    get_repo,
    read_file,
    clone_repo,
    github_command
)


class TestGitHubProV100(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.temp_dir.cleanup()

    @patch("requests.get")
    def test_search_repositories(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "total_count": 1,
            "items": [
                {
                    "full_name": "tiangolo/fastapi",
                    "description": "FastAPI framework, high performance",
                    "stargazers_count": 75000,
                    "forks_count": 6000,
                    "language": "Python",
                    "license": {"spdx_id": "MIT"},
                    "html_url": "https://github.com/tiangolo/fastapi"
                }
            ]
        }
        mock_get.return_value = mock_resp

        res = search_repositories("fastapi")
        self.assertIn("OKTIMAS GITHUB REPOSITORY DISCOVERY", res)
        self.assertIn("tiangolo/fastapi", res)
        self.assertIn("75,000", res)

    @patch("requests.get")
    def test_get_repo(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "full_name": "octocat/Hello-World",
            "html_url": "https://github.com/octocat/Hello-World",
            "description": "My first repo",
            "stargazers_count": 2500,
            "forks_count": 1200,
            "subscribers_count": 100,
            "open_issues_count": 5,
            "default_branch": "master",
            "language": "C",
            "topics": ["intro", "beginner"],
            "updated_at": "2026-01-01T00:00:00Z",
            "pushed_at": "2026-01-01T00:00:00Z"
        }
        mock_get.return_value = mock_resp

        res = get_repo("octocat/Hello-World")
        self.assertIn("REPOSITORY INTEL: octocat/Hello-World", res)
        self.assertIn("2,500", res)

    @patch("requests.get")
    def test_read_file(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.text = 'print("Hello from OKTIMAS GitHub Intelligence")'
        mock_get.return_value = mock_resp

        res = read_file("octocat/Hello-World", "main.py")
        self.assertIn("Hello from OKTIMAS GitHub Intelligence", res)

    @patch("requests.get")
    def test_clone_repo_pure_python_zip(self, mock_get):
        # Create an in-memory zip file simulating GitHub's zipball
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("octocat-Hello-World-master/README.md", "# Hello World")
            z.writestr("octocat-Hello-World-master/src/app.py", "def run(): pass")
        zip_bytes = buf.getvalue()

        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.content = zip_bytes
        mock_get.return_value = mock_resp

        target = os.path.join(self.temp_dir.name, "cloned_repo")
        res = clone_repo("octocat/Hello-World", target_dir=target)
        self.assertIn("GITHUB CLONE MUKAMMAL", res)

        readme_file = os.path.join(target, "README.md")
        app_file = os.path.join(target, "src", "app.py")
        self.assertTrue(os.path.exists(readme_file))
        self.assertTrue(os.path.exists(app_file))
        with open(readme_file, "r") as f:
            self.assertEqual(f.read(), "# Hello World")

    def test_github_command_router(self):
        res_none = github_command("hello world")
        self.assertIsNone(res_none)


if __name__ == "__main__":
    unittest.main()
