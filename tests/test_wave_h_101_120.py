"""Wave H 101-120 native adapters + honest registry tests."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import oktimas_wave_h as wh
from brain import memory_layer as ml
from brain.all_requested_repos import all_requested_repos_status
from brain.wave_h_101_120 import REPOSITORIES, TOOL_KEYS


class WaveHProfileTests(unittest.TestCase):
    def test_exactly_20_sequential_repositories_101_120(self):
        self.assertEqual(len(REPOSITORIES), 20)
        self.assertEqual([r.number for r in REPOSITORIES], list(range(101, 121)))
        self.assertEqual(len({r.repo.lower() for r in REPOSITORIES}), 20)

    def test_every_repo_has_license_native_mapping_and_no_fake_upstream(self):
        st = wh.status()
        self.assertTrue(st["ok"])
        self.assertEqual(st["count"], 20)
        for row in st["repositories"]:
            self.assertTrue(row["name"])
            self.assertTrue(row["repo"].startswith("https://github.com/"))
            self.assertTrue(row["license"])
            self.assertTrue(row["native_mapping"])
            self.assertFalse(row["upstream_code_vendored"])
            self.assertFalse(row["full_upstream_verified"])
            self.assertTrue(row["safety"]["secrets_must_not_be_logged"])

    def test_all_requested_repos_keeps_previous_and_adds_wave_h(self):
        st = all_requested_repos_status()
        self.assertTrue(st["ok"])
        self.assertEqual(st["wave_h_101_120_count"], 20)
        self.assertEqual(st["wave_h_101_120_in_merged"], 20)
        self.assertGreaterEqual(st["total_deduplicated"], 115)
        nums = {r.get("source_number") for r in st["repositories"] if r.get("source") == "exact current user list 101-120"}
        self.assertEqual(nums, {str(n) for n in range(101, 121)})

    def test_registry_has_master_and_every_tool_key(self):
        from brain import tool_registry as tr
        self.assertIn("oktimas_wave_h", tr.TOOLS)
        self.assertIn("wave_h_status", tr.TOOLS)
        self.assertIn("wave_h_fast_downward", tr.TOOLS)
        self.assertIn("fast_downward", tr.TOOLS)  # existing preserved
        for key in TOOL_KEYS:
            if key == "fast_downward":
                continue
            self.assertIn(key, tr.TOOLS, key)

    def test_no_duplicate_tool_keys(self):
        self.assertEqual(len(TOOL_KEYS), len(set(TOOL_KEYS)))


class WaveHNativeTests(unittest.TestCase):
    def test_needle_builder_and_scorer(self):
        built = wh.needle_build("MAGIC_TOKEN", "a\nb", depth=1.0, documents=["a", "b"])
        self.assertIn("MAGIC_TOKEN", built["prompt"])
        score = wh.needle_score("MAGIC_TOKEN", "MAGIC_TOKEN", context=built["prompt"])
        self.assertEqual(score["exact_match"], 1.0)
        self.assertTrue(score["retrieval_ok"])

    def test_qa_score_hotpotqa_musique_unanswerable(self):
        self.assertEqual(wh.qa_score("The Answer", "the answer")["exact_match"], 1.0)
        self.assertGreater(wh.qa_score("partial answer", "partial answer yes")["f1"], 0.5)
        self.assertEqual(wh.qa_score("unanswerable", None)["correct_unanswerable"], True)
        self.assertEqual(wh.qa_score("x", "unanswerable")["correct_unanswerable"], False)
        sf = wh.supporting_fact_f1([["A", 1], ["B", 2]], [["A", 1], ["C", 3]])
        self.assertAlmostEqual(sf["precision"], 0.5)
        self.assertAlmostEqual(sf["recall"], 0.5)

    def test_ragtruth_and_crag_cleanroom_scorers(self):
        self.assertEqual(wh.ragtruth_score("OKTIMAS", "OKTIMAS")["hallucination_rate"], 0.0)
        self.assertGreater(wh.ragtruth_score("foo bar", "baz")["hallucination_rate"], 0.5)
        self.assertEqual(wh.crag_score("yes", "yes")["answer_f1"], 1.0)

    def test_strips_bfs_planner(self):
        domain = {
            "initial": ["a"],
            "goal": ["b"],
            "actions": [{"name": "move", "preconditions": ["a"], "effects_add": ["b"], "effects_del": ["a"]}],
        }
        res = wh.plan_strips(domain)
        self.assertTrue(res["ok"])
        self.assertEqual(res["plan"], ["move"])
        self.assertEqual(res["algorithm"], "BFS-STRIPS")
        self.assertTrue(res["optimal_for_unit_cost"])

    def test_mcts_cleanroom_demo(self):
        res = wh.mcts_demo(rollouts=64, seed=0)
        self.assertTrue(res["ok"])
        self.assertIn(res["action"], {1, 2})
        self.assertEqual(res["algorithm"], "UCB1-MCTS-clean-room")

    def test_cnf_sat(self):
        sat = wh.solve_cnf([[1, 2], [-1, 2], [1, -2], [-1, -2]])
        # (1 or 2) & (!1 or 2) & (1 or !2) & (!1 or !2) is UNSAT
        self.assertFalse(sat["sat"])
        sat2 = wh.solve_cnf([[1], [-1, 2], [2]])
        self.assertTrue(sat2["sat"])
        self.assertTrue(sat2["model"][2])

    def test_smt_lite_boolean(self):
        res = wh.smt_lite(["and", "a", ["=>", "a", "b"]], variables=["a", "b"])
        self.assertTrue(res["sat"])
        self.assertTrue(res["model"]["a"])
        self.assertTrue(res["model"]["b"])

    def test_mdp_value_iteration(self):
        res = wh.mdp_value_iteration(
            states=["s"], actions=["a"],
            transitions={"s": {"a": {"s": 1.0}}},
            rewards={"s": {"a": 1.0}},
            gamma=0.5, iterations=100,
        )
        self.assertTrue(res["ok"])
        self.assertEqual(res["policy"]["s"], "a")
        self.assertAlmostEqual(res["value"]["s"], 2.0)

    def test_dispatch_json_and_registry_safe(self):
        out = wh.handle_repo("wave_h_hotpotqa", json.dumps({"op": "native", "native_op": "score", "prediction": "x", "gold": "x"}))
        self.assertTrue(out["ok"])
        self.assertEqual(out["exact_match"], 1.0)
        self.assertFalse(wh.handle_repo("wave_h_cvc5", "not-a-command")["ok"])

    def test_upstream_requires_confirm_and_dry_run(self):
        res = wh.run_upstream("wave_h_clingo", ["clingo", "--version"], confirm=False, dry_run=False)
        self.assertTrue(res["needs_confirm"])
        self.assertFalse(res["ok"])
        dry = wh.run_upstream("wave_h_clingo", ["clingo", "--version"], confirm=True, dry_run=True)
        self.assertTrue(dry["dry_run"])
        self.assertFalse(dry["ok"])


class MemoryClearTests(unittest.TestCase):
    def test_mem_clear_requires_confirm_and_backup(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        old = ml.STATE_FILE
        self.addCleanup(setattr, ml, "STATE_FILE", old)
        ml.STATE_FILE = str(Path(tmp.name) / "memory_state.json")
        ml.mem_add("clear me", ns="x")
        self.assertIn("clear me", ml.mem_list())
        self.assertIn("no memory changed", ml.mem_clear(confirm=False))
        self.assertIn("clear me", ml.mem_list())
        self.assertIn("all memory cleared", ml.mem_clear(confirm=True))
        self.assertNotIn("clear me", ml.mem_list())
        self.assertTrue(Path(ml.STATE_FILE + ".bak").exists())


if __name__ == "__main__":
    unittest.main()
