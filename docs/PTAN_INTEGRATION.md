# PTAN integration — Shmuma/ptan

**Date:** 2026-12-25
**Upstream:** https://github.com/Shmuma/ptan ("PTAN — PyTorch Agent Net",
Max Lapan)
**License verdict:** ⚠️ **conflicting upstream signals**
* Repository `LICENSE` file: **MIT** ("Copyright 2017- Maxim Lapan", standard
  MIT text) — also what GitHub's licence detector reports.
* `setup.py`: `license='GPL-v3'`; PyPI metadata `license: GPL-v3`; the project
  README/`setup.py` description says "PyTorch reinforcement learning framework".
* **OKTIMAS policy** (same as the 500-batch programme): GPL/AGPL/LGPL rows and
  repos with unclear/contradictory licensing are integrated **adapter-only —
  no upstream source code is copied or vendored into OKTIMAS**.
* Because we cannot rely on the MIT claim while the distribution metadata says
  GPL-v3, **nothing from `ptan/` was copied**. The integration is an OKTIMAS
  clean-room implementation of the documented public concepts (API surface
  ideas only; no source copied), so OKTIMAS's own code stays under its normal
  licence and only attribution is owed.

**Decision recorded:** if Hassan wants the real `ptan` package installed/used
(importing it as a dependency rather than copying it), that's a separate
explicit decision because of the GPL-v3 metadata. Right now the adapter gives
the same functionality natively without any licence entanglement.

## What was integrated

| Piece | Where |
|---|---|
| Clean-room native module (OKTIMAS-owned code) | `brain/ptan_integration.py` |
| Registry tool | `ptan` in `brain/tool_registry.py` |
| Upstream source clone (reference only, gitignored) | `external/ptan/src/` |
| Upstream licence + README kept for attribution | `integrations/ptan/LICENSE.upstream`, `integrations/ptan/UPSTREAM_README.md` |
| Tests | `tests/test_ptan_integration.py` (15 tests) |

## What the module provides

**Pure numpy core** (used by OKTIMAS code and the `ptan` tool):

| Concept | API |
|---|---|
| Action selectors | `argmax_actions`, `epsilon_greedy_actions`, `sample_policy_actions`, `ArgmaxSelector`, `EpsilonGreedySelector`, `ProbabilitySelector` |
| Epsilon schedule | `epsilon_at(frame, eps_start, eps_final, eps_frames)` |
| Discounted returns | `discount_with_dones(rewards, dones, gamma)`, `vector_rewards(...)` |
| Advantage estimation | `gae(rewards, values, dones, gamma, lam, last_value)` (OKTIMAS extension) |
| TD targets | `q_targets(rewards, next_values, dones, gamma)` |
| Replay memory | `ReplayBuffer(capacity, seed)`: `add`, `add_transition`, `sample`, `stats` |
| Prioritised replay | `PrioritizedReplayBuffer(capacity, seed, alpha, beta)`: proportional sampling, IS weights, `update_priorities` |
| Environment runner | `ExperienceSource(env, agent_fn)` — handles gym/gymnasium 3/4/5-tuple `step` |

**Optional torch helpers** (lazy import — module import never requires torch):

* `DQNAgent` (Q-values → selector), `PolicyAgent` (probabilities, optional
  softmax), `ActorCriticAgent` (policy + value), `TargetNet` (`sync`,
  `alpha_sync`), `qlearning_batch` (Simple-DQN / Target-DQN / Double-DQN
  target computation), `float32_preprocessor`.

## Tool: `ptan`

Params: `op, payload (JSON string), seed`.

| op | payload | result |
|---|---|---|
| `info` | — | upstream, licence verdict, features, ops |
| `epsilon_greedy` | `{scores, epsilon}` | `actions` |
| `epsilon_schedule` | `{frame, eps_start, eps_final, eps_frames}` | `epsilon` |
| `sample_policy` | `{probs}` | `actions` |
| `returns` | `{rewards, dones, gamma}` | `returns` |
| `vector_returns` | `{rewards, dones, gamma}` | per-component returns |
| `gae` | `{rewards, values, dones, gamma, lam, last_value}` | `advantages`, `returns` |
| `q_targets` | `{rewards, next_values, dones, gamma}` | `targets` |
| `buffer_reset` | `{name, capacity, prioritized, alpha, beta, seed}` | buffer stats |
| `buffer_add` | `{name, items}` (5-tuples or dicts) | `size` |
| `buffer_sample` | `{name, batch_size, beta}` | items (+ indices/weights if prioritised) |
| `buffer_update_priorities` | `{name, indices, priorities}` | stats |
| `buffer_stats` | `{name}` | size/capacity/prioritised |

Named buffers live in-process (reset with `buffer_reset`); pass
`seed`/`payload.seed` for deterministic sampling.

## Verification (measured 2026-12-25)

* `python -X utf8 -m unittest tests.test_ptan_integration -v` → **15/15 PASS**
  (selectors, epsilon schedule, returns, vector returns, GAE hand-computed,
  q-targets, ring-buffer wrap/sampling determinism, prioritised sampling
  dominance + IS weights + priority updates, ExperienceSource with a
  Gymnasium-style dummy env, torch agents DQNAgent/PolicyAgent/ActorCriticAgent/
  TargetNet incl. alpha_sync, qlearning_batch simple + double modes, stateful
  buffer tool ops, registry `run_tool("ptan", op="info")`).
* `numpy 2.5.4`, `torch 2.15.0+cpu` used by the tests (already in OKTIMAS env).

## Storage / clone

* Local clone (reference): `external/ptan/src/`.
* T: tarball copy queued for `T:/OKTIMAS_REPOS_STANDALONE/` when TeraBox mount
  is back (T: was unmounted on 2026-12-25).

## Limitations

* No upstream ptan code/tests were copied or executed because of the licence
  conflict; functionality is re-implemented clean-room from the documented
  public API surface. Our buffer is a fixed-capacity ring; sampling uses
  replacement like upstream; prioritised sampling is O(n) selection (fine for
  local buffers, not for multi-million entry buffers).
* Torch agents/target-net are provided and tested, but OKTIMAS training
  scripts in `brain/` are not yet switched to them (opt-in library surface).
* The upstream PyPI package `ptan==0.8.1` is **not** installed — if a future
  task needs exact upstream behaviour, install it explicitly only after the
  licence question (MIT vs GPL-v3) is resolved with Hassan.

*— 2026-12-25. ALLAH hamare saath hai.*
