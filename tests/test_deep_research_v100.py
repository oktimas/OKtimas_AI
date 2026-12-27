import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""
Tests for OKTIMAS Deep Research v100 Engine & Fallbacks
"""
import os
import unittest
import tempfile
from unittest.mock import patch, MagicMock

from tools.deep_research import (
    _extract_date,
    _extract_chart_data,
    _parse_serper_date,
    _freshness_label,
    _fetch_page,
    _render_research_pdf,
    deep_research
)


class TestDeepResearchV100(unittest.TestCase):

    def test_extract_date(self):
        text1 = "Published on 2026-04-15 by Tech Lead"
        self.assertEqual(_extract_date(text1), "2026-04-15")

        text2 = "Updated on 12 May 2025 in London"
        self.assertEqual(_extract_date(text2), "2025-05-12")

        text3 = "Copyright 2024 Global Systems"
        self.assertEqual(_extract_date(text3), "2024")

    def test_freshness_label(self):
        label_fresh = _freshness_label("2026-10-01")
        self.assertIn("Fresh", label_fresh)

        label_old = _freshness_label("2018-01-01")
        self.assertIn("purana", label_old)

    def test_chart_data_only_accepts_values_present_in_cited_sources(self):
        sources = [
            {"title": "First report", "body": "Solar capacity was 12.5 GW in 2024."},
            {"title": "Second report", "body": "Solar capacity reached 17 GW in 2025."},
            {"title": "Third report", "body": "The target is 30 GW."},
        ]
        with patch("tools.deep_research._ask_json", return_value={
            "metric": "Solar capacity",
            "unit": "GW",
            "points": [
                {"label": "2024", "value": 12.5, "source": 1},
                {"label": "2025", "value": 17, "source": 2},
                {"label": "Unsupported", "value": 99, "source": 3},
                {"label": "Wrong citation", "value": 30, "source": 1},
            ],
        }):
            result = _extract_chart_data(sources)
        self.assertEqual([point["value"] for point in result["points"]], [12.5, 17])

    def test_chart_data_requires_two_valid_comparable_points(self):
        sources = [{"title": "Source", "body": "Capacity was 12 GW."}]
        with patch("tools.deep_research._ask_json", return_value={
            "metric": "Capacity",
            "unit": "GW",
            "points": [{"label": "2024", "value": 12, "source": 1}],
        }):
            self.assertIsNone(_extract_chart_data(sources))

    def test_pdf_renderer_creates_report_file(self):
        with tempfile.TemporaryDirectory() as directory:
            pdf_path = os.path.join(directory, "research.pdf")
            _render_research_pdf("# Research\n\nA cited fact [1].", pdf_path)
            self.assertTrue(os.path.isfile(pdf_path))
            self.assertGreater(os.path.getsize(pdf_path), 100)

    @patch("tools.deep_research._sub_queries", return_value=["query one"])
    @patch("tools.deep_research._serper_raw", return_value=[
        {"title": "Source", "snippet": "A reported finding", "url": "https://example.com/source"}
    ])
    @patch("tools.deep_research._fetch_page", return_value="A reported finding with details.")
    @patch("tools.deep_research._ask", return_value="# Research\n\nA finding [1].")
    @patch("tools.deep_research._extract_chart_data", return_value=None)
    def test_research_writes_structured_stage_trace(self, mock_chart, mock_ask,
                                                     mock_fetch, mock_search,
                                                     mock_queries):
        import json
        with tempfile.TemporaryDirectory() as directory, \
             patch("tools.deep_research.SAVE_DIR", directory), \
             patch("tools.deep_research.time.sleep"):
            result = deep_research("Trace audit", save_docx=False)
            with open(os.path.join(directory, "research_activity.jsonl"),
                      encoding="utf-8") as trace:
                events = [json.loads(line) for line in trace if line.strip()]

        self.assertIn("Deep Research complete", result)
        self.assertTrue(events)
        self.assertEqual(len({event["run_id"] for event in events}), 1)
        stages = {event["stage"] for event in events}
        self.assertTrue({
            "research", "query_planning", "web_search", "source_fetch",
            "search_query", "source_fetch_item", "report_synthesis",
            "markdown_report", "pdf_report",
        }.issubset(stages))
        self.assertEqual(events[0]["status"], "started")
        self.assertEqual(events[-1]["status"], "completed")
        self.assertTrue(all("queries" not in event.get("detail", {}) for event in events))
        self.assertTrue(all("sources" not in event.get("detail", {}) for event in events))
        trace_text = json.dumps(events)
        self.assertNotIn("Trace audit", trace_text)
        self.assertNotIn("query one", trace_text)
        self.assertNotIn("example.com", trace_text)

    @patch("requests.get")
    def test_fetch_page_primary_and_fallback(self, mock_get):
        # 1. Primary succeeds
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.headers = {"Content-Type": "text/html"}
        mock_resp.text = "<html><body><h1>Artificial Intelligence</h1><p>Future of compute.</p></body></html>"
        mock_get.return_value = mock_resp

        content = _fetch_page("https://example.com/ai")
        self.assertIn("Artificial Intelligence", content)

    @patch("tools.deep_research._sub_queries", return_value=["quantum computing hardware"])
    @patch("tools.deep_research._serper_raw", return_value=[])
    @patch("tools.deep_research._ddg_raw", return_value=[])
    @patch("tools.web_navigator.deep_search_raw", return_value=[
        {"title": "Quantum Leap", "snippet": "Breakthrough in 2026", "url": "https://example.com/quantum"}
    ])
    @patch("tools.deep_research._fetch_page", return_value="Detailed quantum report and qubits analysis.")
    @patch("tools.deep_research._extract_chart_data", return_value={
        "metric": "Reported capacity", "unit": "GW",
        "points": [
            {"label": "2024", "value": 12, "source": 1, "source_title": "Quantum Leap"},
            {"label": "2025", "value": 16, "source": 1, "source_title": "Quantum Leap"},
        ],
    })
    @patch("tools.deep_research._ask", return_value="# Executive Report on Quantum\nSuperconductors are advancing [1].")
    def test_deep_research_fallback_to_web_navigator(self, mock_ask, mock_chart_data,
                                                     mock_fetch, mock_web_nav,
                                                     mock_ddg, mock_serper, mock_sub):
        with tempfile.TemporaryDirectory() as directory, \
             patch("tools.deep_research.SAVE_DIR", directory):
            res = deep_research("Quantum Computing 2026")
            files = os.listdir(directory)
            self.assertTrue(any(name.endswith(".pdf") for name in files))
            self.assertTrue(any(name.endswith(".docx") for name in files))
            self.assertTrue(any(name.endswith("_chart.png") for name in files))
        self.assertIn("Deep Research complete", res)
        self.assertIn("+ PDF:", res)
        self.assertIn("+ DOCX:", res)
        mock_web_nav.assert_called()


if __name__ == "__main__":
    unittest.main()
