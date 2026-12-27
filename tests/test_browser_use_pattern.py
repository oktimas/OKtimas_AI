"""browser-use pattern integration tests — element map (numbered)."""
import os
import sys
import threading
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.browser_layer import BrowserEngine


class ElementMapTests(unittest.TestCase):
    """browser-use feature pattern: LLM-friendly numbered element map."""

    def _make_engine(self, page):
        """Fresh BrowserEngine with mocked page — singleton untouched."""
        eng = BrowserEngine.__new__(BrowserEngine)
        eng.lock = threading.RLock()
        eng._page = page
        return eng

    def test_element_map_numbered_format(self):
        eng = self._make_engine(MagicMock())
        with patch.object(eng, "_elements_locked", return_value={
            "title": "Login Page", "url": "https://x.com",
            "elements": [
                {"tag": "input", "type": "email", "name": "Email address",
                 "x": 400, "y": 200},
                {"tag": "button", "type": "", "name": "Sign in",
                 "x": 400, "y": 260},
                {"tag": "a", "type": "", "name": "Forgot password?",
                 "x": 320, "y": 300},
            ],
            "text": "Welcome back",
        }):
            r = eng.element_map()
        self.assertIn("[1] <input type=email", r)
        self.assertIn("[2] <button", r)
        self.assertIn("[3] <a", r)
        self.assertIn("browser click <number>", r)

    def test_element_map_no_browser(self):
        eng = self._make_engine(None)
        r = eng.element_map()
        self.assertIn("❌ Browser band hai", r)

    def test_element_map_empty_page(self):
        eng = self._make_engine(MagicMock())
        with patch.object(eng, "_elements_locked", return_value=None):
            r = eng.element_map()
        self.assertIn("fail", r)

    def test_dispatcher_wires_map(self):
        # master_brain route: 'browser map' -> element_map
        src = open("brain/master_brain.py", encoding="utf-8").read()
        self.assertIn('"map"', src)
        self.assertIn("element_map", src)


if __name__ == "__main__":
    unittest.main()
