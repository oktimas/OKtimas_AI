"""Tests for user list 101-120 (visualization / docs / presentations / PDF).

This is deliberately separate from tests/test_wave_h_101_120.py (a different
benchmark/planning list).  All checks are offline and stdlib-only.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import wave_viz_docs_101_120 as w


class WaveProfileTests(unittest.TestCase):
    def test_exact_20_repos_and_no_number_confusion(self):
        self.assertEqual([r["n"] for r in w.REPOS], list(range(101, 121)))
        self.assertEqual(len({r["repo"] for r in w.REPOS}), 20)
        self.assertEqual(w.REPOS[0]["repo"], "https://github.com/chartjs/Chart.js")
        self.assertNotIn("Needle in a Haystack", [r["name"] for r in w.REPOS])

    def test_status_counts_and_safety(self):
        state = w.status()
        self.assertTrue(state["ok"])
        self.assertEqual(state["total"], 20)
        self.assertEqual(state["counts"]["native_added"], 13)
        self.assertEqual(state["counts"]["already_integrated"], 7)
        self.assertFalse(state["upstream_code_vendored"])
        self.assertEqual(state["new_dependencies"], [])

    def test_licenses_are_recorded_from_real_scan(self):
        licenses = {r["n"]: r["license"] for r in w.REPOS}
        self.assertEqual(licenses[101], "MIT")
        self.assertEqual(licenses[102], "BSD-3-Clause")
        self.assertEqual(licenses[110], "BSD-2-Clause")
        self.assertEqual(licenses[114], "MPL-2.0")
        self.assertEqual(licenses[116], "LGPL-2.1")
        self.assertEqual(licenses[117], "custom (NOASSERTION)")
        self.assertEqual(licenses[120], "MIT")

    def test_existing_bridges_are_reused_not_copied(self):
        existing = {r["n"]: r["existing"] for r in w.REPOS}
        for number in (104, 106, 107, 108, 109, 111, 113):
            self.assertTrue(existing[number])
        for number in (101, 102, 103, 105, 110, 112, 114, 115, 116, 117, 118, 119, 120):
            self.assertIsNone(existing[number])


class VisualizationTests(unittest.TestCase):
    def test_chartjs_config(self):
        result = w.chartjs_config(chart_type="bar", labels=["a", "b"],
                                  datasets=[{"label": "x", "data": [1, 2]}],
                                  title="Demo")
        self.assertTrue(result["ok"])
        self.assertEqual(result["config"]["type"], "bar")
        self.assertEqual(result["config"]["data"]["datasets"][0]["data"], [1, 2])
        self.assertTrue(result["config"]["options"]["plugins"]["title"]["display"])
        self.assertEqual(result["json"], __import__("json").dumps(result["config"], ensure_ascii=False))

    def test_chartjs_rejects_bad_input(self):
        self.assertFalse(w.chartjs_config(chart_type="nope")["ok"])
        self.assertFalse(w.chartjs_config(datasets=[{"data": ["bad"]}])["ok"])

    def test_datashader_count_sum_mean(self):
        points = [[0, 0, 2], [1, 1, 4], [0, 0, 3]]
        count = w.datashader_aggregate(points, agg="count", xbins=2, ybins=2)
        self.assertTrue(count["ok"])
        self.assertEqual(sum(sum(row) for row in count["grid"]), 3.0)
        total = w.datashader_aggregate(points, agg="sum", xbins=2, ybins=2)
        self.assertEqual(sum(sum(row) for row in total["grid"]), 9.0)
        mean = w.datashader_aggregate(points, agg="mean", xbins=2, ybins=2)
        self.assertAlmostEqual(mean["grid"][0][0], 2.5)
        self.assertEqual(mean["pipeline"]["aggregate"], "mean")

    def test_datashader_rejects_bad_input(self):
        self.assertFalse(w.datashader_aggregate(points=[])["ok"])
        self.assertFalse(w.datashader_aggregate(points=[[0]], agg="count")["ok"])
        self.assertFalse(w.datashader_aggregate(points=[[0, 1]], agg="median")["ok"])

    def test_holoviews_element(self):
        result = w.holoviews_element("Scatter", data=[{"x": 1, "y": 2}])
        self.assertTrue(result["ok"])
        self.assertEqual(result["dimensions"], ["x", "y"])
        self.assertIn("hv.Scatter", result["code"])
        self.assertFalse(w.holoviews_element("Unknown")["ok"])

    def test_panel_dashboard(self):
        result = w.panel_dashboard("Board", components=[
            {"kind": "markdown", "value": "# Hello"},
            {"kind": "slider", "name": "N", "value": 5},
        ])
        self.assertTrue(result["ok"])
        self.assertIn("pn.Column", result["code"])
        self.assertIn("pn.widgets.IntSlider", result["code"])
        self.assertFalse(w.panel_dashboard(components=[{"kind": "bad"}])["ok"])

    def test_plotnine_spec(self):
        result = w.plotnine_spec(mapping={"x": "a", "y": "b"}, geom="point",
                                 title="Demo")
        self.assertTrue(result["ok"])
        self.assertIn("ggplot(data, aes(", result["code"])
        self.assertIn("geom_point()", result["code"])
        self.assertFalse(w.plotnine_spec(geom="nope")["ok"])


class PresentationAndDocsTests(unittest.TestCase):
    def test_marp_deck(self):
        result = w.marp_deck([{"title": "One", "body": "text"},
                              {"title": "Two", "body": "more"}])
        self.assertTrue(result["ok"])
        self.assertEqual(result["slides"], 2)
        self.assertIn("marp: true", result["markdown"])
        self.assertIn("## Two", result["markdown"])

    def test_reveal_deck_escapes_html(self):
        result = w.reveal_deck([{"title": "<b>X</b>", "body": "a & b"}],
                               title="Deck")
        self.assertTrue(result["ok"])
        self.assertIn("<section>", result["html"])
        self.assertNotIn("<b>X</b>", result["html"])
        self.assertIn("&lt;b&gt;X&lt;/b&gt;", result["html"])
        self.assertFalse(w.reveal_deck(theme="unknown")["ok"])

    def test_slidev_deck(self):
        result = w.slidev_deck([{"title": "A", "body": "B"}], title="Deck")
        self.assertTrue(result["ok"])
        self.assertIn("theme: default", result["markdown"])
        self.assertIn("# A", result["markdown"])

    def test_quarto_doc(self):
        result = w.quarto_doc("Report", format="html", content="Hello",
                              code_blocks=[{"language": "python", "code": "print(1)"}])
        self.assertTrue(result["ok"])
        self.assertIn("format: html", result["qmd"])
        self.assertIn("```python", result["qmd"])
        self.assertFalse(w.quarto_doc(format="exe")["ok"])

    def test_sphinx_project(self):
        result = w.sphinx_project("Book", pages=[{"name": "intro", "title": "Intro",
                                                  "content": "Hi"}])
        self.assertTrue(result["ok"])
        self.assertIn("conf.py", result["files"])
        self.assertIn("   intro", result["files"]["index.rst"])
        self.assertIn("intro.rst", result["files"])

    def test_mkdocs_project(self):
        result = w.mkdocs_project("Site", pages=[{"name": "guide", "title": "Guide",
                                                  "content": "Hi"}])
        self.assertTrue(result["ok"])
        self.assertIn("nav:", result["files"]["mkdocs.yml"])
        self.assertIn("docs/guide.md", result["files"])

    def test_mkdocs_material_config(self):
        result = w.mkdocs_material_config("Site", palette="purple")
        self.assertTrue(result["ok"])
        self.assertIn("name: material", result["config"])
        self.assertIn("primary: purple", result["config"])
        self.assertFalse(w.mkdocs_material_config(palette="neon")["ok"])

    def test_docusaurus_site(self):
        result = w.docusaurus_site("Site", docs=[{"name": "intro", "title": "Intro",
                                                  "content": "Hi"}])
        self.assertTrue(result["ok"])
        self.assertIn("docusaurus.config.js", result["files"])
        self.assertIn("sidebars.js", result["files"])
        self.assertIn("docs/intro.md", result["files"])

    def test_mdbook_project(self):
        result = w.mdbook_project("Book", chapters=[{"name": "one", "title": "One",
                                                     "content": "Hi"}])
        self.assertTrue(result["ok"])
        self.assertIn("[book]", result["files"]["book.toml"])
        self.assertIn("[Introduction](./intro.md)", result["files"]["src/SUMMARY.md"])
        self.assertIn("MPL-2.0", result["license"])

    def test_vitepress_site(self):
        result = w.vitepress_site("Docs", description="Fast", pages=[
            {"name": "guide", "title": "Guide", "content": "Hi"}])
        self.assertTrue(result["ok"])
        self.assertIn(".vitepress/config.js", result["files"])
        self.assertIn("guide.md", result["files"])


class DocumentTests(unittest.TestCase):
    def test_docx_template_render(self):
        result = w.docx_template_spec(fields=["name"], data={"name": "Hassan"})
        self.assertTrue(result["ok"])
        self.assertIn("{{ name }}", result["template_text"])
        self.assertIn("Hassan", result["rendered_text"])
        self.assertFalse(w.docx_template_spec(fields=["bad-name"])["ok"])

    def test_carbone_template_json_and_xml(self):
        result = w.carbone_template(fields=["name"], data={"name": "Hassan"})
        self.assertTrue(result["ok"])
        self.assertIn("<%=name%>", result["template"])
        self.assertIn("Hassan", result["preview"])
        xml = w.carbone_template(fields=["name"], data={"name": "Hassan"}, format="xml")
        self.assertTrue(xml["ok"])
        self.assertIn("<name>", xml["template"])
        self.assertFalse(w.carbone_template(format="pdf")["ok"])

    def test_pdfmake_doc(self):
        result = w.pdfmake_doc("Title", ["One", "Two"], align="center")
        self.assertTrue(result["ok"])
        self.assertEqual(len(result["definition"]["content"]), 3)
        self.assertEqual(result["definition"]["content"][0]["alignment"], "center")
        self.assertFalse(w.pdfmake_doc(align="sideways")["ok"])

    def test_jspdf_script_escaping(self):
        result = w.jspdf_script('A "quote"', ["line"], filename="out.pdf")
        self.assertTrue(result["ok"])
        self.assertIn('doc.text("A \\"quote\\""', result["script"])
        self.assertIn('doc.save("out.pdf")', result["script"])

    def test_pdf_lib_script(self):
        result = w.pdf_lib_script("Title", ["One", "Two"], font="Courier")
        self.assertTrue(result["ok"])
        self.assertIn("StandardFonts.Courier", result["script"])
        self.assertTrue(result["script"].count("drawText") == 3)
        self.assertFalse(w.pdf_lib_script(font="ComicSans")["ok"])


class DispatchTests(unittest.TestCase):
    def test_handle_repo_by_slug_and_number(self):
        by_slug = w.handle_repo("v101_chartjs", op="run", chart_type="line")
        by_number = w.handle_repo(101, op="run", chart_type="line")
        self.assertTrue(by_slug["ok"])
        self.assertEqual(by_slug["config"]["type"], "line")
        self.assertEqual(by_number["config"]["type"], "line")
        self.assertTrue(w.handle_repo("v101_chartjs")["ok"])
        self.assertFalse(w.handle_repo("v999_nope")["ok"])

    def test_master_tool(self):
        state = w.tool_wave_101_120_viz_docs()
        self.assertEqual(state["total"], 20)
        result = w.tool_wave_101_120_viz_docs(
            op="run", repo="v118_pdfmake", title="T")
        self.assertTrue(result["ok"])
        self.assertEqual(result["definition"]["content"][0]["text"], "T")
        self.assertFalse(w.tool_wave_101_120_viz_docs(op="run")["ok"])

    def test_run_tool_executes_real_capability(self):
        from brain.tool_registry import run_tool
        chart = run_tool("v101_chartjs", chart_type="line", labels=["a"],
                         datasets=[{"label": "s", "data": [1]}])
        self.assertTrue(chart["ok"])
        self.assertEqual(chart["config"]["type"], "line")
        doc = run_tool("v118_pdfmake", title="Report", paragraphs=["One"])
        self.assertTrue(doc["ok"])
        self.assertEqual(len(doc["definition"]["content"]), 2)
        via_master = run_tool("wave_101_120_viz_docs",
                              repo="v118_pdfmake", title="T")
        self.assertEqual(via_master["definition"]["content"][0]["text"], "T")

    def test_registry_discovery_for_every_tool(self):
        from brain import tool_registry as registry
        known = set(registry.TOOLS)
        for slug in list(w.SLUGS.values()) + ["wave_101_120_viz_docs"]:
            self.assertIn(slug, known, slug)
            self.assertTrue(callable(registry.TOOLS[slug]["func"]), slug)


if __name__ == "__main__":
    unittest.main()
