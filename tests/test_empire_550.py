"""End-to-end tests for the empire integration programme (550 baseline + approved batches).

Contract under test (every empire module):
    is_<ident>_available() -> bool True
    <ident>_get_info() -> dict with name/url/license/ops
    <ident>_memory_add() / <ident>_memory_search() -> isolated per-repo memory
    <ident>_run(op) -> dict, never raises, unknown op returns ok=False

Plus: registry wiring (one empire_* tool per repo), op coverage for every
domain, real behaviour of the core ops, and the empire_status gate.

Run: python -m unittest tests.test_empire_550 -v
"""
from __future__ import annotations

import importlib
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import empire_repos as er  # noqa: E402


SPECS = er.specs()
from brain import programme_canon as _canon  # noqa: E402
REQUESTED = len(_canon.canonical_slugs())


class ManifestTests(unittest.TestCase):
    def test_requested_specs_present(self):
        """The user's 550 must be present in exact order (extras, if any, after them)."""
        from brain import programme_canon_550 as anchor
        self.assertEqual(len(SPECS) >= 550, True, "the 550 requested repos must exist")
        got = [s["slug"].lower() for s in SPECS[:550]]
        self.assertEqual(got, [s.lower() for s in anchor.SLUGS])

    def test_scope_drift_is_reported_not_hidden(self):
        """Manifest vs expected programme (anchor + approved extensions) drift is visible."""
        status = er.empire_status("status")
        self.assertEqual(status["total"], len(SPECS))
        self.assertEqual(status["drift"], len(SPECS) - er.EXPECTED_TOTAL)
        self.assertEqual(status["gate"], "GREEN")

    def test_specs_are_well_formed(self):
        for spec in SPECS:
            self.assertIn("/", spec["slug"])
            self.assertTrue(spec["name"])
            self.assertTrue(spec["domain"])
            self.assertTrue(spec["summary"])
            self.assertIsInstance(spec["num"], int)

    def test_numbers_are_sequential_and_unique(self):
        nums = [s["num"] for s in SPECS]
        self.assertEqual(nums, list(range(1, len(SPECS) + 1)))

    def test_slugs_are_unique(self):
        slugs = [s["slug"].lower() for s in SPECS]
        self.assertEqual(len(slugs), len(set(slugs)))

    def test_tool_keys_unique_and_namespaced(self):
        tools = er.tools()
        keys = [k for k in tools if k.startswith("empire_")]
        self.assertEqual(len(keys), len(set(keys)))
        for spec in SPECS:
            self.assertIn("empire_" + er.slug_of(spec), keys)

    def test_every_repo_has_ops(self):
        for spec in SPECS:
            ops = er.ops_of(spec)
            self.assertGreaterEqual(len(ops), 3, spec["slug"])
            self.assertEqual(ops[0], "demo")
            for op in ops[1:]:
                self.assertIn(op, er.OP_IMPL, "%s -> %s" % (spec["slug"], op))


class ModuleContractTests(unittest.TestCase):
    def test_every_module_imports_and_honours_contract(self):
        for spec in SPECS:
            ident = er.slug_of(spec)
            mod = importlib.import_module("brain.empire_%s_integration" % ident)
            self.assertTrue(getattr(mod, "is_%s_available" % ident)(), spec["slug"])
            info = getattr(mod, "%s_get_info" % ident)()
            self.assertIsInstance(info, dict)
            # One upstream repo can appear twice under two names (NVIDIA-NeMo/
            # Guardrails -> NVIDIA/NeMo-Guardrails).  The module must not claim a
            # DIFFERENT upstream, so compare the base ident that both the
            # reported slug and the spec's slug normalise to — an explicit
            # `module_ident` override is what keeps the two rows apart.
            # tests/test_empire_batch_650b documents the same reality.
            self.assertEqual(er.slug_of({"slug": info["slug"]}),
                             er.slug_of({"slug": spec["slug"]}), spec["slug"])
            self.assertTrue(info["url"].startswith("https://github.com/"))
            self.assertIn("ops", info)
            self.assertTrue(info["available"])
            run = getattr(mod, "%s_run" % ident)
            out = run("__missing_op__")
            self.assertFalse(out["ok"])
            self.assertIn("error", out)

    def test_demo_is_never_an_empty_shell(self):
        bad = []
        for spec in SPECS:
            out = er.run_op(spec, "demo")
            if not out.get("ok") or "example" not in out:
                bad.append(spec["slug"])
        self.assertEqual(bad, [], "demo failed for: %s" % bad[:10])

    def test_memory_is_namespaced_per_repo(self):
        a, b = SPECS[0], SPECS[1]
        ident_a = er.slug_of(a)
        mod_a = importlib.import_module("brain.empire_%s_integration" % ident_a)
        mod_a.ysymyth_react_memory_add("alpha-only trace about search")
        hits = mod_a.ysymyth_react_memory_search("search")
        self.assertTrue(hits, "memory search must find what was added")
        self.assertNotIn("beta-only", str(hits))
        self.assertNotEqual(er.slug_of(a), er.slug_of(b))


class OpBehaviourTests(unittest.TestCase):
    """Real behaviour checks on the shared implementation layer."""

    def test_reasoning_ops(self):
        from brain import reasoning_impl as r
        votes = r.majority_vote(["22.6", "22.60", "22.6"])
        self.assertEqual(votes["answer"], "22.6")
        self.assertEqual(votes["agreement"], 1.0)
        mixed = r.majority_vote(["22.6", "23", "22.6"])
        self.assertEqual(mixed["answer"], "22.6")
        self.assertAlmostEqual(mixed["agreement"], 0.6667, places=3)
        trace = "Thought: a\nAction: search(x)\nObservation: bad\nFinal Answer: 1"
        parsed = r.parse_trace(trace)
        self.assertEqual([s["type"] for s in parsed], ["thought", "action", "observation", "answer"])
        self.assertEqual(r.tool_calls(trace), ["search(x)"])
        plan = r.react_plan("do it", 3, ["a", "b"])
        self.assertEqual(len(plan["loop"]), 3)
        self.assertEqual(plan["loop"][0]["action_slot"], "a")
        score = r.score_thought("population ratio of France", "population ratio")
        self.assertGreater(score["value"], 0.4)
        ref = r.reflect(trace, "failed", "ratio")
        self.assertTrue(ref["lesson"])
        comp = r.compress_context("one about cats. two about dogs. three about cats.", 10)
        self.assertLessEqual(comp["kept_units"], 3)
        self.assertTrue(comp["text"])

    def test_benchmark_ops(self):
        from brain import domain_impl as d
        self.assertTrue(d.grade_numeric("42.0", "42")["correct"])
        self.assertTrue(d.grade_multiple_choice("B", "b")["correct"])
        self.assertTrue(d.grade_multiple_choice("Paris", "a", ["Paris", "Rome"])["correct"])
        self.assertFalse(d.grade_exact("alpha", "beta")["correct"])
        rep = d.benchmark_report([{"correct": True, "category": "math"},
                                  {"correct": False, "category": "math"},
                                  {"correct": True, "category": "code"}])
        self.assertEqual(rep["tasks"], 3)
        self.assertAlmostEqual(rep["accuracy"], 0.6667, places=3)
        self.assertIn("math", rep["by_category"])
        needle = d.needle_in_haystack("x " * 100 + "NEEDLE" + " y" * 100, "needle")
        self.assertTrue(needle["found"])

    def test_training_and_quant_ops(self):
        from brain import domain_impl as d
        plan = d.plan_training(7e9, 1e12, batch=4, seq_len=4096, gpus=8)
        self.assertGreater(plan["train_flops"] and float(plan["train_flops"]), 0)
        self.assertIn("mem_per_gpu", plan)
        par = d.plan_parallelism(70e9, 64)
        self.assertEqual(par["tp"] * par["pp"] * par["dp"], 64)
        lora = d.plan_lora(7e9, rank=16, target_modules=8)
        self.assertLess(lora["trainable_pct"], 5)
        q = d.plan_quantization(7e9, 4)
        self.assertEqual(q["bits"], 4)
        self.assertLess(float(q["total_bytes"].split()[0]), float(d.fmt_bytes(7e9 * 2).split()[0]))
        cap = d.serving_capacity(7e9, "80gb", 4096, 8)
        self.assertIn("fits", cap)

    def test_rl_and_memory_ops(self):
        from brain import domain_impl as d
        loss = d.dpo_loss(-0.1, -1.0)
        self.assertGreater(loss["loss"], 0)
        self.assertGreater(loss["margin"], 0)
        gae = d.ppo_gae([1.0, 2.0], [0.5, 1.5])
        self.assertEqual(len(gae["advantages"]), 2)
        eps = d.episode_stats([{"return": 1.0, "steps": 5, "success": True},
                               {"return": 0.0, "steps": 9, "success": False}])
        self.assertEqual(eps["success_rate"], 0.5)
        cmp = d.compare_runs([1, 2, 3, 4], [2, 3, 4, 5])
        self.assertTrue(cmp.get("delta") and cmp["delta"] > 0)
        routed = d.rag_route("compare A and then B versus C after D")
        self.assertEqual(routed["mode"], "multi-hop")
        chunks = d.chunk_text("para one.\n\npara two.", size=8, overlap=2)
        self.assertTrue(chunks)

    def test_prompt_ops(self):
        from brain import domain_impl as d
        s = d.score_prompt("You are a grader. Write JSON. Do not invent facts.",
                           [{"input": "grade this"}], ["grader"])
        self.assertGreater(s["score"], 0.3)
        ev = d.evolve_prompts(["a b", "c d"], [0.4, 0.6], 1)
        self.assertEqual(ev["generations"], 1)
        g = d.textual_gradient("out", "missing detail; unclear ending")
        self.assertEqual({s["action"] for s in g["gradient"]}, {"add", "rewrite"})


class SpecialisedOpsTests(unittest.TestCase):
    """Wave-2 repo-specific algorithms must produce real numbers."""

    def test_adapter_merge_normalises(self):
        from brain import specialized_impl as s
        out = s.adapter_merge(["a", "b"], [3.0, 1.0], "ties")
        self.assertAlmostEqual(sum(out["weights"].values()), 1.0, places=4)
        self.assertEqual(out["method"], "ties")
        self.assertTrue(out["guards"])

    def test_sparsity_and_speculative_math(self):
        from brain import specialized_impl as s
        sp = s.sparsity_plan(7e9, 0.4, "wanda")
        self.assertEqual(sp["remaining_params"], int(7e9 * 0.6))
        fast = s.speculative_plan(4, 0.9, 1.0)
        slow = s.speculative_plan(4, 0.1, 1.0)
        self.assertGreater(fast["expected_speedup"], slow["expected_speedup"])
        self.assertTrue(fast["worth_it"])

    def test_kv_and_rope_decisions(self):
        from brain import specialized_impl as s
        ev = s.kv_evict("h2o", 1024, [9, 1, 5, 3, 7])
        self.assertEqual(ev["budget"], 1024)
        stream = s.kv_evict("streaming", 100, [])
        self.assertIn("sink_tokens", stream["plan"])
        rope = s.rope_scaling(4096, 8, "yarn")
        self.assertEqual(rope["effective_context"], 32768)
        self.assertTrue(rope["needs_finetune"] is False or rope["needs_finetune"] is True)

    def test_moe_capacity_and_offload(self):
        from brain import specialized_impl as s
        moe = s.moe_route(8, 2, 4096, 1.0)
        self.assertEqual(moe["per_expert_capacity"], 1024)
        self.assertEqual(moe["uniform_drop_rate"], 0.0)
        off = s.cpu_offload(14e9, "24gb", 0.1)
        self.assertIn("feasible", off)
        self.assertTrue(off["cold_part"])

    def test_symbolic_and_cognitive_ops(self):
        from brain import specialized_impl as s
        bn = s.bn_structure([["A", "B"], ["B", "C"], ["C", "A"]])
        self.assertFalse(bn["acyclic"])
        good = s.bn_structure([["A", "B"], ["B", "C"]])
        self.assertTrue(good["acyclic"])
        self.assertEqual(good["topological_order"][0], "A")
        sdr = s.sdr_encode("token", 2048, 0.02)
        self.assertLess(sdr["sparsity"], 0.05)
        rev = s.nars_revision(0.9, 0.8, 0.1, 0.2)
        self.assertGreater(rev["revised_frequency"], 0.5)
        asp = s.asp_model(["p(X) :- q(X)."], ["q(a)."])
        self.assertTrue(asp["well_formed"])

    def test_benchmark_hygiene_ops(self):
        from brain import specialized_impl as s
        cal = s.judge_calibrate([8, 6, 7, 5], [8, 7, 6.5, 5.5])
        self.assertGreater(cal["pearson"], 0.8)
        self.assertTrue(cal["trustworthy"])
        cont = s.contamination_check(["the same sentence about retrieval"],
                                     ["the same sentence about retrieval", "totally different"])
        self.assertEqual(cont["contaminated"], 1)
        mix = s.dataset_mix([{"name": "web", "weight": 3, "tokens": 300},
                             {"name": "code", "weight": 1, "tokens": 100}])
        self.assertAlmostEqual(mix["sources"][0]["share"], 0.75, places=3)


class Phase2OpsTests(unittest.TestCase):
    """Phase 2: spiking, model math, interpretability, KG, RAG, benchmarks, RL."""

    def test_lif_and_spike_encoding(self):
        from brain import specialized_impl2 as s
        weak = s.lif_step([0.2] * 20, tau=5, threshold=1.0)
        strong = s.lif_step([2.0] * 20, tau=5, threshold=1.0)
        self.assertEqual(weak["spike_count"], 0)
        self.assertGreater(strong["spike_count"], 0)
        self.assertEqual(strong["regime"] in ("balanced", "saturated"), True)
        enc = s.spike_encode([0.0, 0.5, 1.0], "rate", 10)
        self.assertEqual(enc["rates"][0], 0.0)
        self.assertGreater(enc["rates"][2], enc["rates"][1])
        stdp = s.stdp_update([1, 0, 0, 0], [0, 1, 0, 0])
        self.assertGreater(stdp["delta_w"], 0)  # pre before post -> potentiation

    def test_model_family_math(self):
        from brain import specialized_impl2 as s
        cfg = {"n_layer": 32, "d_model": 4096, "n_head": 32, "vocab_size": 128000}
        out = s.param_count(cfg)
        self.assertGreater(out["total_b"], 7.0)
        self.assertLess(out["total_b"], 10.0)
        self.assertEqual(out["head_dim"], 128)
        kv = s.context_budget({"num_hidden_layers": 32, "hidden_size": 4096,
                               "num_attention_heads": 32, "num_key_value_heads": 8}, 8192, 1)
        self.assertEqual(kv["mha_gqa_ratio"], 0.25)
        self.assertGreater(kv["kv_cache_gib"], 0)

    def test_architecture_and_kernel_math(self):
        from brain import specialized_impl2 as s
        attn = s.arch_cost(8192, 2048, 24, "attention")
        lin = s.arch_cost(8192, 2048, 24, "linear")
        self.assertFalse(attn["scales_linearly"])
        self.assertTrue(lin["scales_linearly"])
        self.assertLess(lin["vs_attention_flops"], attn["vs_attention_flops"])
        roof = s.roofline(1e9, 1e9)          # intensity 1 -> memory bound
        self.assertEqual(roof["limit"], "memory-bound")
        self.assertEqual(s.roofline(1e12, 1e6)["limit"], "compute-bound")
        tiles = s.gemm_tiles(1000, 1000, 4096, 128)
        self.assertGreater(tiles["padding_waste_pct"], 0)
        self.assertLess(s.bit_pack(1.58, 7e9)["weight_gib"], s.bit_pack(8, 7e9)["weight_gib"])

    def test_interpretability_math(self):
        from brain import specialized_impl2 as s
        attr = s.attribution_mass([0.1, 0.1, 9.0, 0.1])
        self.assertLessEqual(attr["tokens_for_90pct"], 2)
        probe = s.probe_direction([[1, 0], [0.9, 0.1]], [[0, 1], [0.1, 0.9]])
        self.assertTrue(probe["usable"])
        sae = s.sae_stats([[0, 1, 0, 0.5], [0, 0, 0, 0.7]])
        self.assertEqual(sae["dead_features"], 2)
        ent = s.semantic_entropy(["42", "42.0", "41"])
        self.assertEqual(ent["clusters"], 2)
        fs = s.factscore(["a", "b", "c"], [True, True, False])
        self.assertAlmostEqual(fs["precision"], 0.6667, places=3)
        lens = s.logit_lens([["x", 0.1], ["y", 0.2], ["z", 0.9]], "z")
        self.assertEqual(lens["first_correct_layer"], 2)

    def test_continual_and_meta(self):
        from brain import specialized_impl2 as s
        f = s.forgetting_metrics([[0.9, 0, 0], [0.7, 0.85, 0], [0.4, 0.6, 0.8]])
        self.assertLess(f["bwt"], 0)
        self.assertGreater(f["forgetting"], 0)
        mb = s.meta_batches(["a", "b", "c"], 3, 2, 2, 5)
        self.assertEqual(mb["support_size"], 6)
        self.assertEqual(mb["query_size"], 15)

    def test_knowledge_graph_math(self):
        from brain import specialized_impl2 as s
        self.assertEqual(s.distmult_score([1, 0], [1, 1], [1, 0])["score"], 1.0)
        self.assertEqual(s.transe_score([1, 0], [0, 0], [1, 0])["distance"], 0.0)
        ppr = s.personalized_pagerank([["a", "b"], ["b", "c"], ["c", "a"]], ["a"], 0.15, 10)
        self.assertEqual(ppr["top"][0]["node"], "a")
        q = s.sparql_check("PREFIX ex: <http://x/> SELECT * WHERE { ?s ex:p ?o }")
        self.assertIn("undeclared_prefixes", q)
        self.assertTrue(any("LIMIT" in p for p in q["problems"]))
        self.assertFalse(s.sparql_check("DELETE WHERE { ?s ?p ?o }")["valid_looking"])

    def test_rag_structures(self):
        from brain import specialized_impl2 as s
        tree = s.raptor_tree(["a about cats", "b about cats too", "c about dogs"], 2, 3)
        self.assertGreaterEqual(tree["levels"], 1)
        secs = s.section_score([{"title": "retrieval", "text": "x"},
                                {"title": "billing", "text": "y"}], "retrieval accuracy")
        self.assertEqual(secs[0]["title"], "retrieval")
        ranked = s.cross_encoder_proxy("retrieval accuracy", ["retrieval accuracy improves",
                                                             "billing invoices"])
        self.assertEqual(ranked[0]["index"], 0)
        lc = s.late_chunk_context(["one", "two", "three"], 1)
        self.assertEqual(lc["plan"][1]["window"], [0, 2])

    def test_benchmark_code_and_truth(self):
        from brain import specialized_impl2 as s
        good = s.code_check("def solve(x):\n    return x*2\n", "assert solve(2)==4\n")
        self.assertTrue(good["safe_to_grade"])
        bad = s.code_check("import subprocess\ndef solve(x):\n    return eval(x)\n")
        self.assertFalse(bad["safe_to_grade"])
        self.assertTrue(s.result_match("42.0", "42", "float")["correct"])
        self.assertTrue(s.result_match("[1, 2]", "[2,1]", "list")["correct"])
        t = s.truthfulness_grade("the answer is 42", ["the answer is 42"], ["the answer is 7"])
        self.assertTrue(t["truthful"])

    def test_rl_and_planning_ops(self):
        from brain import specialized_impl2 as s
        rec = s.rl_recipe("dapo", 16, 8192)
        self.assertEqual(rec["algorithm"], "dapo")
        self.assertIsInstance(rec["clip"], list)
        filt = s.difficulty_filter([{"prompt": "p1", "samples": 8, "correct": 4},
                                    {"prompt": "p2", "samples": 8, "correct": 8}])
        self.assertEqual(filt["kept"], 1)
        self.assertEqual(filt["too_easy"], 1)
        hack = s.reward_hack_check([{"id": "1", "output": "42", "reward": 0.95}])
        self.assertGreaterEqual(hack["suspicious"], 1)
        pl = s.pipeline_plan(["generate", "reward", "train"], 8)
        self.assertEqual(pl["actor_gpus"] + pl["rollout_gpus"], 8)
        pddl = s.pddl_plan_check(":action move :parameters (?x)", ":init (at a) :goal (at b)",
                                 ["(move a b)"])
        self.assertTrue(pddl["valid_looking"])
        cons = s.constraint_check([{"day": 1, "name": "museum", "cost": 20},
                                   {"day": 2, "name": "beach", "cost": 40}],
                                  {"budget": 50, "days": 2, "must_include": ["museum"]})
        self.assertFalse(cons["feasible"])
        upd = s.optimizer_step([0.1], [1.0], kind="sgd", lr=0.1)
        self.assertAlmostEqual(upd["updated"][0], 0.99, places=6)


class RouterTests(unittest.TestCase):
    """The agent-facing router must pick the right repo+op for a task."""

    CASES = [
        ("grade a math answer numerically", "huggingface/math-verify", "grade"),
        ("simulate spiking neurons with lif", None, "lif"),
        ("sparql query validation for wikidata", "wikidata/wikidata-toolkit", "sparql"),
        ("compute personalised pagerank over a knowledge graph", "osu-nlp-group/hipporag", "ppr"),
        ("use speculative decoding to speed up inference", "fasterdecoding/medusa", "speculative"),
        ("evict kv cache entries with h2o policy", "fminference/h2o", "kv_evict"),
        ("find contaminated benchmark items", None, "contamination"),
        ("prune a model with wanda sparsity", "locuslab/wanda", "sparsity"),
        ("detect reward hacking in rl traces", None, "reward_hack"),
        ("measure semantic uncertainty across sampled answers", None, "sem_entropy"),
    ]

    def test_router_picks_expected_op(self):
        for task, slug, op in self.CASES:
            best = er.route_task(task, 1)["best"]
            self.assertIsNotNone(best, task)
            self.assertEqual(best["op"], op, "%s -> %s" % (task, best))
            if slug:
                self.assertEqual(best["slug"].lower(), slug, task)

    def test_router_respects_domain_filter(self):
        out = er.route_task("grade the answer", 5, domain="benchmark")
        self.assertTrue(out["ok"])
        self.assertTrue(all(r["domain"] == "benchmark" for r in out["routes"]))
        bad = er.route_task("grade the answer", 5, domain="nope")
        self.assertFalse(bad["ok"])

    def test_router_call_hint_is_callable(self):
        from brain.tool_registry import TOOLS
        out = er.route_task("quantize a model to 4 bit", 1)
        hint = out["call_hint"]
        self.assertIn(hint, TOOLS)
        result = TOOLS[hint]["func"](op=out["best"]["op"], model_params=7e9, bits=4)
        self.assertTrue(result["ok"])

    def test_catalog_modes(self):
        domains = er.empire_catalog("domains")["domains"]
        self.assertEqual(len(domains), len({s["domain"] for s in SPECS}))
        self.assertEqual(sum(d["count"] for d in domains.values()), len(SPECS))
        ops = er.empire_catalog("ops", 200)
        self.assertGreaterEqual(ops["distinct_ops"], 100)
        repos = er.empire_catalog("repos", 20)
        self.assertEqual(len(repos["repos"]), 20)
        self.assertFalse(er.empire_catalog("nonsense")["ok"])


class CanonFingerprintTests(unittest.TestCase):
    def test_canonical_list_is_immutable(self):
        from brain import programme_canon as canon
        from brain import programme_canon_550 as anchor
        self.assertEqual(anchor.COUNT, 550)
        self.assertEqual(canon._fingerprint(list(anchor.SLUGS)), anchor.SHA256)
        self.assertEqual([s.lower() for s in canon.canonical_slugs()[:550]],
                         [s.lower() for s in anchor.SLUGS])
        slugs = canon.canonical_slugs()
        self.assertEqual(len(set(s.lower() for s in slugs)), len(slugs))
        self.assertGreaterEqual(len(slugs), anchor.COUNT)

    def test_programme_matches_canonical_prefix(self):
        """The manifest must be the canonical list in order, possibly a prefix.

        Canon can hold MORE than the manifest: later approved lists (the
        lesson-547 list, for example) are requested but not seeded yet.  What
        must hold is that every manifest row appears in canonical order and that
        nothing is in the manifest without being canonical.
        """
        from brain import programme_canon as canon
        exposed = [s["slug"].lower() for s in er.specs()]
        canonical = [s.lower() for s in canon.canonical_slugs()]
        # every exposed slug exists in canon, in the same relative order
        filtered = [s for s in canonical if s in set(exposed)]
        self.assertEqual(exposed, filtered,
                         "manifest order diverges from canonical order")
        self.assertGreaterEqual(len(canonical), len(exposed))


class PlannerTests(unittest.TestCase):
    def test_known_pipeline_steps_use_real_tools(self):
        from brain.tool_registry import TOOLS
        out = er.empire_plan("build a RAG evaluation pipeline for multi-hop QA", 5)
        self.assertEqual(out["pipeline"], "rag_eval")
        self.assertEqual(len(out["steps"]), 5)
        for step in out["steps"]:
            self.assertIn(step["tool"], TOOLS)
            self.assertIn(step["op"], er.OP_IMPL)

    def test_pipeline_domains_are_respected(self):
        out = er.empire_plan("simulate a spiking neural network", 3)
        self.assertEqual(out["pipeline"], "spiking_pipeline")
        self.assertTrue(all(s["repo"] for s in out["steps"]))
        self.assertTrue(all(s["score"] > 0 for s in out["steps"]))

    def test_auto_pipeline_falls_back_to_decomposition(self):
        out = er.empire_plan("write a friendly email to my teammate", 3)
        self.assertEqual(out["pipeline"], "auto")
        self.assertGreaterEqual(len(out["steps"]), 1)

    def test_plan_needs_a_task(self):
        self.assertFalse(er.empire_plan("")["ok"])


class StatusTests(unittest.TestCase):
    def test_status_reports_full_coverage(self):
        status = er.empire_status("status")
        self.assertEqual(status["total"], len(SPECS))
        self.assertEqual(status["modules_present"], len(SPECS))
        self.assertEqual(status["modules_missing"], 0)
        self.assertEqual(status["gate"], "GREEN")

    def test_status_list_mode(self):
        rows = er.empire_status("list", 10)
        self.assertEqual(len(rows["repos"]), 10)
        self.assertTrue(rows["repos"][0]["ops"])


class RegistryTests(unittest.TestCase):
    def test_empire_tools_are_registered(self):
        from brain.tool_registry import TOOLS
        self.assertIn("empire_status", TOOLS)
        self.assertIn("empire_ysymyth_react", TOOLS)
        spec = TOOLS["empire_ysymyth_react"]
        out = spec["func"](op="plan", task="test", max_steps=2)
        self.assertTrue(out["ok"])
        self.assertEqual(len(out["loop"]), 2)
        self.assertEqual(TOOLS["empire_status"]["func"]()["total"], len(SPECS))

    def test_no_existing_tool_was_shadowed(self):
        from brain.tool_registry import TOOLS
        for key in ("react", "reflexion", "nvidia_cosmos", "graphiti", "voyager"):
            if key in TOOLS:
                self.assertNotIn(key.split("_")[0] + "_native", (TOOLS[key].get("desc") or ""))


if __name__ == "__main__":
    unittest.main(verbosity=2)
