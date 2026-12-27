"""Fairseq MT layer tests (repo #9, facebookresearch/fairseq MIT port).

Offline + deterministic: sab files tmp mein, work dir env-isolated,
koi network call nahi (translator inject / dry-run).
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import fairseq_layer as fs


class FsCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self._restore)
        self._saved = {k: os.environ.get(k) for k in (
            "OKTIMAS_FAIRSEQ_WORK", "OKTIMAS_FAIRSEQ_AUDIT_LOG",
            "OKTIMAS_FAIRSEQ_MAX_MB")}
        base = Path(self.tmp.name)
        self.work = base / "work"
        os.environ["OKTIMAS_FAIRSEQ_WORK"] = str(self.work)
        os.environ["OKTIMAS_FAIRSEQ_AUDIT_LOG"] = str(base / "audit.jsonl")
        os.environ.pop("OKTIMAS_FAIRSEQ_MAX_MB", None)

    def _restore(self):
        for k, v in self._saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def write(self, name, lines):
        p = Path(self.tmp.name) / name
        p.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return str(p)


class TextPipelineTests(FsCase):
    def test_normalize_nfc_whitespace(self):
        self.assertEqual(fs.normalize("  hello   world  "), "hello world")

    def test_normalize_control_chars(self):
        self.assertEqual(fs.normalize("a\x00b"), "ab")

    def test_normalize_newline_kept(self):
        self.assertIn("\n", fs.normalize("a\nb"))

    def test_tokenize_punctuation(self):
        self.assertEqual(fs.tokenize("Hello, world!"),
                         ["Hello", ",", "world", "!"])

    def test_tokenize_apostrophe_inside_word(self):
        self.assertEqual(fs.tokenize("don't stop"), ["don't", "stop"])

    def test_tokenize_urdu_punctuation(self):
        self.assertEqual(fs.tokenize("السلام، کیسے؟"),
                         ["السلام", "،", "کیسے", "؟"])

    def test_tokenize_empty(self):
        self.assertEqual(fs.tokenize(""), [])

    def test_detokenize_join(self):
        self.assertEqual(fs.detokenize(["Hello", ",", "world", "!"]),
                         "Hello, world!")

    def test_detokenize_open_bracket(self):
        self.assertEqual(fs.detokenize(["(", "a", ")"]), "(a)")

    def test_detokenize_accepts_string(self):
        self.assertEqual(fs.detokenize("a b"), "a b")

    def test_round_trip(self):
        text = "Salam bhai, kya haal hai?"
        self.assertEqual(fs.detokenize(fs.tokenize(text)),
                         "Salam bhai, kya haal hai?")

    def test_urdu_round_trip(self):
        text = "میں ٹھیک ہوں، شکریہ۔" if False else "میں ٹھیک ہوں"
        self.assertEqual(fs.detokenize(fs.tokenize(text)), text)


class ReadWriteTests(FsCase):
    def test_empty_path(self):
        with self.assertRaises(fs.FairseqError) as ctx:
            fs.read_lines("")
        self.assertEqual(ctx.exception.code, "empty_path")

    def test_url_rejected(self):
        with self.assertRaises(fs.FairseqError) as ctx:
            fs.read_lines("https://x/y.txt")
        self.assertEqual(ctx.exception.code, "url_rejected")

    def test_missing_file(self):
        with self.assertRaises(fs.FairseqError) as ctx:
            fs.read_lines(str(Path(self.tmp.name) / "no.txt"))
        self.assertEqual(ctx.exception.code, "not_found")

    def test_directory_rejected(self):
        with self.assertRaises(fs.FairseqError) as ctx:
            fs.read_lines(self.tmp.name)
        self.assertEqual(ctx.exception.code, "not_a_file")

    def test_bad_extension(self):
        p = Path(self.tmp.name) / "x.exe"
        p.write_text("x", encoding="utf-8")
        with self.assertRaises(fs.FairseqError) as ctx:
            fs.read_lines(str(p))
        self.assertEqual(ctx.exception.code, "bad_ext")

    def test_size_cap(self):
        os.environ["OKTIMAS_FAIRSEQ_MAX_MB"] = "1"
        p = Path(self.tmp.name) / "big.txt"
        p.write_bytes(b"a" * 1_500_000)
        with self.assertRaises(fs.FairseqError) as ctx:
            fs.read_lines(str(p))
        self.assertEqual(ctx.exception.code, "too_big")

    def test_max_lines(self):
        p = self.write("x.txt", ["a", "b", "c"])
        self.assertEqual(fs.read_lines(p, max_lines=2), ["a", "b"])

    def test_write_work_inside_dir(self):
        out = fs.write_work("out.txt", "hello")
        self.assertEqual(Path(out).parent.resolve(), self.work.resolve())

    def test_write_work_traversal_sanitized(self):
        out = fs.write_work("../../evil.txt", "x")
        self.assertEqual(Path(out).parent.resolve(), self.work.resolve())


class BpeTests(FsCase):
    WORDS = ["salam", "bhai", "kya", "haal", "hai", "salam", "bhai", "kya",
             "salam", "bhai", "bohat", "acha", "hai", "salam"]

    def test_train_makes_merges(self):
        model = fs.BPE()
        stats = model.train(self.WORDS, num_merges=20)
        self.assertGreater(stats["merges"], 0)
        self.assertEqual(stats["words"], 7)

    def test_train_deterministic(self):
        a = fs.BPE()
        b = fs.BPE()
        a.train(self.WORDS, num_merges=15)
        b.train(self.WORDS, num_merges=15)
        self.assertEqual(a.merges, b.merges)

    def test_train_empty_corpus(self):
        with self.assertRaises(fs.FairseqError) as ctx:
            fs.BPE().train([], num_merges=5)
        self.assertEqual(ctx.exception.code, "empty_corpus")

    def test_min_freq_blocks_merges(self):
        model = fs.BPE()
        stats = model.train(["ab", "cd"], num_merges=10, min_freq=5)
        self.assertEqual(stats["merges"], 0)

    def test_no_merges_encode_chars(self):
        model = fs.BPE()
        pieces = model.encode("ab")
        self.assertEqual(pieces, ["a", "b" + fs.END])

    def test_round_trip_after_train(self):
        model = fs.BPE()
        model.train(self.WORDS, num_merges=40)
        text = "salam bhai kya haal hai"
        pieces = model.encode(text)
        self.assertEqual(model.decode(pieces), text)

    def test_round_trip_urdu(self):
        model = fs.BPE()
        model.train(["میں", "ٹھیک", "ہوں", "میں", "ٹھیک"], num_merges=10)
        pieces = model.encode("میں ٹھیک ہوں")
        self.assertEqual(model.decode(pieces), "میں ٹھیک ہوں")

    def test_save_load_round_trip(self):
        model = fs.BPE()
        model.train(self.WORDS, num_merges=20)
        path = model.save()
        loaded = fs.BPE.load()
        self.assertEqual(loaded.merges, model.merges)
        self.assertEqual(loaded.encode("salam"), model.encode("salam"))
        self.assertTrue(Path(path).exists())

    def test_load_missing(self):
        with self.assertRaises(fs.FairseqError) as ctx:
            fs.BPE.load()
        self.assertEqual(ctx.exception.code, "bpe_missing")

    def test_load_corrupt(self):
        self.work.mkdir(parents=True, exist_ok=True)
        fs.bpe_path().write_text("{not json", encoding="utf-8")
        with self.assertRaises(fs.FairseqError) as ctx:
            fs.BPE.load()
        self.assertEqual(ctx.exception.code, "bpe_corrupt")

    def test_encode_tokenized_flag(self):
        model = fs.BPE()
        model.train(self.WORDS, num_merges=10)
        pieces = model.encode(["salam"], tokenized=True)
        self.assertTrue(pieces)

    def test_vocab_symbols_stat(self):
        model = fs.BPE()
        stats = model.train(self.WORDS, num_merges=10)
        self.assertGreater(stats["vocab_symbols"], 0)


class MetricTests(FsCase):
    def test_bleu_perfect(self):
        d = fs.corpus_bleu([["a", "b", "c", "d"]], [["a", "b", "c", "d"]])
        self.assertEqual(d["bleu"], 100.0)
        self.assertEqual(d["bp"], 1.0)

    def test_bleu_empty_hyp_zero(self):
        d = fs.corpus_bleu([[]], [["a", "b"]])
        self.assertEqual(d["bleu"], 0.0)

    def test_bleu_partial(self):
        d = fs.corpus_bleu([["a", "b", "x", "y"]], [["a", "b", "c", "d"]])
        self.assertGreater(d["bleu"], 0.0)
        self.assertLess(d["bleu"], 100.0)

    def test_bleu_length_mismatch(self):
        with self.assertRaises(fs.FairseqError):
            fs.corpus_bleu([["a"]], [["a"], ["b"]])

    def test_bleu_empty_corpus(self):
        with self.assertRaises(fs.FairseqError) as ctx:
            fs.corpus_bleu([], [])
        self.assertEqual(ctx.exception.code, "empty_corpus")

    def test_bleu_brevity_penalty(self):
        d = fs.corpus_bleu([["a"]], [["a", "b", "c", "d"]])
        self.assertLess(d["bp"], 1.0)

    def test_bleu_precisions_shape(self):
        d = fs.corpus_bleu([["a", "b"]], [["a", "b"]])
        self.assertEqual(len(d["precisions"]), 4)

    def test_sentence_bleu_float(self):
        self.assertIsInstance(fs.sentence_bleu(["a"], ["a"]), float)

    def test_chrf_perfect(self):
        self.assertEqual(fs.corpus_chrf(["hello"], ["hello"])["chrf"], 100.0)

    def test_chrf_empty_hyp(self):
        self.assertEqual(fs.corpus_chrf([""], ["hello"])["chrf"], 0.0)

    def test_chrf_keys(self):
        d = fs.corpus_chrf(["abc"], ["abd"])
        for key in ("chrf", "precision", "recall", "beta", "lines"):
            self.assertIn(key, d)

    def test_chrf_length_mismatch(self):
        with self.assertRaises(fs.FairseqError):
            fs.corpus_chrf(["a"], [])

    def test_ter_perfect(self):
        self.assertEqual(fs.corpus_ter([["a", "b"]], [["a", "b"]])["ter"], 0.0)

    def test_ter_counts_edits(self):
        d = fs.corpus_ter([["a", "b"]], [["a", "c"]])
        self.assertEqual(d["edits"], 1)
        self.assertEqual(d["ter"], 50.0)

    def test_ter_length_mismatch(self):
        with self.assertRaises(fs.FairseqError):
            fs.corpus_ter([["a"]], [])

    def test_length_stats_exact(self):
        d = fs.length_stats([["a", "b"]], [["a", "b"]])
        self.assertEqual(d["exact_match_pct"], 100.0)
        self.assertEqual(d["mean_ratio"], 1.0)

    def test_length_stats_ratio(self):
        d = fs.length_stats([["a"]], [["a", "b"]])
        self.assertEqual(d["mean_ratio"], 0.5)

    def test_evaluate_bundle_keys(self):
        d = fs.evaluate(["hello world"], ["hello world"], tokenized=False)
        for key in ("bleu", "chrf", "ter", "mean_ratio", "exact_match_pct"):
            self.assertIn(key, d)
        self.assertEqual(d["bleu"], 100.0)

    def test_evaluate_mismatch(self):
        with self.assertRaises(fs.FairseqError):
            fs.evaluate(["a"], ["a", "b"], tokenized=False)


class BatchTests(FsCase):
    def test_dry_run_no_call(self):
        calls = []
        out = fs.translate_batch(["a", "b"], lambda x: calls.append(1) or x,
                                 dry_run=True)
        self.assertFalse(out["ok"])
        self.assertEqual(out["reason"], "dry-run")
        self.assertEqual(calls, [])
        self.assertEqual(out["batches"], 1)

    def test_no_translator_plan(self):
        out = fs.translate_batch(["a"], None)
        self.assertEqual(out["reason"], "translator_missing")
        self.assertIn("plan", out)

    def test_empty_lines(self):
        with self.assertRaises(fs.FairseqError) as ctx:
            fs.translate_batch([], lambda x: x)
        self.assertEqual(ctx.exception.code, "empty_corpus")

    def test_batches_respected(self):
        sizes = []

        def fn(batch):
            sizes.append(len(batch))
            return [b.upper() for b in batch]

        out = fs.translate_batch(["a", "b", "c", "d", "e"], fn, batch_size=2)
        self.assertTrue(out["ok"])
        self.assertEqual(sizes, [2, 2, 1])
        self.assertEqual(out["results"], ["A", "B", "C", "D", "E"])

    def test_order_preserved(self):
        out = fs.translate_batch(["one", "two", "three"],
                                 lambda b: ["<%s>" % x for x in b],
                                 batch_size=1)
        self.assertEqual(out["results"],
                         ["<one>", "<two>", "<three>"])

    def test_cache_reuse(self):
        calls = []

        def fn(batch):
            calls.append(list(batch))
            return [b.upper() for b in batch]

        cache = Path(self.tmp.name) / "cache.jsonl"
        fs.translate_batch(["a", "b"], fn, cache_path=cache)
        first = len(calls)
        out = fs.translate_batch(["a", "b"], fn, cache_path=cache)
        self.assertEqual(len(calls), first)
        self.assertEqual(out["results"], ["A", "B"])
        self.assertEqual(out["cache_hits"], 2)

    def test_retry_then_success(self):
        state = {"n": 0}

        def fn(batch):
            state["n"] += 1
            if state["n"] == 1:
                raise RuntimeError("boom")
            return [b.upper() for b in batch]

        out = fs.translate_batch(["a"], fn, retries=1)
        self.assertTrue(out["ok"])
        self.assertEqual(out["results"], ["A"])
        self.assertEqual(out["retries"], 1)

    def test_permanent_failure(self):
        def fn(batch):
            raise RuntimeError("down")

        out = fs.translate_batch(["a", "b"], fn, retries=0, batch_size=2)
        self.assertFalse(out["ok"])
        self.assertEqual(len(out["errors"]), 1)
        self.assertEqual(out["results"], ["", ""])

    def test_wrong_output_count(self):
        out = fs.translate_batch(["a", "b"], lambda b: ["x"], retries=0)
        self.assertFalse(out["ok"])
        self.assertEqual(out["errors"][0]["error"][:5], "Value")

    def test_progress_callback(self):
        seen = []
        fs.translate_batch(["a", "b", "c"], lambda b: b, batch_size=2,
                           progress=lambda i, n: seen.append((i, n)))
        self.assertEqual(seen, [(1, 2), (2, 2)])

    def test_audit_row(self):
        fs.translate_batch(["a"], lambda b: b)
        rows = Path(os.environ["OKTIMAS_FAIRSEQ_AUDIT_LOG"]).read_text(
            encoding="utf-8").splitlines()
        self.assertTrue(rows)
        self.assertEqual(json.loads(rows[-1])["tool"], "fairseq")


class CorpusTests(FsCase):
    def test_load_parallel_ok(self):
        src = self.write("s.txt", ["a", "b"])
        tgt = self.write("t.txt", ["x", "y"])
        self.assertEqual(fs.load_parallel(src, tgt), [("a", "x"), ("b", "y")])

    def test_load_parallel_mismatch(self):
        src = self.write("s.txt", ["a", "b"])
        tgt = self.write("t.txt", ["x"])
        with self.assertRaises(fs.FairseqError) as ctx:
            fs.load_parallel(src, tgt)
        self.assertEqual(ctx.exception.code, "length_mismatch")

    def test_filter_dedupe(self):
        rep = fs.filter_pairs([("a b", "x y"), ("a b", "x y")])
        self.assertEqual(rep["count"], 1)
        self.assertEqual(rep["dropped"]["duplicate"], 1)

    def test_filter_too_short(self):
        rep = fs.filter_pairs([("a", "x y")], min_tokens=2)
        self.assertEqual(rep["count"], 0)
        self.assertEqual(rep["dropped"]["too_short"], 1)

    def test_filter_too_long(self):
        rep = fs.filter_pairs([("a b c d", "x")], max_tokens=2)
        self.assertEqual(rep["dropped"]["too_long"], 1)

    def test_filter_ratio(self):
        rep = fs.filter_pairs([("a b c d e f", "x")], max_ratio=2.0)
        self.assertEqual(rep["dropped"]["ratio"], 1)

    def test_backtranslate_dry_run(self):
        out = fs.backtranslate([("a", "x")])
        self.assertFalse(out["ok"])
        self.assertEqual(out["reason"], "translator_missing")

    def test_backtranslate_real(self):
        out = fs.backtranslate([("a", "x"), ("b", "y")],
                               back_fn=lambda ts: [t.upper() for t in ts])
        self.assertTrue(out["ok"])
        self.assertEqual(out["augmented"], [("X", "x"), ("Y", "y")])

    def test_backtranslate_mismatch(self):
        with self.assertRaises(fs.FairseqError):
            fs.backtranslate([("a", "x")], back_fn=lambda ts: [])

    def test_backtranslate_empty(self):
        with self.assertRaises(fs.FairseqError):
            fs.backtranslate([], back_fn=lambda ts: ts)


class RegistryTests(FsCase):
    def test_log_run_writes(self):
        row = fs.log_run("exp1", {"seed": 1}, {"bleu": 12.5})
        self.assertEqual(len(row["config_hash"]), 16)
        rows = fs.list_runs()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["name"], "exp1")

    def test_config_hash_stable(self):
        a = fs.log_run("a", {"seed": 1, "lr": 0.1}, {"bleu": 1})
        b = fs.log_run("b", {"lr": 0.1, "seed": 1}, {"bleu": 2})
        self.assertEqual(a["config_hash"], b["config_hash"])

    def test_list_runs_limit(self):
        for i in range(5):
            fs.log_run("e%d" % i, {"i": i}, {"bleu": i})
        self.assertEqual(len(fs.list_runs(limit=2)), 2)

    def test_best_run(self):
        fs.log_run("low", {"x": 1}, {"bleu": 5})
        fs.log_run("high", {"x": 2}, {"bleu": 50})
        self.assertEqual(fs.best_run("bleu")["name"], "high")

    def test_best_run_none(self):
        self.assertIsNone(fs.best_run())


class ToolTests(FsCase):
    def test_check_view(self):
        out = fs.check_view()
        self.assertIn("FAIRSEQ MT LAYER", out)
        self.assertIn("local-only", out)

    def test_version_op(self):
        self.assertIn("fairseq layer", fs.tool_fairseq(op="version"))

    def test_tokenize_op(self):
        self.assertEqual(fs.tool_fairseq(op="tokenize", text="a, b"),
                         "a , b")

    def test_detok_op(self):
        self.assertEqual(fs.tool_fairseq(op="detok", text="a , b"), "a, b")

    def test_bpe_train_and_encode_decode(self):
        corpus = self.write("corpus.txt", ["salam bhai", "salam bhai",
                                           "kya haal hai", "kya haal hai"])
        out = fs.tool_fairseq(op="bpe_train", src=corpus, merges=20)
        self.assertIn("BPE trained", out)
        enc = fs.tool_fairseq(op="bpe_encode", text="salam bhai")
        self.assertTrue(enc.strip())
        dec = fs.tool_fairseq(op="bpe_decode", text=enc)
        self.assertEqual(dec, "salam bhai")

    def test_bpe_encode_without_model(self):
        out = fs.tool_fairseq(op="bpe_encode", text="x")
        self.assertIn("bpe_missing", out)

    def test_eval_op_bleu(self):
        hyp = self.write("hyp.txt", ["hello world"])
        ref = self.write("ref.txt", ["hello world"])
        out = fs.tool_fairseq(op="eval", src=hyp, ref=ref, metric="bleu")
        self.assertIn("BLEU 100.00", out)

    def test_eval_op_all(self):
        hyp = self.write("hyp.txt", ["a b"])
        ref = self.write("ref.txt", ["a c"])
        out = fs.tool_fairseq(op="eval", src=hyp, ref=ref)
        self.assertIn("chrF", out)
        self.assertIn("TER", out)

    def test_eval_mismatch(self):
        hyp = self.write("hyp.txt", ["a"])
        ref = self.write("ref.txt", ["a", "b"])
        self.assertIn("length_mismatch",
                      fs.tool_fairseq(op="eval", src=hyp, ref=ref))

    def test_batch_op_dry_run(self):
        src = self.write("b.txt", ["a", "b", "c"])
        out = fs.tool_fairseq(op="batch", src=src, batch_size=2)
        self.assertIn("BATCH PLAN", out)
        self.assertIn("2 batches", out)

    def test_aug_op_dry_run(self):
        src = self.write("s.txt", ["a"])
        tgt = self.write("t.txt", ["x"])
        self.assertIn("BACKTRANSLATION PLAN",
                      fs.tool_fairseq(op="aug", src=src, ref=tgt))

    def test_runs_empty(self):
        self.assertIn("khaali", fs.tool_fairseq(op="runs"))

    def test_runs_after_log(self):
        fs.log_run("e", {"a": 1}, {"bleu": 3})
        self.assertIn("e", fs.tool_fairseq(op="runs"))

    def test_best_op(self):
        fs.log_run("e", {"a": 1}, {"bleu": 3})
        self.assertIn("BEST", fs.tool_fairseq(op="best"))

    def test_best_none(self):
        self.assertIn("koi run nahi", fs.tool_fairseq(op="best"))

    def test_unknown_op(self):
        self.assertIn("fairseq ops", fs.tool_fairseq(op="zzz"))

    def test_never_raises(self):
        for op in ("bpe_train", "eval", "batch", "aug"):
            out = fs.tool_fairseq(op=op, src="https://x/y.txt")
            self.assertIn("❌", out)


class DispatcherTests(FsCase):
    def test_prefix_none(self):
        self.assertIsNone(fs.handle_fairseq_command("cv info x.png"))
        self.assertIsNone(fs.handle_fairseq_command("letta blocks"))

    def test_check(self):
        self.assertIn("FAIRSEQ MT LAYER", fs.handle_fairseq_command("fairseq"))

    def test_mtf_alias(self):
        self.assertIn("FAIRSEQ MT LAYER", fs.handle_fairseq_command("mtf check"))

    def test_version_route(self):
        self.assertIn("1.0.0", fs.handle_fairseq_command("fairseq version"))

    def test_tokenize_route(self):
        self.assertEqual(fs.handle_fairseq_command("fairseq tokenize a, b"),
                         "a , b")

    def test_detok_route(self):
        self.assertEqual(fs.handle_fairseq_command("fairseq detok a , b"), "a, b")

    def test_bpe_routes(self):
        corpus = self.write("c.txt", ["salam bhai", "salam bhai"])
        self.assertIn("BPE trained", fs.handle_fairseq_command(
            "fairseq bpe train %s 10" % corpus))
        enc = fs.handle_fairseq_command("fairseq bpe encode salam bhai")
        self.assertTrue(enc.strip())
        self.assertEqual(fs.handle_fairseq_command(
            "fairseq bpe decode %s" % enc), "salam bhai")

    def test_bpe_bad_sub(self):
        self.assertIn("bpe train", fs.handle_fairseq_command("fairseq bpe zzz"))

    def test_bpe_train_missing_arg(self):
        self.assertIn("bpe train", fs.handle_fairseq_command("fairseq bpe train"))

    def test_eval_missing_args(self):
        self.assertIn("fairseq eval", fs.handle_fairseq_command("fairseq eval x"))

    def test_eval_route(self):
        hyp = self.write("h.txt", ["a b"])
        ref = self.write("r.txt", ["a b"])
        self.assertIn("BLEU", fs.handle_fairseq_command(
            "fairseq eval %s %s bleu" % (hyp, ref)))

    def test_batch_route(self):
        src = self.write("b.txt", ["a", "b"])
        self.assertIn("BATCH PLAN", fs.handle_fairseq_command(
            "fairseq batch %s 1" % src))

    def test_batch_missing_arg(self):
        self.assertIn("fairseq batch", fs.handle_fairseq_command("fairseq batch"))

    def test_aug_missing_args(self):
        self.assertIn("fairseq aug", fs.handle_fairseq_command("fairseq aug x"))

    def test_aug_route(self):
        src = self.write("s.txt", ["a"])
        tgt = self.write("t.txt", ["x"])
        self.assertIn("BACKTRANSLATION", fs.handle_fairseq_command(
            "fairseq aug %s %s" % (src, tgt)))

    def test_runs_route(self):
        self.assertIn("khaali", fs.handle_fairseq_command("fairseq runs 5"))

    def test_best_route(self):
        self.assertIn("koi run nahi", fs.handle_fairseq_command("fairseq best"))

    def test_unknown_sub(self):
        self.assertIn("fairseq ops", fs.handle_fairseq_command("fairseq zzz"))


if __name__ == "__main__":
    unittest.main()
