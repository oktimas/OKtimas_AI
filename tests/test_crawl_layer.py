"""Firecrawl pattern layer tests."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import crawl_layer as cl


class CrawlLayerTests(unittest.TestCase):
    def test_html_to_markdown_headings_links(self):
        html = ("<h1>Title</h1><p>Intro <a href='/about'>About</a> text</p>"
                "<ul><li>One</li><li>Two</li></ul>")
        md = cl._html_to_markdown(html, "https://x.com")
        self.assertIn("# Title", md)
        self.assertIn("[About](https://x.com/about)", md)
        self.assertIn("- One", md)
        self.assertNotIn("<h1>", md)   # tags stripped into markdown

    def test_markdown_strips_scripts(self):
        md = cl._html_to_markdown(
            "<p>hello</p><script>alert(1)</script><style>x{}</style>")
        self.assertNotIn("alert", md)
        self.assertIn("hello", md)

    def test_discover_links_same_host_only(self):
        links = cl.discover_links(
            "https://x.com/page",
            'href="/about" href="https://other.com/y" '
            'href="https://x.com/img.png"')
        self.assertIn("https://x.com/about", links)
        self.assertNotIn("https://other.com/y", links)
        self.assertNotIn("https://x.com/img.png", links)

    def test_scrape_requires_url(self):
        self.assertIn("❌", cl.scrape_url("notaurl"))
        self.assertIn("❌", cl.scrape_url(""))

    def test_dispatcher(self):
        self.assertIsNone(cl.handle_firecrawl("aos hire q"))
        self.assertIn("crawl commands", cl.handle_firecrawl("crawl bogus"))


if __name__ == "__main__":
    unittest.main()
