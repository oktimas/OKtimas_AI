"""Offline tests — recipe-scrapers (repo #38) integration."""
from __future__ import annotations

import unittest

from brain import recipe_scrapers_integration as rs

HTML = """<html><head>
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Recipe",
  "name": "Hassan's Test Curry",
  "author": {"@type": "Person", "name": "Hassan Ali"},
  "description": "A simple test curry.",
  "recipeIngredient": ["1 onion", "2 tomatoes", "1 tsp salt"],
  "recipeInstructions": [
    {"@type": "HowToStep", "text": "Chop the onion."},
    {"@type": "HowToStep", "text": "Cook everything."}
  ],
  "recipeYield": "4 servings",
  "totalTime": "PT30M",
  "image": "https://example.com/curry.jpg"
}
</script></head><body><h1>Recipe</h1></body></html>"""

NO_RECIPE_HTML = "<html><body><h1>No recipe here</h1></body></html>"


class MetadataTests(unittest.TestCase):
    def test_info_mit(self) -> None:
        info = rs.info()
        self.assertEqual(info["number"], 38)
        self.assertEqual(info["repo"], "https://github.com/hhursev/recipe-scrapers")
        self.assertEqual(info["license"], "MIT")
        self.assertTrue(info["available"])
        self.assertIn("recipe_extract", info["native_tools"])


class ExtractTests(unittest.TestCase):
    def test_extract_jsonld(self) -> None:
        out = rs.extract_jsonld(HTML)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["recipe"]["name"], "Hassan's Test Curry")

    def test_no_recipe(self) -> None:
        out = rs.extract_jsonld(NO_RECIPE_HTML)
        self.assertFalse(out["ok"])
        self.assertIn("no schema.org Recipe", out["error"])

    def test_bad_inputs(self) -> None:
        self.assertFalse(rs.extract_jsonld(None)["ok"])
        self.assertFalse(rs.extract_jsonld("<x>" * 2_000_000)["ok"])


class NormalizeTests(unittest.TestCase):
    def test_normalize(self) -> None:
        node = rs.extract_jsonld(HTML)["recipe"]
        rec = rs.normalize_recipe(node)
        self.assertEqual(rec["title"], "Hassan's Test Curry")
        self.assertEqual(rec["author"], "Hassan Ali")
        self.assertEqual(len(rec["ingredients"]), 3)
        self.assertEqual(rec["instructions"], ["Chop the onion.", "Cook everything."])
        self.assertEqual(rec["yield"], "4 servings")
        self.assertEqual(rec["total_time"], "PT30M")

    def test_author_list_and_string_ingredients(self) -> None:
        rec = rs.normalize_recipe({
            "name": "X", "author": [{"name": "A"}, {"name": "B"}],
            "recipeIngredient": "one thing",
        })
        self.assertEqual(rec["author"], "A, B")
        self.assertEqual(rec["ingredients"], ["one thing"])

    def test_bad_input(self) -> None:
        with self.assertRaises(ValueError):
            rs.normalize_recipe("nope")


class HtmlScrapeTests(unittest.TestCase):
    def test_fallback_source_is_jsonld(self) -> None:
        out = rs.scrape_html_text(HTML, "https://unsupported-domain.example/recipe")
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["source"], "json-ld")
        self.assertEqual(out["title"], "Hassan's Test Curry")


class NetworkGateTests(unittest.TestCase):
    def test_url_requires_network(self) -> None:
        out = rs.scrape_url("https://example.com/recipe")
        self.assertFalse(out["ok"])
        self.assertIn("allow_network=True", out["error"])

    def test_bad_url(self) -> None:
        self.assertFalse(rs.scrape_url("not-a-url", allow_network=True)["ok"])

    def test_url_with_fake_scraper(self) -> None:
        class Fake:
            def __init__(self, url):
                self.url = url

            def title(self):
                return "Fake Soup"

            def author(self):
                return "Chef"

            def ingredients(self):
                return ["water"]

            def instructions_list(self):
                return ["boil"]

            def yields(self):
                return "2"

            def total_time(self):
                return 5

            def image(self):
                return ""

        out = rs.scrape_url("https://example.com/recipe", allow_network=True, scraper=Fake)
        self.assertTrue(out["ok"])
        self.assertEqual(out["title"], "Fake Soup")


class MarkdownTests(unittest.TestCase):
    def test_markdown(self) -> None:
        rec = rs.normalize_recipe(rs.extract_jsonld(HTML)["recipe"])
        out = rs.to_markdown(rec)
        self.assertTrue(out["ok"])
        self.assertIn("# Hassan's Test Curry", out["markdown"])
        self.assertIn("- 1 onion", out["markdown"])
        self.assertIn("1. Chop the onion.", out["markdown"])

    def test_bad_markdown_input(self) -> None:
        self.assertFalse(rs.to_markdown("nope")["ok"])


if __name__ == "__main__":
    unittest.main()
