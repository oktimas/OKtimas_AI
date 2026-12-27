"""LLMLingua layer tests — MIT native port (repo #43).

Covers tokenizer/spans, structure-aware segmentation, protected tokens,
bigram surprisal, budgeted coarse+fine compression, preservation of code /
JSON / numbers / negations, ratio guarantees, presets, explain, batch,
iterative windows, stats persistence, hash-chained redacted audit, tool
bridge, command router and thread safety.
"""
import json
import math
import os
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import llmlingua_layer as L

SAMPLE = (
    "You are an expert assistant. Please read the context carefully.\n"
    "Docker Desktop is a very useful tool that many developers use every "
    "day. It is installed on Windows by downloading the official installer. "
    "You should always enable the WSL2 backend because it is faster.\n"
    "After the installation finishes, you must restart the computer before "
    "running any container.\n"
    "```bash\n"
    "docker run --rm hello-world\n"
    "```\n"
    "Important: the maximum retry limit is 3, and do not exceed 10 containers.\n"
)

CODE_ONLY = "```python\ndef add(a, b):\n    return a + b\n```\n"


class LLMLinguaTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        p = patch.dict(os.environ, {
            "OKTIMAS_LLMLINGUA_STATE": str(self.root / "state.json"),
            "OKTIMAS_LLMLINGUA_AUDIT": str(self.root / "audit.jsonl"),
        })
        p.start()
        self.addCleanup(p.stop)
        L.reset_stats()


# ----------------------------------------------------------------- tokenizer
class TokenizerTests(LLMLinguaTestCase):
    def test_spans_are_contiguous_slices(self):
        text = "docker run --rm hello-world!"
        for token, start, end in L.tokenize_spans(text):
            self.assertEqual(text[start:end], token)

    def test_count_tokens(self):
        self.assertEqual(L.count_tokens("hello world!"), 3)

    def test_empty_text_zero(self):
        self.assertEqual(L.count_tokens(""), 0)
        self.assertEqual(L.token_texts(""), [])

    def test_punctuation_tokens(self):
        self.assertEqual(L.token_texts("a,b"), ["a", ",", "b"])

    def test_unicode(self):
        self.assertEqual(L.count_tokens("salam duniya"), 2)


class SegmentationTests(LLMLinguaTestCase):
    def test_code_fence_segments(self):
        segs = L.split_segments(CODE_ONLY)
        kinds = [s["kind"] for s in segs]
        self.assertIn("code", kinds)
        self.assertEqual(kinds.count("code"), 4)

    def test_json_line_is_data(self):
        segs = L.split_segments('{"a": 1}\n')
        self.assertEqual(segs[0]["kind"], "data")

    def test_blank_line(self):
        segs = L.split_segments("a\n\nb\n")
        self.assertIn("blank", [s["kind"] for s in segs])

    def test_heading_structure(self):
        segs = L.split_segments("## Title\nbody text.\n")
        self.assertEqual(segs[0]["kind"], "structure")

    def test_sentence_split(self):
        segs = [s for s in L.split_segments("One. Two. Three.\n")
                if s["kind"] == "prose"]
        self.assertEqual(len(segs), 3)

    def test_segments_are_contiguous(self):
        text = "a. b\n\nc\n"
        segs = L.split_segments(text)
        self.assertEqual(segs[0]["start"], 0)
        for prev, cur in zip(segs, segs[1:]):
            self.assertEqual(prev["end"], cur["start"])
        self.assertEqual(segs[-1]["end"], len(text))


class ProtectedTokenTests(LLMLinguaTestCase):
    def test_numbers(self):
        self.assertTrue(L.is_protected_token("42"))
        self.assertTrue(L.is_protected_token("3.14"))
        self.assertTrue(L.is_protected_token("$500"))

    def test_identifiers(self):
        self.assertTrue(L.is_protected_token("snake_case_name"))
        self.assertTrue(L.is_protected_token("camelCase"))

    def test_acronyms(self):
        self.assertTrue(L.is_protected_token("NASA"))

    def test_urls(self):
        self.assertTrue(L.is_protected_token("https://example.com"))

    def test_instruction_words(self):
        for word in ("must", "never", "not", "important", "ensure"):
            self.assertTrue(L.is_protected_token(word), word)

    def test_common_words_not_protected(self):
        self.assertFalse(L.is_protected_token("the"))
        self.assertFalse(L.is_protected_token("hello"))

    def test_code_kind_protected(self):
        self.assertTrue(L.is_protected_token("x", "code"))


class GapTests(LLMLinguaTestCase):
    def test_no_gap(self):
        self.assertEqual(L._gap_repr(""), "")

    def test_space_gap(self):
        self.assertEqual(L._gap_repr(" "), " ")

    def test_newline_gap_keeps_indent(self):
        self.assertEqual(L._gap_repr("\n\n  "), "\n\n  ")


class BigramTests(LLMLinguaTestCase):
    def test_common_token_lower_surprisal(self):
        lm = L.BigramLM([["the", "cat", "sat", "on", "the", "mat"]])
        self.assertLess(lm.surprisal("the", "cat"),
                        lm.surprisal("zebra", "quasar"))

    def test_probabilities_bounded(self):
        lm = L.BigramLM([["a", "b", "a", "b"]])
        for token in ("a", "b", "zzz"):
            self.assertTrue(0.0 < lm.prob("a", token) <= 1.0)

    def test_empty_model(self):
        lm = L.BigramLM([])
        self.assertGreater(lm.surprisal("<s>", "x"), 0.0)


# ------------------------------------------------------------------ compress
class CompressTests(LLMLinguaTestCase):
    def test_ratio_respected(self):
        for rate in (0.3, 0.5, 0.8):
            out = L.compress(SAMPLE, rate=rate)
            self.assertLessEqual(out["compressed_tokens"],
                                 out["origin_tokens"])
            self.assertGreaterEqual(out["ratio"], 0.0)

    def test_never_expands(self):
        out = L.compress(SAMPLE, rate=0.5)
        self.assertLessEqual(out["compressed_tokens"], out["origin_tokens"])

    def test_deterministic(self):
        first = L.compress(SAMPLE, rate=0.5)["compressed_prompt"]
        second = L.compress(SAMPLE, rate=0.5)["compressed_prompt"]
        self.assertEqual(first, second)

    def test_rate_one_identity(self):
        out = L.compress(SAMPLE, rate=1.0)
        self.assertEqual(out["compressed_prompt"], SAMPLE)
        self.assertEqual(out["ratio"], 1.0)

    def test_code_block_preserved(self):
        out = L.compress(SAMPLE, rate=0.3)
        self.assertIn("docker run --rm hello-world", out["compressed_prompt"])

    def test_numbers_preserved(self):
        text = L.compress(SAMPLE, rate=0.3)["compressed_prompt"]
        self.assertIn("3", text)
        self.assertIn("10", text)

    def test_negation_preserved(self):
        text = L.compress(SAMPLE, rate=0.3)["compressed_prompt"]
        self.assertTrue("not" in text or "never" in text)

    def test_code_only_hits_protected_floor(self):
        out = L.compress(CODE_ONLY, rate=0.2)
        self.assertIn("protected_floor", out["warnings"])
        self.assertIn("def add", out["compressed_prompt"])

    def test_rate_range_validation(self):
        with self.assertRaises(ValueError):
            L.compress(SAMPLE, rate=0.01)
        with self.assertRaises(ValueError):
            L.compress(SAMPLE, rate=2.0)

    def test_percent_rate_accepted(self):
        out = L.compress(SAMPLE, rate=50)
        self.assertAlmostEqual(out["rate"], 0.5)

    def test_empty_text_rejected(self):
        with self.assertRaises(ValueError):
            L.compress("   ")

    def test_huge_text_rejected(self):
        with self.assertRaises(ValueError):
            L.compress("a " * (L.MAX_INPUT_CHARS // 2 + 10))

    def test_unknown_preset_rejected(self):
        with self.assertRaises(ValueError):
            L.compress(SAMPLE, preset="turbo")

    def test_preset_rate_used(self):
        lite = L.compress(SAMPLE, preset="lite")
        aggressive = L.compress(SAMPLE, preset="aggressive")
        self.assertGreater(lite["compressed_tokens"],
                           aggressive["compressed_tokens"])
        self.assertEqual(lite["preset"], "lite")

    def test_max_tokens_budget(self):
        text = "the cat sat on the mat and then the cat sat on the mat again"
        out = L.compress(text, max_tokens=6)
        self.assertLessEqual(out["compressed_tokens"], 8)

    def test_protected_floor_overrides_budget(self):
        out = L.compress(SAMPLE, max_tokens=15)
        self.assertGreater(out["compressed_tokens"], 15)
        self.assertIn("protected_floor", out["warnings"])

    def test_instruction_and_question_kept(self):
        out = L.compress(SAMPLE, rate=0.4, instruction="be precise",
                         question="what is the limit?")
        self.assertIn("Instruction: be precise", out["compressed_prompt"])
        self.assertIn("Question: what is the limit?",
                      out["compressed_prompt"])

    def test_saved_cost_math(self):
        out = L.compress(SAMPLE, rate=0.5, price_per_1k=2.0)
        self.assertAlmostEqual(out["saved_cost"],
                               out["saved_tokens"] / 1000.0 * 2.0, places=6)

    def test_alignment_sorted_and_bounded(self):
        out = L.compress(SAMPLE, rate=0.5)
        spans = out["alignment"]
        self.assertTrue(spans)
        self.assertEqual(spans, sorted(spans))
        self.assertLessEqual(spans[-1][1], len(SAMPLE))

    def test_sentence_counts_sane(self):
        out = L.compress(SAMPLE, rate=0.5)
        self.assertLessEqual(out["sentences_kept"], out["sentences_total"])
        self.assertGreaterEqual(out["sentences_kept"], 1)

    def test_negation_object_kept(self):
        out = L.compress("You must never skip the backup step.", rate=0.5)
        self.assertIn("skip", out["compressed_prompt"])

    def test_output_tokens_match_kept_tokens(self):
        for rate in (0.3, 0.5, 0.8):
            out = L.compress(SAMPLE, rate=rate)
            self.assertEqual(out["compressed_tokens"], out["kept_tokens"])

    def test_no_dropped_text_reintroduced(self):
        out = L.compress(SAMPLE, rate=0.3)
        self.assertNotIn("Docker Desktop is a very useful tool",
                         out["compressed_prompt"])

    def test_kept_plus_dropped_equals_tokens(self):
        out = L.compress(SAMPLE, rate=0.5)
        self.assertEqual(out["kept_tokens"] + out["dropped_tokens"],
                         L.count_tokens(SAMPLE))

    def test_punctuation_spacing(self):
        out = L.compress("docker run hello-world, then stop.", rate=1.0)
        self.assertIn("hello-world,", out["compressed_prompt"])

    def test_newlines_preserved_for_kept_text(self):
        out = L.compress(SAMPLE, rate=0.8)
        self.assertIn("\n", out["compressed_prompt"])

    def test_urdu_supported(self):
        out = L.compress("Yeh bohat zaroori baat hai ke aap sabar karein. "
                         "Yeh doosri baat hai jo bilkul zaroori nahi hai.",
                         rate=0.5)
        self.assertTrue(out["compressed_prompt"].strip())
        self.assertLessEqual(out["compressed_tokens"], out["origin_tokens"])

    def test_idempotent_on_compressed_text(self):
        once = L.compress(SAMPLE, rate=0.5)["compressed_prompt"]
        twice = L.compress(once, rate=1.0)["compressed_prompt"]
        self.assertEqual(once, twice)

    def test_aggressive_ratio_near_target(self):
        out = L.compress(SAMPLE, rate=0.3)
        self.assertLess(out["ratio"], 0.75)


# --------------------------------------------------------------------- stats
class StatsTests(LLMLinguaTestCase):
    def test_counters_increment(self):
        L.compress(SAMPLE, rate=0.5)
        view = L.stats_view()
        self.assertEqual(view["runs"], 1)
        self.assertGreater(view["stats"]["tokens_in"], 0)
        self.assertGreater(view["stats"]["tokens_out"], 0)
        self.assertGreater(view["saved_tokens"], 0)

    def test_avg_ratio(self):
        L.compress(SAMPLE, rate=0.5)
        self.assertLessEqual(L.stats_view()["avg_ratio"], 1.0)

    def test_by_preset_counts(self):
        L.compress(SAMPLE, preset="lite")
        self.assertEqual(L.stats_view()["by_preset"].get("lite"), 1)

    def test_saved_cost_accumulates(self):
        L.compress(SAMPLE, rate=0.5, price_per_1k=1.0)
        L.compress(SAMPLE, rate=0.5, price_per_1k=1.0)
        self.assertGreater(L.stats_view()["saved_cost"], 0)

    def test_reset(self):
        L.compress(SAMPLE, rate=0.5)
        L.reset_stats()
        self.assertEqual(L.stats_view()["runs"], 0)

    def test_state_persists(self):
        L.compress(SAMPLE, rate=0.5)
        self.assertTrue(Path(os.environ["OKTIMAS_LLMLINGUA_STATE"]).exists())

    def test_corrupt_state_survivable(self):
        Path(os.environ["OKTIMAS_LLMLINGUA_STATE"]).write_text("{bad",
                                                               encoding="utf-8")
        self.assertEqual(L.stats_view()["runs"], 0)


# ------------------------------------------------------------------- explain
class ExplainTests(LLMLinguaTestCase):
    def test_segments_listed(self):
        out = L.explain(SAMPLE, rate=0.5)
        self.assertTrue(out["segments"])
        kinds = {row["kind"] for row in out["segments"]}
        self.assertIn("code", kinds)

    def test_target_tokens(self):
        out = L.explain("one two three four.", rate=0.5)
        self.assertEqual(out["target_tokens"],
                         max(1, int(math.ceil(out["origin_tokens"] * 0.5))))

    def test_target_is_positive(self):
        self.assertGreater(L.explain(SAMPLE, rate=0.3)["target_tokens"], 0)

    def test_preview_masks_secrets(self):
        out = L.explain("my key sk-abcdefghijklmnop is here.")
        previews = " ".join(row["preview"] for row in out["segments"])
        self.assertNotIn("abcdefghij", previews)

    def test_protected_block_flag(self):
        out = L.explain(CODE_ONLY, rate=0.5)
        self.assertTrue(any(row["protected_block"] for row in out["segments"]))


# -------------------------------------------------------- batch / iterative
class BatchTests(LLMLinguaTestCase):
    def test_batch_totals(self):
        out = L.compress_batch([SAMPLE, "short text here."], rate=0.5)
        self.assertEqual(out["items"], 2)
        self.assertGreater(out["origin_tokens"], 0)
        self.assertLessEqual(out["compressed_tokens"], out["origin_tokens"])

    def test_batch_empty(self):
        out = L.compress_batch([], rate=0.5)
        self.assertEqual(out["items"], 0)

    def test_iterative_long_text(self):
        text = " ".join(f"Sentence number {i} explains a routine step."
                        for i in range(120))
        out = L.iterative_compress(text, rate=0.4, window=10)
        self.assertGreater(out["windows"], 1)
        self.assertLess(out["compressed_tokens"], out["origin_tokens"])

    def test_iterative_short_text_falls_back(self):
        out = L.iterative_compress("one short sentence.")
        self.assertIn("compressed_prompt", out)


# -------------------------------------------------------------- demo / bench
class DemoBenchTests(LLMLinguaTestCase):
    def test_demo_checks(self):
        data = L.demo()
        self.assertTrue(data["checks"]["deterministic"])
        self.assertTrue(data["checks"]["keeps_code_block"])
        self.assertTrue(data["checks"]["keeps_negation"])
        self.assertTrue(data["checks"]["keeps_number_limits"])
        self.assertTrue(data["checks"]["never_expands"])

    def test_demo_rates(self):
        data = L.demo()
        self.assertEqual(set(data["by_rate"]), {"0.3", "0.5", "0.8"})

    def test_bench(self):
        data = L.bench(1200)
        self.assertEqual(data["chars"], 1200)
        self.assertTrue(data["by_rate"]["0.5"]["ms"] >= 0)


# --------------------------------------------------------------- tool/router
class ToolTests(LLMLinguaTestCase):
    def test_check_view(self):
        self.assertIn("LLMLINGUA LAYER", L.tool_llmlingua("check"))

    def test_tokens_op(self):
        out = json.loads(L.tool_llmlingua("tokens", text="a b c")[2:])
        self.assertEqual(out["tokens"], 3)

    def test_compress_op(self):
        out = json.loads(L.tool_llmlingua("compress", text=SAMPLE, rate=0.5)[2:])
        self.assertIn("compressed_prompt", out)
        self.assertLessEqual(out["compressed_tokens"], out["origin_tokens"])

    def test_compress_without_text(self):
        self.assertTrue(L.tool_llmlingua("compress").startswith("❌"))

    def test_explain_op(self):
        out = json.loads(L.tool_llmlingua("explain", text=SAMPLE)[2:])
        self.assertIn("segments", out)

    def test_batch_bad_payload(self):
        self.assertTrue(L.tool_llmlingua("batch", text="not json").startswith("❌"))

    def test_presets_op(self):
        out = json.loads(L.tool_llmlingua("presets"))
        self.assertIn("balanced", out["presets"])

    def test_stats_op(self):
        self.assertIn("stats", json.loads(L.tool_llmlingua("stats")))

    def test_unknown_op(self):
        self.assertTrue(L.tool_llmlingua("bogus").startswith("❌"))

    def test_command_compress(self):
        out = L.handle_llmlingua_command(f"llmlingua compress 0.5 {SAMPLE}")
        self.assertTrue(out.startswith("✅"))

    def test_command_tokens(self):
        out = L.handle_llmlingua_command("llmlingua tokens hello world")
        self.assertIn('"tokens": 2', out)

    def test_command_ignores_other_text(self):
        self.assertIsNone(L.handle_llmlingua_command("compress this file"))

    def test_command_unknown_sub(self):
        self.assertTrue(L.handle_llmlingua_command(
            "llmlingua whatever").startswith("❌"))

    def test_info_shape(self):
        info = L.llmlingua_get_info()
        self.assertTrue(info["available"])
        self.assertIn("compress", info["capabilities"])


# -------------------------------------------------------------------- audit
class AuditTests(LLMLinguaTestCase):
    def test_chain_ok(self):
        L.compress(SAMPLE, rate=0.5)
        self.assertTrue(L.verify_audit()["ok"])

    def test_tamper_detected(self):
        L.compress(SAMPLE, rate=0.5)
        path = L.audit_path()
        lines = path.read_text(encoding="utf-8").splitlines()
        rec = json.loads(lines[0])
        rec["fields"]["rate"] = 0.99
        lines[0] = json.dumps(rec)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.assertFalse(L.verify_audit()["ok"])

    def test_prompt_text_never_logged(self):
        L.compress(SAMPLE, rate=0.5)
        text = L.audit_path().read_text(encoding="utf-8")
        self.assertNotIn("Docker Desktop is a very useful tool", text)

    def test_audit_tail(self):
        L.compress(SAMPLE, rate=0.5)
        self.assertTrue(L.audit_tail(5))

    def test_secret_masked_in_audit(self):
        L.compress("api_key=supersecret123 and some more text here.", rate=0.5)
        text = L.audit_path().read_text(encoding="utf-8")
        self.assertNotIn("supersecret", text)


class ThreadTests(LLMLinguaTestCase):
    def test_concurrent_compress(self):
        errors = []

        def worker(i):
            try:
                for _ in range(5):
                    L.compress(f"worker {i} compresses the same paragraph "
                               f"about docker install steps {i}.", rate=0.5)
            except Exception as exc:               # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=worker, args=(i,))
                   for i in range(6)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(errors, [])
        self.assertEqual(L.stats_view()["runs"], 30)


if __name__ == "__main__":
    unittest.main(verbosity=2)
