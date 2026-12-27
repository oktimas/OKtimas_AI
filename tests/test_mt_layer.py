"""tests/test_mt_layer.py — MT Layer (Opus-MT + IndicTrans2 MIT ports).

Feature #4 (Wave-15/16 integration). Deterministic, offline, no network:
- cloud adapters OFF default (OKTIMAS_MT_CLOUD unset => honest
  engine-unavailable)
- tmp glossary + tmp audit per-test (production files kabhi touch nahi)
- FakeAdapter injection for adapter-chain behaviour
Decimal expected: registry parity, script detect, resolve, glossary,
cache, quality gates, verify roundtrip, audit, tool dispatch, wiring.
"""

import json
import os
import shutil
import tempfile
import unittest

from brain import mt_layer as mtl
from brain.super_guard import AuditLog


def _fake_adapter(text_marker="F:", fail=False):
    def _ad(pair, text, hints):
        if fail:
            raise RuntimeError("boom")
        return {"engine": "fake", "text": text_marker + text}
    return _ad


class MTLayerBase(unittest.TestCase):
    """Isolated basEnvironment: tmp glossary + tmp audit + fresh engine."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="okt_mt_")
        self.gloss_path = os.path.join(self.tmp, "glossary.json")
        self.audit_path = os.path.join(self.tmp, "audit.jsonl")
        self._env_save = {}
        for key in ("OKTIMAS_MT_GLOSSARY", "OKTIMAS_MT_AUDIT_LOG",
                    "OKTIMAS_MT_CLOUD", "OKTIMAS_MT_MODELS_DIR",
                    "OKTIMAS_MT_CONFIG"):
            self._env_save[key] = os.environ.get(key)
            os.environ.pop(key, None)
        os.environ["OKTIMAS_MT_GLOSSARY"] = self.gloss_path
        os.environ["OKTIMAS_MT_AUDIT_LOG"] = self.audit_path
        mtl.CACHE.clear()
        mtl._CACHE_ORDER.clear()
        mtl.reset_engine(mtl.MTConfig(),
                         AuditLog(self.audit_path,
                                  human_owner="okt-test"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        for key, val in self._env_save.items():
            if val is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = val

    def engine(self):
        return mtl.get_engine()


class TestPairRegistry(MTLayerBase):

    def test_pairs_registry_parity(self):
        self.assertEqual(len(mtl._PAIRS), 26)
        for pair, meta in mtl._PAIRS.items():
            src, to = pair.split("-", 1)
            self.assertIn("-", pair)
            self.assertEqual(len(meta["flores"]), 2)
            self.assertEqual(mtl.short_code(meta["flores"][0]), src)
            self.assertEqual(mtl.short_code(meta["flores"][1]), to)
            self.assertIn(meta["it2"],
                          ("en-indic", "indic-en", "indic-indic"))

    def test_opus_model_names(self):
        self.assertEqual(mtl._PAIRS["en-ur"]["opus"],
                         "Helsinki-NLP/opus-mt-en-ur")
        self.assertIsNone(mtl._PAIRS["ur-en"]["opus"])

    def test_it2_model_ids_upstream(self):
        self.assertEqual(len(mtl.IT2_MODEL_IDS), 3)
        self.assertEqual(mtl.IT2_MODEL_IDS["en-indic"],
                         "ai4bharat/indictrans2-en-indic-1B")
        self.assertEqual(mtl.IT2_MODEL_IDS["indic-en"],
                         "ai4bharat/indictrans2-indic-en-dist-200M")
        self.assertEqual(mtl.IT2_MODEL_IDS["indic-indic"],
                         "ai4bharat/indictrans2-indic-indic-dist-320M")

    def test_short_code_aliases(self):
        self.assertEqual(mtl.short_code("eng_Latn"), "en")
        self.assertEqual(mtl.short_code("urd_Arab"), "ur")
        self.assertEqual(mtl.short_code("asm_Beng"), "as")

    def test_resolve_pair(self):
        self.assertEqual(mtl.resolve_pair("eng_Latn", "ur"), "en-ur")
        self.assertEqual(mtl.resolve_pair("urd_Arab", "en"), "ur-en")
        self.assertEqual(mtl.resolve_pair("hin_Deva", "ur"), "hi-ur")
        self.assertIsNone(mtl.resolve_pair(None, "ur"))
        self.assertIsNone(mtl.resolve_pair("kor_Hang", "ur"))


class TestScriptDetect(MTLayerBase):

    def test_urdu_arabic_script(self):
        self.assertEqual(mtl.detect_script_flores("یہ ایک آزمائشی جملہ ہے"),
                         "urd_Arab")

    def test_latin_english(self):
        self.assertEqual(
            mtl.detect_script_flores("Modern technology progresses rapidly"),
            "eng_Latn")

    def test_roman_urdu_verdict(self):
        # urdu_nlp ROMAN_URDU_MAP words (aap/kaise/ho/dost) => Roman Urdu
        self.assertEqual(mtl.detect_script_flores("aap kaise ho dost"),
                         "urd_Arab")

    def test_devanagari(self):
        self.assertEqual(mtl.detect_script_flores("नमस्ते दुनिया"), "hin_Deva")

    def test_extended_block_tamil(self):
        self.assertEqual(mtl.detect_script_flores("வணக்கம் உலகம்"),
                         "tam_Taml")

    def test_unknown_script_none(self):
        self.assertIsNone(mtl.detect_script_flores("12345"))
        self.assertIsNone(mtl.detect_script_flores("### ???"))
        self.assertIsNone(mtl.detect_script_flores(""))


class TestGlossary(MTLayerBase):

    def test_add_lookup_cycle(self):
        self.assertGreater(mtl.glossary_add("en-ur", "hello world",
                                           "salam duniya"), 0)
        self.assertEqual(mtl.glossary_lookup("en-ur", "Hello World"),
                         "salam duniya")
        self.assertIsNone(mtl.glossary_lookup("en-ur", "goodbye"))

    def test_missing_file_empty(self):
        self.assertEqual(mtl.glossary_load(), {})

    def test_hints_substring_terms(self):
        mtl.glossary_add("en-ur", "world", "duniya")
        hints = mtl.glossary_hints_for("en-ur", "the world today")
        self.assertEqual(hints, {"world": "duniya"})

    def test_hints_miss(self):
        mtl.glossary_add("en-ur", "world", "duniya")
        self.assertEqual(mtl.glossary_hints_for("en-ur", "hello there"), {})

    def test_clear_pair_and_all(self):
        mtl.glossary_add("en-ur", "a", "x")
        mtl.glossary_add("ur-en", "b", "y")
        self.assertEqual(mtl.glossary_clear("en-ur"), 1)
        self.assertEqual(mtl.glossary_clear(None), 1)
        self.assertEqual(mtl.glossary_load(), {})


class TestTranslate(MTLayerBase):

    def test_glossary_fastpath(self):
        mtl.glossary_add("en-ur", "hello world", "salam duniya")
        res = self.engine().translate("Hello World", "ur")
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["engine"], "glossary")
        self.assertEqual(res["text"], "salam duniya")
        self.assertEqual(res["pair"], "en-ur")
        self.assertEqual(res["from"], "en")
        self.assertEqual(res["to"], "ur")
        self.assertEqual(res["detected"], "eng_Latn")

    def test_glossary_hints_in_result(self):
        mtl.glossary_add("en-ur", "world", "duniya")
        mtl.glossary_add("en-ur", "hello world", "salam duniya")
        res = self.engine().translate("Hello World", "ur")
        # dono phrases per text mein containment-hit hain (longest sort fine)
        self.assertEqual(res["glossary_hints"],
                         {"world": "duniya", "hello world": "salam duniya"})
        self.assertEqual(res["engine"], "glossary")

    def test_cloud_off_honest_unavailable(self):
        res = self.engine().translate("Hello there friend", "ur")
        self.assertEqual(res["status"], "error")
        self.assertEqual(res["reason"], "engine unavailable")
        self.assertIn("OKTIMAS_MT_CLOUD", res["privacy"])

    def test_empty_text(self):
        res = self.engine().translate("", "ur")
        self.assertEqual(res["status"], "error")
        self.assertIn("khaali", res["reason"])

    def test_unsupportable_pair(self):
        # hindi script + or target => "hi-or" registry mein nahi
        res = self.engine().translate("नमस्ते दुनिया", "or")
        self.assertEqual(res["status"], "error")
        self.assertIn("pair nahi banta", res["reason"])

    def test_src_mismatch_honest(self):
        res = self.engine().translate(
            "Modern technology progresses rapidly", "ur", src="ur")
        self.assertEqual(res["status"], "error")
        self.assertIn("mismatch", res["reason"])

    def test_cache_hit_second_call(self):
        mtl.glossary_add("en-ur", "hello world", "salam duniya")
        first = self.engine().translate("Hello World", "ur")
        self.assertFalse(first.get("cache_hit"))
        second = self.engine().translate("Hello World", "ur")
        self.assertTrue(second.get("cache_hit"))
        self.assertEqual(second["text"], "salam duniya")

    def test_fake_adapter_success(self):
        mtl.ADAPTERS["_fake_ok"] = _fake_adapter("F:")
        try:
            res = self.engine().translate("Hello there friend", "ur",
                                          adapters=["_fake_ok"])
        finally:
            mtl.ADAPTERS.pop("_fake_ok", None)
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["engine"], "fake")
        self.assertEqual(res["text"], "F:Hello there friend")

    def test_fake_adapter_fail_honest(self):
        mtl.ADAPTERS["_fake_boom"] = _fake_adapter(fail=True)
        try:
            res = self.engine().translate("Hello there friend", "ur",
                                          adapters=["_fake_boom"])
        finally:
            mtl.ADAPTERS.pop("_fake_boom", None)
        self.assertEqual(res["status"], "error")
        self.assertIn("boom", res["detail"])

    def test_unknown_adapter_skip(self):
        res = self.engine().translate("Hello there friend", "ur",
                                      adapters=["nopes"])
        self.assertEqual(res["status"], "error")
        self.assertIn("unknown adapter nopes", res["detail"])

    def test_quality_identical_passthrough(self):
        mtl.glossary_add("en-ur", "test", "test")
        res = self.engine().translate("test", "ur")
        self.assertIn("identical_passthrough", res["quality"]["flags"])

    def test_quality_too_short(self):
        cfg = mtl.MTConfig(data={"quality": {"min_ratio": 5.0}})
        mtl.reset_engine(cfg, AuditLog(self.audit_path, "okt-test"))
        mtl.glossary_add("en-ur", "abc", "x")
        res = mtl.get_engine().translate("abc", "ur")
        self.assertIn("too_short", res["quality"]["flags"])

    def test_quality_too_long(self):
        cfg = mtl.MTConfig(data={"quality": {"max_ratio": 0.1}})
        mtl.reset_engine(cfg, AuditLog(self.audit_path, "okt-test"))
        mtl.glossary_add("en-ur", "x", "an extremely long output sentence")
        res = mtl.get_engine().translate("x", "ur")
        self.assertIn("too_long", res["quality"]["flags"])


class TestBatchVerify(MTLayerBase):

    def test_batch_mixed(self):
        eng = self.engine()
        mtl.glossary_add("en-ur", "hi", "salam")
        mtl.glossary_add("en-ur", "yes", "haan")
        res = eng.batch(["hi", "yes", "unknown phrase"], "ur")
        self.assertEqual(res["total"], 3)
        self.assertEqual(res["ok_count"], 2)
        self.assertEqual(res["results"][2]["status"], "error")

    def test_batch_not_list(self):
        res = self.engine().batch("not-a-list", "ur")
        self.assertEqual(res["status"], "error")
        self.assertIn("list", res["reason"])

    def test_batch_limit(self):
        cfg = mtl.MTConfig(data={"limits": {"max_batch": 2}})
        mtl.reset_engine(cfg, AuditLog(self.audit_path, "okt-test"))
        mtl.glossary_add("en-ur", "x", "ex one")
        mtl.glossary_add("en-ur", "y", "ex two")
        mtl.glossary_add("en-ur", "z", "ex three")
        res = mtl.get_engine().batch(["x", "y", "z"], "ur")
        self.assertEqual(res["total"], 2)

    def test_verify_roundtrip_glossary(self):
        mtl.glossary_add("en-ur", "hello world", "salam duniya")
        mtl.glossary_add("ur-en", "salam duniya", "hello world")
        res = self.engine().verify("hello world", "ur")
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["similarity"], 1.0)
        self.assertEqual(res["pair"], "ur-en")

    def test_verify_unsupported_backpair(self):
        saved = dict(mtl._PAIRS)
        try:
            del mtl._PAIRS["ur-en"]
        finally:
            pass
        try:
            mtl.glossary_add("en-ur", "hello world", "salam duniya")
            res = self.engine().verify("hello world", "ur")
        finally:
            mtl._PAIRS.clear()
            mtl._PAIRS.update(saved)
        self.assertEqual(res["status"], "error")
        self.assertIn("back pair ur-en unsupported", res["reason"])

    def test_verify_forward_fail(self):
        res = self.engine().verify("नमस्ते दुनिया", "or")
        self.assertEqual(res["status"], "error")
        self.assertIn("forward translate fail", res["reason"])


class TestAudit(MTLayerBase):

    def test_success_row_recorded(self):
        mtl.glossary_add("en-ur", "hello world", "salam duniya")
        self.engine().translate("Hello World", "ur")
        rows = mtl.get_engine().audit.tail(10)
        self.assertTrue(any(
            r.get("tool") == "translate" and r.get("status") == "success"
            and "engine=glossary" in str(r.get("detail")) for r in rows))

    def test_fail_row_recorded(self):
        self.engine().translate("Hello there friend", "ur")
        rows = mtl.get_engine().audit.tail(10)
        self.assertTrue(any(
            r.get("tool") == "translate" and r.get("status") == "fail"
            for r in rows))

    def test_audit_never_breaks_translation(self):
        class BrokenAudit:
            def record(self, *a, **k):
                raise RuntimeError("audit kabhi break nahi karega")

            def tail(self, n=20):
                return []
        eng = mtl.MTEngine(mtl.MTConfig(), audit=BrokenAudit())
        mtl.glossary_add("en-ur", "hello world", "salam duniya")
        res = eng.translate("Hello World", "ur")
        self.assertEqual(res["status"], "ok")

    def test_human_owner_in_rows(self):
        mtl.glossary_add("en-ur", "hello world", "salam duniya")
        self.engine().translate("Hello World", "ur")
        rows = mtl.get_engine().audit.tail(5)
        self.assertEqual(rows[0].get("human_owner"), "okt-test")


class TestToolMt(MTLayerBase):

    def test_check_report(self):
        out = mtl.tool_mt("check")
        self.assertIn("MT LAYER", out)
        self.assertIn("26", out)
        self.assertIn("OFF (privacy-first)", out)

    def test_config_show_json(self):
        data = json.loads(mtl.tool_mt("config_show"))
        self.assertEqual(data["version"], mtl.__version__)
        self.assertFalse(data["cloud"])
        self.assertIn("adapters", data["config"])

    def test_pairs_json(self):
        data = json.loads(mtl.tool_mt("pairs"))
        self.assertEqual(len(data), 26)
        self.assertIn("en-ur", data)

    def test_detect_json(self):
        data = json.loads(mtl.tool_mt("detect", text="یہ ایک آزمائشی جملہ ہے"))
        self.assertEqual(data["flores"], "urd_Arab")

    def test_translate_missing_text(self):
        self.assertIn("?", mtl.tool_mt("translate"))

    def test_translate_missing_to(self):
        self.assertIn("to=", mtl.tool_mt("translate", text="hello"))

    def test_bad_batch_json(self):
        out = mtl.tool_mt("batch", text="{not-json", to="ur")
        self.assertIn("parse fail", out)

    def test_translate_cloud_off_json(self):
        data = json.loads(mtl.tool_mt("translate",
                                      text="Hello there friend", to="ur"))
        self.assertEqual(data["status"], "error")

    def test_glossary_json_cycles(self):
        out = mtl.tool_mt("glossary", text=json.dumps(
            {"add": {"pair": "en-ur", "phrase": "hello",
                     "target": "salam"}}))
        self.assertIn("OK glossary add", out)
        view = json.loads(mtl.tool_mt("glossary"))
        self.assertIn("en-ur", view["pairs"])
        out2 = mtl.tool_mt("glossary", text=json.dumps(
            {"clear": "en-ur"}))
        self.assertIn("OK glossary clear", out2)

    def test_audit_rows_output(self):
        mtl.glossary_add("en-ur", "hello world", "salam duniya")
        self.engine().translate("Hello World", "ur")
        out = mtl.tool_mt("audit", limit=5)
        self.assertIn("translate", out)

    def test_audit_empty(self):
        self.assertIn("khaali", mtl.tool_mt("audit"))

    def test_bad_op_hint(self):
        out = mtl.tool_mt("nonsense-op")
        self.assertIn("op:", out)


class TestWiring(MTLayerBase):

    def test_registry_entry(self):
        from brain import tool_registry as tr
        entry = tr.TOOLS.get("mt")
        self.assertIsNotNone(entry)
        self.assertTrue(callable(entry["func"]))
        self.assertIn("op", entry["params"])
        self.assertIn("to", entry["params"])

    def test_run_tool_check(self):
        from brain.tool_registry import run_tool
        out = run_tool("mt", op="check")
        self.assertIn("MT LAYER", out)

    def test_registry_tools_count(self):
        from brain import tool_registry as tr
        self.assertGreaterEqual(len(tr.TOOLS), 238)

    def test_metadata(self):
        self.assertEqual(mtl.__version__, "1.0.0-oktimas-port")
        self.assertEqual(mtl.__license__, "MIT")
        for name in ("MTEngine", "MTConfig", "tool_mt", "get_engine",
                     "reset_engine", "glossary_lookup", "_PAIRS"):
            self.assertIn(name, mtl.__all__)

    def test_looks_like_json_guard(self):
        self.assertTrue(mtl._looks_like_json('{"a": 1}'))
        self.assertTrue(mtl._looks_like_json('[1, 2]'))
        self.assertFalse(mtl._looks_like_json('plain translation text'))