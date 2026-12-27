# -*- coding: utf-8 -*-
"""PTAN (PyTorch Agent Net) — clean-room native RL toolkit integration.

Upstream : https://github.com/Shmuma/ptan  (Max Lapan, "PyTorch Agent Net")
License  : CONFLICTING upstream signals — the repository ``LICENSE`` file is
           MIT (Copyright 2017- Maxim Lapan), while ``setup.py`` and the PyPI
           metadata declare **GPL-v3**.  OKTIMAS policy for GPL/ambiguous
           repos is adapter-only: **no upstream source is copied or vendored
           here**.  This module is OKTIMAS's own clean-room implementation of
           the documented public concepts (experience replay, action
           selectors, epsilon schedule, discounted returns, DQN/Policy/
           Actor-Critic agents, target networks) with attribution only.
           Full verdict: ``docs/PTAN_INTEGRATION.md``.

What OKTIMAS gets
-----------------
* Pure-numpy core: ``ReplayBuffer``, ``PrioritizedReplayBuffer``,
  ``ArgmaxSelector``, ``EpsilonGreedySelector``, ``ProbabilitySelector``,
  ``epsilon_at``, ``discount_with_dones``, ``vector_rewards``, ``gae``,
  ``q_targets``, ``ExperienceSource``.
* Optional torch helpers (lazy import): ``DQNAgent``, ``PolicyAgent``,
  ``ActorCriticAgent``, ``TargetNet``, ``float32_preprocessor``.
* Registry tool ``ptan`` (``tool_ptan`` / ``tool_spec``) with ops:
  ``info``, ``epsilon_greedy``, ``epsilon_schedule``, ``sample_policy``,
  ``returns``, ``vector_returns``, ``gae``, ``q_targets``,
  ``buffer_reset``, ``buffer_add``, ``buffer_sample``,
  ``buffer_update_priorities``, ``buffer_stats``.
"""
from __future__ import annotations

import copy
import json
import random
import threading
from collections import deque
from typing import Any, Callable, Deque, Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np

from pathlib import Path as _Path
ROOT = _Path(__file__).resolve().parents[1]
UPSTREAM = "https://github.com/Shmuma/ptan"
LICENSE_STATUS = "conflicting-upstream: LICENSE=MIT, setup.py/PyPI=GPL-v3"
LICENSE_MODE = "adapter-only clean-room (no upstream source copied)"
OPS = (
    "info", "epsilon_greedy", "epsilon_schedule", "sample_policy", "returns",
    "vector_returns", "gae", "q_targets", "buffer_reset", "buffer_add",
    "buffer_sample", "buffer_update_priorities", "buffer_stats",
)

Transition = Tuple[Any, Any, float, Any, bool]


# --------------------------------------------------------------------------
# action selectors / schedules (numpy)
# --------------------------------------------------------------------------
def _rows(scores: Any) -> np.ndarray:
    arr = np.asarray(scores, dtype=np.float64)
    if arr.ndim == 1:
        arr = arr.reshape(1, -1)
    if arr.ndim != 2:
        raise ValueError("scores must be a 2-D array (batch, actions)")
    if arr.shape[1] == 0:
        raise ValueError("scores must have at least one action")
    return arr


def argmax_actions(scores: Any) -> List[int]:
    """Pick the highest-scoring action for every row."""
    return [int(x) for x in np.argmax(_rows(scores), axis=1)]


def epsilon_greedy_actions(
    scores: Any, epsilon: float = 0.05, rng: Optional[random.Random] = None
) -> List[int]:
    """Greedy actions with probability (1-eps); uniform random with eps."""
    eps = float(epsilon)
    if not 0.0 <= eps <= 1.0:
        raise ValueError("epsilon must be in [0, 1]")
    arr = _rows(scores)
    rng = rng or random.Random()
    actions: List[int] = []
    for row in arr:
        if rng.random() < eps:
            actions.append(rng.randrange(arr.shape[1]))
        else:
            actions.append(int(np.argmax(row)))
    return actions


def sample_policy_actions(probs: Any, rng: Optional[random.Random] = None) -> List[int]:
    """Sample one action per row from a probability distribution."""
    arr = np.asarray(probs, dtype=np.float64)
    if arr.ndim == 1:
        arr = arr.reshape(1, -1)
    if arr.ndim != 2 or arr.shape[1] == 0:
        raise ValueError("probs must be a non-empty 1-D or 2-D array")
    rows = []
    for row in arr:
        row = np.clip(row, 0.0, None)
        total = float(row.sum())
        if total <= 0.0:
            raise ValueError("probability row must have a positive sum")
        rows.append(row / total)
    rng = rng or random.Random()
    out: List[int] = []
    for row in rows:
        draw, acc = rng.random(), 0.0
        picked = len(row) - 1
        for idx, prob in enumerate(row):
            acc += float(prob)
            if draw < acc:
                picked = idx
                break
        out.append(picked)
    return out


def epsilon_at(frame: int, eps_start: float = 1.0, eps_final: float = 0.02,
               eps_frames: int = 1000) -> float:
    """Linear epsilon schedule: eps_start -> eps_final over eps_frames."""
    if eps_frames <= 0:
        raise ValueError("eps_frames must be positive")
    frame = max(0, int(frame))
    return float(max(float(eps_final), float(eps_start) - frame / float(eps_frames)))


class ArgmaxSelector:
    """Callable selector returning greedy actions for a batch of scores."""

    def __call__(self, scores: Any) -> np.ndarray:
        return np.asarray(argmax_actions(scores), dtype=np.int64)


class EpsilonGreedySelector:
    """Callable epsilon-greedy selector (0 <= epsilon <= 1)."""

    def __init__(self, epsilon: float = 0.05, rng: Optional[random.Random] = None):
        self._epsilon = 0.05
        self.epsilon = epsilon
        self.rng = rng or random.Random()

    @property
    def epsilon(self) -> float:
        return self._epsilon

    @epsilon.setter
    def epsilon(self, value: float) -> None:
        value = float(value)
        if not 0.0 <= value <= 1.0:
            raise ValueError("epsilon must be in [0, 1]")
        self._epsilon = value

    def __call__(self, scores: Any) -> np.ndarray:
        return np.asarray(
            epsilon_greedy_actions(scores, self._epsilon, self.rng), dtype=np.int64
        )


class ProbabilitySelector:
    """Callable selector sampling actions from probabilities."""

    def __init__(self, rng: Optional[random.Random] = None):
        self.rng = rng or random.Random()

    def __call__(self, probs: Any) -> np.ndarray:
        return np.asarray(sample_policy_actions(probs, self.rng), dtype=np.int64)


# --------------------------------------------------------------------------
# returns / advantage utilities
# --------------------------------------------------------------------------
def discount_with_dones(rewards: Sequence[float], dones: Sequence[bool],
                        gamma: float = 0.99) -> List[float]:
    """Discounted returns with episode resets: r_t + g*r_{t+1}*(1-done_t)."""
    if len(rewards) != len(dones):
        raise ValueError("rewards and dones must have the same length")
    out: List[float] = []
    running = 0.0
    for reward, done in zip(reversed(list(rewards)), reversed(list(dones))):
        running = float(reward) + float(gamma) * running * (1.0 - float(bool(done)))
        out.append(running)
    return out[::-1]


def vector_rewards(rewards: Sequence[Sequence[float]],
                   dones: Sequence[Sequence[bool]], gamma: float = 0.99) -> np.ndarray:
    """Discounted returns for vectorised environments (per-component)."""
    if len(rewards) != len(dones) or not rewards:
        raise ValueError("rewards and dones must be non-empty and same length")
    result = np.zeros_like(np.asarray(rewards[0], dtype=np.float64))
    for reward, done in zip(reversed(rewards), reversed(dones)):
        result = result * float(gamma) * (1.0 - np.asarray(done, dtype=np.float64))
        result = result + np.asarray(reward, dtype=np.float64)
    return result


def q_targets(rewards: Sequence[float], next_values: Sequence[float],
              dones: Sequence[bool], gamma: float = 0.99) -> List[float]:
    """TD targets: r + gamma * V(s') * (1 - done)."""
    if not (len(rewards) == len(next_values) == len(dones)):
        raise ValueError("rewards, next_values and dones must have the same length")
    return [
        float(r) + float(gamma) * float(v) * (1.0 - float(bool(d)))
        for r, v, d in zip(rewards, next_values, dones)
    ]


def gae(rewards: Sequence[float], values: Sequence[float], dones: Sequence[bool],
        gamma: float = 0.99, lam: float = 0.95,
        last_value: float = 0.0) -> Dict[str, List[float]]:
    """Generalised Advantage Estimation (OKTIMAS extension over PTAN's API)."""
    if not (len(rewards) == len(values) == len(dones)):
        raise ValueError("rewards, values and dones must have the same length")
    n = len(rewards)
    advantages = [0.0] * n
    running = 0.0
    next_value = float(last_value)
    for t in range(n - 1, -1, -1):
        mask = 1.0 - float(bool(dones[t]))
        delta = (float(rewards[t]) + float(gamma) * next_value * mask
                 - float(values[t]))
        running = delta + float(gamma) * float(lam) * mask * running
        advantages[t] = running
        next_value = float(values[t])
    returns = [a + float(v) for a, v in zip(advantages, values)]
    return {"advantages": advantages, "returns": returns}


# --------------------------------------------------------------------------
# experience replay
# --------------------------------------------------------------------------
class ReplayBuffer:
    """Ring-buffer replay memory of (state, action, reward, next_state, done)."""

    def __init__(self, capacity: int = 10000, seed: Optional[int] = None):
        if int(capacity) <= 0:
            raise ValueError("capacity must be positive")
        self.capacity = int(capacity)
        self._items: List[Optional[Transition]] = [None] * self.capacity
        self._pos = 0
        self._size = 0
        self.rng = np.random.RandomState(seed)

    def __len__(self) -> int:
        return self._size

    def __iter__(self):
        for i in range(self._size):
            yield self._items[i]

    def add(self, state: Any, action: Any, reward: float,
            next_state: Any, done: bool) -> int:
        idx = self._pos
        self._items[idx] = (state, action, float(reward), next_state, bool(done))
        self._pos = (self._pos + 1) % self.capacity
        self._size = min(self._size + 1, self.capacity)
        return idx

    def add_transition(self, item: Any) -> int:
        if isinstance(item, dict):
            return self.add(item.get("state"), item.get("action"), item.get("reward", 0.0),
                            item.get("next_state"), item.get("done", False))
        if isinstance(item, (list, tuple)) and len(item) == 5:
            return self.add(*item)
        raise ValueError("transition must be a 5-item list/tuple or dict")

    def sample(self, batch_size: int) -> List[Transition]:
        batch_size = int(batch_size)
        if batch_size <= 0:
            raise ValueError("batch_size must be positive")
        if self._size == 0:
            raise ValueError("cannot sample from an empty buffer")
        indices = self.rng.choice(self._size, batch_size, replace=True)
        return [self._items[int(i)] for i in indices]  # type: ignore[misc]

    def stats(self) -> Dict[str, Any]:
        return {"size": self._size, "capacity": self.capacity, "prioritized": False}


class PrioritizedReplayBuffer(ReplayBuffer):
    """Proportional prioritised replay with importance-sampling weights."""

    def __init__(self, capacity: int = 10000, seed: Optional[int] = None,
                 alpha: float = 0.6, beta: float = 0.4):
        super().__init__(capacity=capacity, seed=seed)
        self.alpha = float(alpha)
        self.beta = float(beta)
        self._priorities = np.zeros(self.capacity, dtype=np.float64)
        self._max_priority = 1.0

    def add(self, state: Any, action: Any, reward: float,
            next_state: Any, done: bool, priority: Optional[float] = None) -> int:
        idx = super().add(state, action, reward, next_state, done)
        prio = self._max_priority if priority is None else float(priority)
        prio = max(prio, 1e-8)
        self._priorities[idx] = prio
        self._max_priority = max(self._max_priority, prio)
        return idx

    def add_transition(self, item: Any) -> int:
        if isinstance(item, dict):
            return self.add(item.get("state"), item.get("action"), item.get("reward", 0.0),
                            item.get("next_state"), item.get("done", False),
                            priority=item.get("priority"))
        if isinstance(item, (list, tuple)) and len(item) >= 5:
            prio = item[5] if len(item) > 5 else None
            return self.add(item[0], item[1], item[2], item[3], item[4], priority=prio)
        raise ValueError("transition must be a 5-item list/tuple or dict")

    def sample(self, batch_size: int, beta: Optional[float] = None):
        batch_size = int(batch_size)
        if batch_size <= 0:
            raise ValueError("batch_size must be positive")
        if self._size == 0:
            raise ValueError("cannot sample from an empty buffer")
        prios = self._priorities[: self._size]
        scaled = np.power(prios, self.alpha)
        total = float(scaled.sum())
        if total <= 0:
            probs = np.full(self._size, 1.0 / self._size)
        else:
            probs = scaled / total
        indices = self.rng.choice(self._size, batch_size, replace=True, p=probs)
        beta_val = self.beta if beta is None else float(beta)
        weights = np.power(self._size * probs[indices], -beta_val)
        if weights.size and weights.max() > 0:
            weights = weights / weights.max()
        items = [self._items[int(i)] for i in indices]
        return items, [int(i) for i in indices], [float(w) for w in weights]

    def update_priorities(self, indices: Sequence[int], priorities: Sequence[float]) -> None:
        if len(indices) != len(priorities):
            raise ValueError("indices and priorities must have the same length")
        for idx, prio in zip(indices, priorities):
            idx = int(idx)
            if not 0 <= idx < self.capacity:
                raise ValueError("priority index out of range: %s" % idx)
            prio = max(float(prio), 1e-8)
            self._priorities[idx] = prio
            self._max_priority = max(self._max_priority, prio)

    def stats(self) -> Dict[str, Any]:
        base = super().stats()
        base.update({"prioritized": True, "alpha": self.alpha, "beta": self.beta,
                     "max_priority": float(self._max_priority)})
        return base


# --------------------------------------------------------------------------
# experience source (env-agnostic; handles gym-like 4/5-tuple step results)
# --------------------------------------------------------------------------
class ExperienceSource:
    """Iterate real environment transitions with an agent callable.

    ``env`` must expose ``reset()`` and ``step(action)``; step may return
    ``(next_state, reward, done)`` or ``(next_state, reward, terminated,
    truncated, info)`` (Gymnasium).  ``agent_fn(state) -> action``.
    """

    def __init__(self, env: Any, agent_fn: Callable[[Any], Any],
                 seed: Optional[int] = None):
        self.env = env
        self.agent_fn = agent_fn
        self.seed = seed

    def _reset(self) -> Any:
        if self.seed is not None:
            try:
                out = self.env.reset(seed=self.seed)
            except TypeError:
                out = self.env.reset()
        else:
            out = self.env.reset()
        return out[0] if isinstance(out, tuple) and len(out) == 2 else out

    @staticmethod
    def _unpack(step_result: Any) -> Tuple[Any, float, bool]:
        if not isinstance(step_result, tuple):
            raise ValueError("env.step must return a tuple")
        if len(step_result) >= 5:
            nxt, reward, terminated, truncated, _info = step_result[:5]
            return nxt, float(reward), bool(terminated or truncated)
        if len(step_result) >= 4:
            nxt, reward, done, _info = step_result[:4]
            return nxt, float(reward), bool(done)
        nxt, reward, done = step_result[:3]
        return nxt, float(reward), bool(done)

    def run_episode(self, max_steps: int = 10000) -> List[Transition]:
        state = self._reset()
        out: List[Transition] = []
        for _ in range(int(max_steps)):
            action = self.agent_fn(state)
            nxt, reward, done = self._unpack(self.env.step(action))
            out.append((state, action, reward, nxt, done))
            state = nxt
            if done:
                break
        return out

    def iterate(self, episodes: int = 1, max_steps: int = 10000) -> Iterable[Transition]:
        for _ in range(int(episodes)):
            for tr in self.run_episode(max_steps=max_steps):
                yield tr


# --------------------------------------------------------------------------
# optional torch agents (lazy — module import never requires torch)
# --------------------------------------------------------------------------
def _torch():
    import torch
    return torch


def float32_preprocessor(states: Any) -> np.ndarray:
    """Convert a batch/list of states to a float32 numpy array."""
    return np.asarray(states, dtype=np.float32)


class TargetNet:
    """Deep-copied target network with hard sync and soft (alpha) sync."""

    def __init__(self, model: Any):
        torch = _torch()
        self.model = model
        self.target_model = copy.deepcopy(model)
        self.target_model.eval()
        del torch

    def sync(self) -> None:
        self.target_model.load_state_dict(self.model.state_dict())

    def alpha_sync(self, alpha: float) -> None:
        alpha = float(alpha)
        if not 0.0 < alpha <= 1.0:
            raise ValueError("alpha must be in (0, 1]")
        src = self.model.state_dict()
        tgt = self.target_model.state_dict()
        blended = {k: tgt[k] * alpha + (1.0 - alpha) * src[k] for k in tgt}
        self.target_model.load_state_dict(blended)


def _prepare_tensor(states: Any, device: str, preprocessor=None):
    torch = _torch()
    if preprocessor is not None:
        states = preprocessor(states)
    if torch.is_tensor(states):
        return states.to(device)
    arr = np.asarray(states, dtype=np.float32)
    if arr.ndim == 1:
        arr = arr.reshape(1, -1)
    return torch.as_tensor(arr, device=device)


class _ModelAgent:
    def __init__(self, model: Any, selector: Any = None,
                 device: str = "cpu", preprocessor=None):
        self.model = model
        self.selector = selector
        self.device = device
        self.preprocessor = preprocessor

    def _logits(self, states: Any):
        torch = _torch()
        x = _prepare_tensor(states, self.device, self.preprocessor)
        with torch.no_grad():
            return self.model(x)

    def _batch_size(self, states: Any) -> int:
        arr = np.asarray(states)
        if arr.ndim == 1:
            return 1
        return int(arr.shape[0])


class DQNAgent(_ModelAgent):
    """Choose actions from Q-values returned by a torch model."""

    def __init__(self, model: Any, selector: Any = None, device: str = "cpu",
                 preprocessor=None):
        super().__init__(model, selector or EpsilonGreedySelector(), device, preprocessor)

    def act(self, states: Any) -> np.ndarray:
        q = self._logits(states)
        scores = q.detach().cpu().numpy()
        if scores.ndim == 1:
            scores = scores.reshape(1, -1)
        return self.selector(scores)


class PolicyAgent(_ModelAgent):
    """Sample actions from policy outputs (optionally applying softmax)."""

    def __init__(self, model: Any, selector: Any = None, device: str = "cpu",
                 apply_softmax: bool = False, preprocessor=None):
        super().__init__(model, selector or ProbabilitySelector(), device, preprocessor)
        self.apply_softmax = bool(apply_softmax)

    def act(self, states: Any) -> np.ndarray:
        torch = _torch()
        logits = self._logits(states)
        if logits.ndim == 1:
            logits = logits.reshape(1, -1)
        probs = torch.softmax(logits, dim=-1) if self.apply_softmax else logits
        return self.selector(probs.detach().cpu().numpy())


class ActorCriticAgent(_ModelAgent):
    """Policy + value model -> (actions, per-sample values)."""

    def __init__(self, model: Any, selector: Any = None, device: str = "cpu",
                 apply_softmax: bool = False, preprocessor=None):
        super().__init__(model, selector or ProbabilitySelector(), device, preprocessor)
        self.apply_softmax = bool(apply_softmax)

    def act(self, states: Any) -> Tuple[np.ndarray, List[float]]:
        torch = _torch()
        policy_out, value_out = self._logits(states)
        if policy_out.ndim == 1:
            policy_out = policy_out.reshape(1, -1)
        probs = torch.softmax(policy_out, dim=-1) if self.apply_softmax else policy_out
        actions = self.selector(probs.detach().cpu().numpy())
        values = value_out.detach().cpu().numpy().reshape(-1).tolist()
        return actions, [float(v) for v in values]


def qlearning_batch(model: Any, target_model: Any, states: Any, actions: Any,
                    rewards: Any, next_states: Any, dones: Any,
                    gamma: float = 0.99, double: bool = False,
                    device: str = "cpu") -> Dict[str, Any]:
    """Clean-room DQN/Target-DQN/Double-DQN batch target computation.

    Returns TD targets, chosen Q values and TD errors (numpy arrays).
    """
    torch = _torch()
    s = torch.as_tensor(np.asarray(states, dtype=np.float32), device=device)
    ns = torch.as_tensor(np.asarray(next_states, dtype=np.float32), device=device)
    act = torch.as_tensor(np.asarray(actions, dtype=np.int64), device=device).reshape(-1)
    rew = np.asarray(rewards, dtype=np.float32)
    dones_arr = np.asarray(dones, dtype=np.float32)
    with torch.no_grad():
        q_vals = model(s)
        chosen = q_vals.gather(1, act.unsqueeze(1)).squeeze(1).cpu().numpy()
        if target_model is None:
            next_q = model(ns).cpu().numpy()
            best_next = next_q.max(axis=1)
        elif double:
            best_actions = model(ns).argmax(dim=1, keepdim=True)
            best_next = target_model(ns).gather(1, best_actions).squeeze(1).cpu().numpy()
        else:
            best_next = target_model(ns).max(dim=1).values.cpu().numpy()
    targets = rew + float(gamma) * best_next * (1.0 - dones_arr)
    td_errors = targets - chosen
    return {"targets": targets, "q_values": chosen, "td_errors": td_errors}


# --------------------------------------------------------------------------
# named buffer sessions for the tool (in-process, explicit reset)
# --------------------------------------------------------------------------
_BUFFERS: Dict[str, ReplayBuffer] = {}
_BUFFERS_LOCK = threading.Lock()


def _get_buffer(name: str) -> ReplayBuffer:
    name = str(name or "default")
    with _BUFFERS_LOCK:
        buf = _BUFFERS.get(name)
    if buf is None:
        raise KeyError("buffer '%s' not found — call buffer_reset first" % name)
    return buf


def buffer_reset(name: str = "default", capacity: int = 10000,
                 prioritized: bool = False, seed: Optional[int] = None,
                 alpha: float = 0.6, beta: float = 0.4) -> Dict[str, Any]:
    name = str(name or "default")
    buf: ReplayBuffer = (PrioritizedReplayBuffer(capacity, seed=seed, alpha=alpha, beta=beta)
                         if prioritized else ReplayBuffer(capacity, seed=seed))
    with _BUFFERS_LOCK:
        _BUFFERS[name] = buf
    return {"ok": True, "buffer": name, **buf.stats()}


def _jsonable(value: Any) -> Any:
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, (np.floating, np.integer)):
        return value.item()
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    if isinstance(value, dict):
        return {k: _jsonable(v) for k, v in value.items()}
    return value


# --------------------------------------------------------------------------
# tool dispatcher
# --------------------------------------------------------------------------
def ptan_run(op: str = "info", *, payload: Any = None, seed: Any = None) -> Dict[str, Any]:
    """Dispatch one ptan op.  ``payload`` is a dict or JSON object string."""
    op = (op or "info").strip().lower()
    try:
        if isinstance(payload, str):
            data = json.loads(payload) if payload.strip() else {}
        elif payload is None:
            data = {}
        elif isinstance(payload, dict):
            data = dict(payload)
        else:
            return {"ok": False, "op": op, "error": "payload must be a JSON object"}
        if seed not in (None, ""):
            data.setdefault("seed", int(seed))
        rng_seed = data.get("seed")
        rng = random.Random(int(rng_seed)) if rng_seed not in (None, "") else None

        if op == "info":
            return {
                "ok": True,
                "op": "info",
                "upstream": UPSTREAM,
                "license_status": LICENSE_STATUS,
                "license_mode": LICENSE_MODE,
                "ops": list(OPS),
                "features": [
                    "ReplayBuffer", "PrioritizedReplayBuffer", "ArgmaxSelector",
                    "EpsilonGreedySelector", "ProbabilitySelector", "epsilon_at",
                    "discount_with_dones", "vector_rewards", "gae", "q_targets",
                    "ExperienceSource", "DQNAgent", "PolicyAgent",
                    "ActorCriticAgent", "TargetNet", "qlearning_batch",
                ],
                "requires": ["numpy (core)", "torch (optional agents)"],
                "network": False,
            }
        if op == "epsilon_greedy":
            actions = epsilon_greedy_actions(
                data.get("scores", []), float(data.get("epsilon", 0.05)), rng
            )
            return {"ok": True, "actions": actions}
        if op == "epsilon_schedule":
            return {"ok": True, "epsilon": epsilon_at(
                int(data.get("frame", 0)), float(data.get("eps_start", 1.0)),
                float(data.get("eps_final", 0.02)), int(data.get("eps_frames", 1000)))}
        if op == "sample_policy":
            return {"ok": True, "actions": sample_policy_actions(data.get("probs", []), rng)}
        if op == "returns":
            return {"ok": True, "returns": discount_with_dones(
                data.get("rewards", []), data.get("dones", []),
                float(data.get("gamma", 0.99)))}
        if op == "vector_returns":
            return {"ok": True, "returns": _jsonable(vector_rewards(
                data.get("rewards", []), data.get("dones", []),
                float(data.get("gamma", 0.99))))}
        if op == "gae":
            return {"ok": True, **gae(
                data.get("rewards", []), data.get("values", []),
                data.get("dones", []), float(data.get("gamma", 0.99)),
                float(data.get("lam", 0.95)), float(data.get("last_value", 0.0)))}
        if op == "q_targets":
            return {"ok": True, "targets": q_targets(
                data.get("rewards", []), data.get("next_values", []),
                data.get("dones", []), float(data.get("gamma", 0.99)))}
        if op == "buffer_reset":
            prio = data.get("prioritized", False)
            if isinstance(prio, str):
                prio = prio.strip().lower() in ("1", "true", "yes", "on")
            return buffer_reset(
                name=data.get("name", "default"),
                capacity=int(data.get("capacity", 10000)),
                prioritized=bool(prio), seed=rng_seed,
                alpha=float(data.get("alpha", 0.6)),
                beta=float(data.get("beta", 0.4)))
        if op == "buffer_add":
            buf = _get_buffer(data.get("name", "default"))
            items = data.get("items", [])
            if not isinstance(items, list):
                return {"ok": False, "op": op, "error": "items must be a list of transitions"}
            for item in items:
                buf.add_transition(item)
            return {"ok": True, "size": len(buf), "capacity": buf.capacity}
        if op == "buffer_sample":
            buf = _get_buffer(data.get("name", "default"))
            batch_size = int(data.get("batch_size", 8))
            if isinstance(buf, PrioritizedReplayBuffer):
                items, indices, weights = buf.sample(batch_size, beta=data.get("beta"))
                return {"ok": True, "items": _jsonable(items), "indices": indices,
                        "weights": weights}
            return {"ok": True, "items": _jsonable(buf.sample(batch_size))}
        if op == "buffer_update_priorities":
            buf = _get_buffer(data.get("name", "default"))
            if not isinstance(buf, PrioritizedReplayBuffer):
                return {"ok": False, "op": op, "error": "buffer is not prioritised"}
            buf.update_priorities(data.get("indices", []), data.get("priorities", []))
            return {"ok": True, **buf.stats()}
        if op == "buffer_stats":
            buf = _get_buffer(data.get("name", "default"))
            return {"ok": True, "buffer": str(data.get("name", "default")), **buf.stats()}
        return {"ok": False, "op": op, "error": "unknown ptan op '%s' (allowed: %s)" %
                (op, ", ".join(OPS))}
    except Exception as exc:  # noqa: BLE001 — tool boundary stays honest
        return {"ok": False, "op": op, "error": str(exc)}


def tool_ptan(op: str = "info", payload: str = "", seed: str = "") -> str:
    """Agent-facing tool: JSON string result."""
    return json.dumps(ptan_run(op, payload=payload, seed=seed), ensure_ascii=False)


def tool_spec() -> Dict[str, Any]:
    return {
        "func": tool_ptan,
        "desc": (
            "PTAN RL toolkit (Shmuma/ptan; licence conflict MIT vs GPL-v3 -> "
            "clean-room adapter, no upstream source). Local numpy RL math + "
            "replay buffers. op + JSON payload: info | epsilon_greedy "
            "{scores,epsilon} | epsilon_schedule {frame,eps_start,eps_final,"
            "eps_frames} | sample_policy {probs} | returns {rewards,dones,gamma} "
            "| vector_returns {rewards,dones,gamma} | gae {rewards,values,dones,"
            "gamma,lam,last_value} | q_targets {rewards,next_values,dones,gamma} "
            "| buffer_reset {name,capacity,prioritized,alpha,beta,seed} | "
            "buffer_add {name,items} | buffer_sample {name,batch_size,beta} | "
            "buffer_update_priorities {name,indices,priorities} | buffer_stats "
            "{name}. Optional 'seed' param for deterministic sampling."
        ),
        "params": ["op", "payload", "seed"],
    }


__all__ = [
    "UPSTREAM", "LICENSE_STATUS", "LICENSE_MODE", "OPS",
    "argmax_actions", "epsilon_greedy_actions", "sample_policy_actions",
    "epsilon_at", "ArgmaxSelector", "EpsilonGreedySelector",
    "ProbabilitySelector", "discount_with_dones", "vector_rewards",
    "q_targets", "gae", "ReplayBuffer", "PrioritizedReplayBuffer",
    "ExperienceSource", "float32_preprocessor", "TargetNet", "DQNAgent",
    "PolicyAgent", "ActorCriticAgent", "qlearning_batch",
    "buffer_reset", "ptan_run", "tool_ptan", "tool_spec",
]
