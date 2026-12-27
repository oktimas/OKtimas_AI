# -*- coding: utf-8 -*-
"""Tests for the PTAN clean-room adapter (Shmuma/ptan).

Covers selectors, epsilon schedule, returns/GAE, replay buffers (plain +
prioritised), experience source, torch agents, tool ops and registry wiring.
"""
import json
import math
import os
import random
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import ptan_integration as ptan


class SelectorTests(unittest.TestCase):
    def test_argmax_and_epsilon_greedy(self):
        scores = [[0.1, 0.9, 0.0], [0.8, 0.2, 0.5]]
        self.assertEqual(ptan.argmax_actions(scores), [1, 0])
        self.assertEqual(ptan.epsilon_greedy_actions(scores, 0.0), [1, 0])
        for _ in range(5):
            acts = ptan.epsilon_greedy_actions(scores, 1.0, random.Random(7))
            self.assertTrue(all(0 <= a < 3 for a in acts))
            self.assertEqual(len(acts), 2)
        with self.assertRaises(ValueError):
            ptan.epsilon_greedy_actions(scores, 1.5)
        with self.assertRaises(ValueError):
            ptan.argmax_actions([])

    def test_epsilon_schedule(self):
        self.assertAlmostEqual(ptan.epsilon_at(0, 1.0, 0.05, 1000), 1.0)
        self.assertAlmostEqual(ptan.epsilon_at(500, 1.0, 0.05, 1000), 0.5)
        self.assertAlmostEqual(ptan.epsilon_at(1000, 1.0, 0.05, 1000), 0.05)
        self.assertAlmostEqual(ptan.epsilon_at(99999, 1.0, 0.05, 1000), 0.05)

    def test_probability_selector_deterministic(self):
        self.assertEqual(ptan.sample_policy_actions([[1.0, 0.0]]), [0])
        self.assertEqual(ptan.sample_policy_actions([[0.0, 1.0]]), [1])
        probs = [[0.2, 0.3, 0.5], [0.9, 0.05, 0.05]]
        a = ptan.sample_policy_actions(probs, random.Random(11))
        b = ptan.sample_policy_actions(probs, random.Random(11))
        self.assertEqual(a, b)
        sel = ptan.EpsilonGreedySelector(0.0)
        self.assertEqual(sel([[0.2, 0.1]]).tolist(), [0])


class ReturnsTests(unittest.TestCase):
    def test_discount_with_dones(self):
        out = ptan.discount_with_dones([1.0, 1.0, 1.0], [False, False, True], gamma=0.5)
        self.assertEqual(out, [1.75, 1.5, 1.0])
        # episode boundary resets the running return
        out2 = ptan.discount_with_dones([1.0, 10.0], [True, False], gamma=0.99)
        self.assertEqual(out2, [1.0, 10.0])
        with self.assertRaises(ValueError):
            ptan.discount_with_dones([1.0], [False, True])

    def test_vector_rewards(self):
        rewards = [[1.0, 2.0], [1.0, 2.0], [1.0, 2.0]]
        dones = [[False, False], [False, False], [True, True]]
        out = ptan.vector_rewards(rewards, dones, gamma=0.5)
        self.assertEqual(out.tolist(), [1.75, 3.5])

    def test_q_targets(self):
        targets = ptan.q_targets([1.0, 2.0], [10.0, 10.0], [False, True], gamma=0.9)
        self.assertAlmostEqual(targets[0], 10.0)
        self.assertAlmostEqual(targets[1], 2.0)

    def test_gae_hand_computed(self):
        res = ptan.gae(rewards=[1.0, 0.0], values=[0.5, 0.2], dones=[False, True],
                       gamma=0.9, lam=0.8)
        # t=1: delta = 0 + 0.9*0*0.2 - 0.2 = -0.2
        # t=0: delta = 1 + 0.9*0.2 - 0.5 = 0.68; adv = 0.68 + 0.9*0.8*1*(-0.2) = 0.536
        self.assertAlmostEqual(res["advantages"][1], -0.2)
        self.assertAlmostEqual(res["advantages"][0], 0.536)
        self.assertAlmostEqual(res["returns"][0], 1.036)
        self.assertAlmostEqual(res["returns"][1], 0.0)


class ReplayBufferTests(unittest.TestCase):
    def test_ring_buffer_and_sampling(self):
        buf = ptan.ReplayBuffer(capacity=3, seed=42)
        for i in range(5):
            buf.add([i], i, float(i), [i + 1], i == 4)
        self.assertEqual(len(buf), 3)
        items = list(buf)
        self.assertEqual([it[0][0] for it in items], [3, 4, 2])
        a = buf.sample(4)
        self.assertEqual(len(a), 4)
        buf2 = ptan.ReplayBuffer(capacity=3, seed=42)
        for i in range(5):
            buf2.add([i], i, float(i), [i + 1], i == 4)
        self.assertEqual(buf2.sample(4), a)
        with self.assertRaises(ValueError):
            ptan.ReplayBuffer(capacity=2).sample(1)

    def test_prioritized_buffer(self):
        buf = ptan.PrioritizedReplayBuffer(capacity=10, seed=5, alpha=1.0, beta=0.4)
        buf.add([0], 0, 0.0, [1], False, priority=1.0)
        buf.add([1], 1, 1.0, [2], False, priority=9.0)
        buf.add([2], 2, 2.0, [3], True)
        self.assertEqual(len(buf), 3)
        items, indices, weights = buf.sample(64)
        self.assertEqual(len(items), 64)
        self.assertEqual(len(indices), 64)
        self.assertEqual(len(weights), 64)
        # priority 9 item should dominate (about 9x the first item)
        high = sum(1 for idx in indices if idx == 1)
        low = sum(1 for idx in indices if idx == 0)
        self.assertGreater(high, low)
        self.assertTrue(all(0.0 < w <= 1.0 + 1e-9 for w in weights))
        buf.update_priorities([0], [100.0])
        self.assertEqual(buf.stats()["max_priority"], 100.0)
        with self.assertRaises(ValueError):
            buf.update_priorities([99], [1.0])


class _ChainEnv:
    """Tiny deterministic Gymnasium-style environment (5-tuple step)."""

    def __init__(self):
        self.t = 0

    def reset(self, seed=None):
        self.t = 0
        return [0], {}

    def step(self, action):
        self.t += 1
        done = self.t >= 2
        return [self.t * 10 + int(action)], float(action), done, False, {}


class ExperienceSourceTests(unittest.TestCase):
    def test_episode_and_iterate(self):
        src = ptan.ExperienceSource(_ChainEnv(), lambda s: s[0] % 3, seed=1)
        ep = src.run_episode()
        self.assertEqual(len(ep), 2)
        state, action, reward, nxt, done = ep[0]
        self.assertEqual(state, [0])
        self.assertEqual(action, 0)
        self.assertEqual(reward, 0.0)
        self.assertFalse(done)
        self.assertTrue(ep[-1][4])
        all_tr = list(src.iterate(episodes=2))
        self.assertEqual(len(all_tr), 4)


class TorchAgentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            import torch
        except Exception as exc:  # pragma: no cover
            raise unittest.SkipTest("torch unavailable: %s" % exc)
        cls.torch = torch

    def test_dqn_policy_actor_critic_and_target(self):
        torch = self.torch
        model = torch.nn.Linear(2, 3)
        with torch.no_grad():
            model.weight.zero_()
            model.bias.copy_(torch.tensor([0.1, 5.0, -1.0]))
        agent = ptan.DQNAgent(model, ptan.ArgmaxSelector())
        self.assertEqual(agent.act([1.0, 2.0]).tolist(), [1])
        self.assertEqual(agent.act([[1.0, 2.0], [3.0, 4.0]]).tolist(), [1, 1])

        pol_model = torch.nn.Linear(2, 2)
        with torch.no_grad():
            pol_model.weight.zero_()
            pol_model.bias.copy_(torch.tensor([0.0, 100.0]))
        p_agent = ptan.PolicyAgent(pol_model, apply_softmax=True,
                                   selector=ptan.ProbabilitySelector(random.Random(0)))
        self.assertEqual(p_agent.act([0.0, 0.0]).tolist(), [1])

        class AC(torch.nn.Module):
            def __init__(self):
                super().__init__()
                self.head = torch.nn.Linear(2, 3)

            def forward(self, x):
                out = self.head(x)
                return out[:, :2], out[:, 2]

        ac = AC()
        ac_agent = ptan.ActorCriticAgent(ac, ptan.ArgmaxSelector())
        actions, values = ac_agent.act([[1.0, 0.5], [0.0, 0.0]])
        self.assertEqual(len(actions), 2)
        self.assertEqual(len(values), 2)

        target = ptan.TargetNet(model)
        with torch.no_grad():
            model.bias.add_(1.0)
        target.sync()
        self.assertTrue(torch.allclose(target.target_model.bias, model.bias))
        with torch.no_grad():
            model.bias.add_(4.0)
        src_before = model.bias.detach().clone()
        tgt_before = target.target_model.bias.detach().clone()
        target.alpha_sync(0.5)
        expected = tgt_before * 0.5 + src_before * 0.5
        self.assertTrue(torch.allclose(target.target_model.bias, expected, atol=1e-5))

    def test_qlearning_batch_modes(self):
        torch = self.torch
        model = torch.nn.Linear(2, 2)
        with torch.no_grad():
            model.weight.zero_()
            model.bias.copy_(torch.tensor([1.0, 2.0]))
        states = [[1.0, 1.0], [0.0, 0.0]]
        nxt = [[1.0, 0.0], [0.0, 1.0]]
        res = ptan.qlearning_batch(model, None, states, [0, 1], [1.0, 1.0], nxt,
                                   [False, True], gamma=0.5)
        self.assertEqual(res["q_values"].tolist(), [1.0, 2.0])
        self.assertEqual(res["targets"].tolist(), [2.0, 1.0])
        self.assertEqual(res["td_errors"].tolist(), [1.0, -1.0])
        res_double = ptan.qlearning_batch(model, model, states, [0, 0], [0.0, 0.0],
                                          nxt, [False, True], gamma=0.5, double=True)
        self.assertEqual(res_double["targets"].tolist(), [1.0, 0.0])


class PtanToolTests(unittest.TestCase):
    def test_tool_ops(self):
        info = ptan.ptan_run("info")
        self.assertEqual(info["upstream"], "https://github.com/Shmuma/ptan")
        self.assertIn("adapter-only", info["license_mode"])
        self.assertIn("mit", info["license_status"].lower())

        eg = ptan.ptan_run("epsilon_greedy", payload=json.dumps(
            {"scores": [[0.1, 0.9], [0.8, 0.2]], "epsilon": 0.0}))
        self.assertEqual(eg["actions"], [1, 0])
        sched = ptan.ptan_run("epsilon_schedule", payload={"frame": 250,
                                                          "eps_start": 1.0,
                                                          "eps_final": 0.0,
                                                          "eps_frames": 1000})
        self.assertAlmostEqual(sched["epsilon"], 0.75)
        ret = ptan.ptan_run("returns", payload={"rewards": [1, 1], "dones": [False, True],
                                                "gamma": 0.5})
        self.assertEqual(ret["returns"], [1.5, 1.0])
        gae_res = ptan.ptan_run("gae", payload={"rewards": [1.0], "values": [0.5],
                                                "dones": [True]})
        self.assertTrue(gae_res["ok"])
        self.assertFalse(ptan.ptan_run("nope")["ok"])

    def test_buffer_ops_stateful(self):
        name = "unit_ptan_buffer"
        r = ptan.ptan_run("buffer_reset", payload={"name": name, "capacity": 4,
                                                   "prioritized": True, "seed": 1})
        self.assertTrue(r["ok"])
        self.assertTrue(r["prioritized"])
        add = ptan.ptan_run("buffer_add", payload={
            "name": name,
            "items": [[[1], 0, 1.0, [2], False], [[2], 1, 0.5, [3], True, 5.0]],
        })
        self.assertEqual(add["size"], 2)
        smp = ptan.ptan_run("buffer_sample", payload={"name": name, "batch_size": 3,
                                                      "seed": 2})
        self.assertTrue(smp["ok"])
        self.assertEqual(len(smp["items"]), 3)
        self.assertEqual(len(smp["weights"]), 3)
        upd = ptan.ptan_run("buffer_update_priorities", payload={
            "name": name, "indices": smp["indices"], "priorities": [2.0] * len(smp["indices"])})
        self.assertTrue(upd["ok"])
        st = ptan.ptan_run("buffer_stats", payload={"name": name})
        self.assertEqual(st["size"], 2)
        missing = ptan.ptan_run("buffer_sample", payload={"name": "missing_buffer_xyz",
                                                          "batch_size": 1})
        self.assertFalse(missing["ok"])

    def test_registry_tool_is_discoverable(self):
        from brain import tool_registry as tr

        self.assertIn("ptan", tr.TOOLS)
        raw = tr.run_tool("ptan", op="info")
        if not isinstance(raw, str):
            raw = json.dumps(raw)
        parsed = json.loads(raw)
        self.assertTrue(parsed["ok"])
        self.assertIn("ReplayBuffer", parsed["features"])


if __name__ == "__main__":
    unittest.main()
