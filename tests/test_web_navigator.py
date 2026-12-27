import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import unittest
from unittest.mock import Mock, patch

from tools.web_navigator import read_page, deep_search, extract_contacts


class WebNavigatorTests(unittest.TestCase):
    def test_read_page_strips_scripts_and_extracts_text(self):
        html_sample = """
        <html>
            <head><title>Test Title</title><script>alert('bad');</script></head>
            <body>
                <header>Navigation</header>
                <main><h1>Main Heading</h1><p>Important content for OKtimas.</p></main>
                <footer>Copyright 2026</footer>
            </body>
        </html>
        """
        mock_resp = Mock()
        mock_resp.status_code = 200
        mock_resp.text = html_sample

        with patch("requests.get", return_value=mock_resp):
            result = read_page("https://example.com")
            self.assertIn("TITLE: Test Title", result)
            self.assertIn("Important content for OKtimas", result)
            self.assertNotIn("alert('bad')", result)
            self.assertNotIn("Copyright 2026", result)

    def test_extract_contacts_identifies_emails_and_social(self):
        html_sample = """
        <html>
            <head><title>About Us</title></head>
            <body>
                <p>Contact us at info@empire.ai or support@oktimas.com</p>
                <a href="https://github.com/oktimas-ai">GitHub</a>
            </body>
        </html>
        """
        mock_resp = Mock()
        mock_resp.status_code = 200
        mock_resp.text = html_sample

        with patch("requests.get", return_value=mock_resp):
            contacts = extract_contacts("https://empire.ai/contact")
            self.assertIn("info@empire.ai", contacts)
            self.assertIn("support@oktimas.com", contacts)
            self.assertIn("https://github.com/oktimas-ai", contacts)

    def test_deep_search_formats_results(self):
        mock_resp = Mock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "organic": [
                {"title": "Result 1", "snippet": "Snippet 1", "link": "https://r1.com"},
                {"title": "Result 2", "snippet": "Snippet 2", "link": "https://r2.com"},
            ]
        }
        with patch.dict("os.environ", {"SERPER_API_KEY": "dummy-key"}):
            with patch("requests.post", return_value=mock_resp):
                res = deep_search("AI Trends")
                self.assertIn("Result 1", res)
                self.assertIn("https://r1.com", res)


if __name__ == "__main__":
    unittest.main()
