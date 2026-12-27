"""Model Hub tests: catalog, templates, tool dialects, code/vision helpers."""
import json
import unittest

from brain import model_hub
from brain.model_hub import catalog, dispatch, hub, runtime, templates, toolcalls


TOOLS = [{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get weather for a city",
        "parameters": {
            "type": "object",
            "properties": {"city": {"type": "string"}},
            "required": ["city"],
        },
    },
}]

DIALECTS = (
    "qwen_json", "qwen_coder_xml", "glm_xml", "kimi", "minimax",
    "mistral", "granite", "hermes", "xlam", "harmony", "deepseek",
)


class CatalogTests(unittest.TestCase):
    def test_twenty_families(self):
        self.assertEqual(len(catalog.FAMILIES), 20)
        self.assertEqual(len(set(catalog.SLUGS)), 20)

    def test_kind_counts(self):
        summary = catalog.catalog_summary()
        self.assertEqual(summary["total"], 20)
        self.assertEqual(summary["kinds"]["llm"], 8)
        self.assertEqual(summary["kinds"]["code"], 2)
        self.assertEqual(summary["kinds"]["vlm"], 2)
        self.assertEqual(summary["kinds"]["format"], 4)
        self.assertEqual(summary["kinds"]["agent"], 4)

    def test_every_family_has_repo_and_license(self):
        for spec in catalog.FAMILIES:
            self.assertTrue(spec.repo.startswith("https://github.com/"))
            self.assertTrue(spec.license.spdx)
            self.assertEqual(spec.verified_on, "2026-12-04")

    def test_no_code_copy_where_license_unclear(self):
        for slug in ("aios", "roma", "qwen3", "qwen3_coder"):
            self.assertFalse(catalog.get(slug).license.code_copy_allowed, slug)

    def test_aios_license_is_not_asserted(self):
        self.assertEqual(catalog.get("aios").license.spdx, "NOASSERTION")

    def test_unknown_family_is_honest(self):
        with self.assertRaises(model_hub.UnknownFamilyError):
            catalog.get("does-not-exist")

    def test_variant_lookup(self):
        spec = catalog.get("qwen3")
        self.assertIsNotNone(spec.variant("Qwen3-8B"))
        self.assertIsNotNone(spec.variant("qwen/qwen3-8b"))
        self.assertIsNone(spec.variant("nope"))


class TemplateTests(unittest.TestCase):
    def test_all_text_templates_render(self):
        for spec in catalog.FAMILIES:
            if not spec.template or spec.template == "deepseek_v32":
                continue
            result = dispatch("render", slug=spec.slug,
                              messages=[{"role": "user", "content": "Salaam."}])
            self.assertTrue(result["ok"], spec.slug)
            self.assertTrue(result["text"], spec.slug)

    def test_deepseek_fallback(self):
        result = dispatch("render", slug="deepseek_v32",
                          messages=[{"role": "user", "content": "Hi"}])
        self.assertTrue(result["ok"])
        self.assertEqual(result["source"], "native-fallback")
        self.assertIn("<｜User｜>", result["text"])

    def test_gpt_oss_uses_harmony(self):
        result = dispatch("render", slug="gpt_oss",
                          messages=[{"role": "user", "content": "Hi"}])
        self.assertTrue(result["ok"])
        self.assertEqual(result["source"], "native-harmony")
        self.assertIn("<|start|>assistant", result["text"])
        self.assertIn("Reasoning: medium", result["text"])

    def test_tools_are_rendered_for_function_calling_families(self):
        for slug in ("qwen3", "kimi_k2", "glm_45", "minimax_m2",
                     "qwen3_coder", "granite_code", "xlam", "hermes_fc"):
            result = dispatch("render", slug=slug, tools=TOOLS,
                              messages=[{"role": "user", "content": "Weather?"}])
            self.assertTrue(result["ok"], slug)
            self.assertIn("get_weather", result["text"], slug)

    def test_molmo_rejects_system_and_even_turns(self):
        with self.assertRaises(model_hub.TemplateRenderError):
            templates.render("molmo", [{"role": "system", "content": "x"},
                                       {"role": "user", "content": "y"}])
        with self.assertRaises(model_hub.TemplateRenderError):
            templates.render("molmo", [{"role": "user", "content": "x"},
                                       {"role": "assistant", "content": "y"}])

    def test_template_info_reports_vendored(self):
        info = templates.template_info("qwen3")
        self.assertTrue(info["vendored"])
        self.assertGreater(info["chars"], 100)
        self.assertTrue(info["tokenizer_wins_at_runtime"])

    def test_tool_call_normalisation_accepts_json_strings(self):
        result = templates.render(
            "qwen3",
            [{"role": "assistant", "content": "",
              "tool_calls": [{"function": {"name": "ping",
                                            "arguments": '{"x": 1}'}}]}],
            add_generation_prompt=False,
        )
        self.assertIn("ping", result["text"])


class ToolDialectTests(unittest.TestCase):
    def test_round_trip_every_dialect(self):
        for dialect in DIALECTS:
            call = toolcalls.ToolCall(name="get_weather",
                                      arguments={"city": "Lahore"})
            text = toolcalls.format_calls([call], dialect)
            parsed = toolcalls.parse(text, dialect)
            self.assertEqual(len(parsed), 1, dialect)
            self.assertEqual(parsed[0].name, "get_weather", dialect)
            self.assertEqual(parsed[0].arguments, {"city": "Lahore"}, dialect)

    def test_parse_any_detects_qwen(self):
        text = '<tool_call>{"name":"ping","arguments":{"x":1}}</tool_call>'
        result = toolcalls.parse_any(text)
        self.assertTrue(result["ok"])
        self.assertEqual(result["dialect"], "qwen_json")
        self.assertEqual(result["calls"][0]["name"], "ping")

    def test_unknown_dialect_raises(self):
        with self.assertRaises(toolcalls.ToolCallError):
            toolcalls.parse("x", "nope")

    def test_validate_required_and_unknown(self):
        good = [toolcalls.ToolCall(name="get_weather", arguments={"city": "Lahore"})]
        report = toolcalls.validate(good, TOOLS)
        self.assertTrue(report["ok"], report)
        missing = [toolcalls.ToolCall(name="get_weather", arguments={})]
        report = toolcalls.validate(missing, TOOLS)
        self.assertFalse(report["ok"])
        self.assertEqual(report["problems"][0]["missing"], ["city"])
        unknown = [toolcalls.ToolCall(name="nope", arguments={})]
        self.assertFalse(toolcalls.validate(unknown, TOOLS)["ok"])

    def test_malformed_strict_raises(self):
        with self.assertRaises(toolcalls.ToolCallError):
            toolcalls.parse("<tool_call>{bad}</tool_call>", "qwen_json", strict=True)

    def test_molmo_points(self):
        points = toolcalls.parse(
            '<point x="10" y="20" alt="cat"><point x="30" y="40">',
            "molmo_points")
        self.assertEqual(len(points), 2)
        self.assertEqual(points[0].arguments, {"x": 10, "y": 20, "alt": "cat"})


class CodeHelperTests(unittest.TestCase):
    def test_fim_tokens(self):
        result = dispatch("fim", slug="qwen3_coder", prefix="def f():\n    ",
                          suffix="\n", file_path="a.py", repo="demo")
        self.assertTrue(result["ok"])
        self.assertIn("<|fim_prefix|>", result["text"])
        self.assertIn("<|fim_suffix|>", result["text"])
        self.assertIn("<|fim_middle|>", result["text"])
        self.assertIn("<|repo_name|>demo", result["text"])

    def test_granite_fim(self):
        result = dispatch("fim", slug="granite_code", prefix="x = ", suffix="")
        self.assertTrue(result["ok"])
        self.assertIn("<fim_prefix>", result["text"])

    def test_repo_context_symbols_and_budget(self):
        files = {
            "a.py": "def one():\n    pass\nclass Two:\n    pass\n",
            "b.js": "export function three() {}\n",
        }
        result = dispatch("repo", slug="qwen3_coder", files=files)
        self.assertTrue(result["ok"])
        self.assertIn("one", result["context"])
        self.assertIn("Two", result["context"])
        self.assertIn("three", result["context"])

    def test_repo_context_respects_budget(self):
        files = {"f%02d.py" % i: "def f%d():\n    pass\n" % i for i in range(40)}
        result = dispatch("repo", slug="qwen3_coder", files=files, max_chars=800)
        self.assertLessEqual(result["chars"], 800)
        self.assertTrue(result["skipped"])

    def test_code_task_prompt(self):
        result = dispatch("task", slug="granite_code", goal="Add docstring",
                          files={"a.py": "def f():\n    pass\n"},
                          tests="assert f.__doc__")
        self.assertTrue(result["ok"])
        self.assertIn("Add docstring", result["text"])
        self.assertIn("assert f.__doc__", result["text"])


class VisionHelperTests(unittest.TestCase):
    def test_qwen3_vl_message(self):
        result = dispatch("image", slug="qwen3_vl", text="What is this?",
                          images=["a.png"], videos=["b.mp4"])
        self.assertTrue(result["ok"])
        content = result["messages"][0]["content"]
        self.assertEqual([c["type"] for c in content],
                         ["image", "video", "text"])

    def test_molmo_rejects_video(self):
        result = dispatch("image", slug="molmo", text="x", images=["a.png"],
                          videos=["b.mp4"])
        self.assertFalse(result["ok"])

    def test_grounding_prompt_and_points(self):
        result = dispatch("ground", slug="molmo", target="the cat")
        self.assertTrue(result["ok"])
        self.assertIn("the cat", result["prompt"])
        parsed = dispatch("points", slug="molmo",
                          text='<point x="1" y="2" alt="cat">')
        self.assertTrue(parsed["ok"])
        self.assertEqual(parsed["points"][0]["alt"], "cat")


class FormatTests(unittest.TestCase):
    def test_harmony_round_trip(self):
        encoded = dispatch("encode", slug="harmony", reasoning_effort="high",
                           messages=[{"role": "user", "content": "Weather?"}],
                           tools=TOOLS)
        self.assertTrue(encoded["ok"])
        self.assertIn("Reasoning: high", encoded["text"])
        self.assertIn("<|start|>assistant", encoded["text"])
        decoded = dispatch("decode", slug="harmony", text=(
            "<|channel|>analysis<|message|>think<|end|>"
            "<|channel|>commentary to=functions.get_weather"
            "<|constrain|>json<|message|>{\"city\":\"Lahore\"}<|call|>"
            "<|channel|>final<|message|>done<|end|>"))
        self.assertTrue(decoded["ok"])
        self.assertEqual(decoded["analysis"], "think")
        self.assertEqual(decoded["final"], "done")
        self.assertEqual(decoded["calls"][0]["name"], "get_weather")

    def test_harmony_rejects_bad_effort(self):
        result = dispatch("encode", slug="harmony", reasoning_effort="max",
                          messages=[{"role": "user", "content": "x"}])
        self.assertFalse(result["ok"])

    def test_mistral_check_flags_bad_id_and_unclosed_inst(self):
        bad = "[INST] hi [TOOL_CALLS] [{\"name\":\"x\",\"arguments\":{},\"id\":\"1\"}]"
        result = dispatch("check", slug="mistral_common", text=bad)
        self.assertTrue(result["ok"])
        self.assertFalse(result["valid"])
        self.assertTrue(any("9 chars" in p for p in result["problems"]))
        self.assertTrue(any("unclosed" in p for p in result["problems"]))

    def test_xlam_prompt_contains_tools(self):
        result = dispatch("render", slug="xlam", query="Weather?",
                          messages=[{"role": "user", "content": "Weather?"}],
                          tools=TOOLS)
        self.assertTrue(result["ok"])
        self.assertIn("get_weather", result["text"])

    def test_validate_calls_for_xlam(self):
        result = dispatch("validate", slug="xlam", tools=TOOLS,
                          text='<tool_call>{"name":"get_weather",'
                               '"arguments":{"city":"Lahore"}}</tool_call>')
        self.assertTrue(result["ok"])
        self.assertTrue(result["validation"]["ok"])


class RuntimeSafetyTests(unittest.TestCase):
    def test_remote_endpoint_refused_by_default(self):
        with self.assertRaises(PermissionError):
            runtime.endpoint_chat("https://api.example.com/v1", "m", [])

    def test_bad_base_url_rejected(self):
        with self.assertRaises(model_hub.ModelHubError):
            runtime.endpoint_chat("ftp://x", "m", [])

    def test_pick_runtime_shape(self):
        result = runtime.pick_runtime("qwen3")
        self.assertTrue(result["ok"])
        self.assertIn("preferred", result)
        self.assertIn("available", result)
        self.assertIn("transformers", result["declared"])


class HubDispatchTests(unittest.TestCase):
    def test_status(self):
        result = hub.status()
        self.assertTrue(result["ok"])
        self.assertEqual(result["catalog"]["total"], 20)
        self.assertFalse(result["safety"]["weights_download"])

    def test_list_and_info(self):
        result = dispatch("list", kind="vlm")
        self.assertEqual({f["slug"] for f in result["families"]},
                         {"qwen3_vl", "molmo"})
        info = dispatch("info", slug="qwen3")
        self.assertEqual(info["family"]["slug"], "qwen3")

    def test_license_op(self):
        result = dispatch("license", slug="aios")
        self.assertFalse(result["license"]["code_copy_allowed"])

    def test_recommend_routes_coding(self):
        result = dispatch("recommend", query="fix a python repo bug")
        slugs = [p["slug"] for p in result["recommendations"]]
        self.assertIn("qwen3_coder", slugs)

    def test_unknown_family_returns_error_not_crash(self):
        result = dispatch("info", slug="nope")
        self.assertFalse(result["ok"])
        self.assertIn("unknown", result["error"].lower())

    def test_selftest_all_families(self):
        result = hub.selftest()
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["passed_count"], 16)
        self.assertEqual(result["total"], 16)


if __name__ == "__main__":
    unittest.main()
