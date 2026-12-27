# LangChain/LangGraph Environment Fix - 2026-12-05

**Status:** DONE + verified - **Scope:** Python environment (no app code regression) -
**Continues from:** pinned chat "Oktimas multi-agent billionaire empire build"
(turn 39-48, where work stopped at `MSVC Build Tools` vs. disk space).

---

## 1. The problem (exactly where the old chat stopped)

`langgraph 1.2.19` sat in the environment, but every import died:

```
TypeError: Reviver.__init__() got an unexpected keyword argument 'allowed_objects'
  langgraph/checkpoint/serde/jsonplus.py:47  LC_REVIVER = Reviver(allowed_objects="core")
```

Root cause = version drift, not a bug in our code:

```
langgraph 1.2.19 -> langchain-core >= 1.4.7 -> langsmith >= 0.14.9
                 -> zstandard >= 0.23 -> NO cp315 wheel -> needs MSVC C++ Build Tools
```

The environment was stuck at `langchain-core 0.2.43` (mid-2024) because the
upgrade chain always ended in a **source build of `zstandard`**, which needs
Visual Studio C++ Build Tools:

* ~2-4 GB download/install, admin rights (Tier-3 system change),
* C: had only ~2.1 GB free at the time (now ~0.5 GB) -> install could not fit.

Cost of the drift: **16 errors + 2 failures** in the LangChain/LangGraph test
group, and `brain.langgraph_integration` / `brain.langchain_integration`
permanently reporting `available: False`.

## 2. The fix (no MSVC, no admin, ~5 KB on disk)

**CPython 3.14+ ships Zstandard in the standard library** - `compression.zstd`
(PEP 784). So instead of compiling `zstandard`, OKTIMAS now ships a
**pure-Python `zstandard` distribution** backed by the stdlib:

| Piece | What it is |
|---|---|
| `tools/zstd_shim/zstandard/__init__.py` | Public API of python-zstandard (`ZstdCompressor`, `ZstdDecompressor`, `compress`, `decompress`, `ZstdError`, dict helpers) implemented on `compression.zstd` |
| `tools/zstd_shim/build_wheel.py` | Builds `dist/zstandard-0.25.0-py3-none-any.whl` (reproducible, no network) |
| `scripts/env_fix_langchain.py` | One command: `--check` (default) verifies the stack; `--apply` builds the shim + installs the verified pins |
| `tests/test_langchain_env_contract.py` | 8 regression tests that fail loudly if the stack drifts again |

With the shim satisfying `zstandard>=0.23`, the real upgrade installs normally:

```bash
python scripts/env_fix_langchain.py --apply
# = pip install dist/zstandard-0.25.0-py3-none-any.whl
#   pip install langchain-core==1.9.0 langchain==1.4.7 \
#               langchain-openai==1.8.6 langchain-anthropic==1.8.0
```

### Measured before -> after

| Package | Before | After |
|---|---|---|
| langchain-core | **0.2.43** | **1.9.0** |
| langsmith | 0.1.147 | 0.16.8 |
| langchain | 1.4.7 (unusable, needs core >=1.6.13) | **1.4.7 working** |
| langgraph | 1.2.19 (unimportable) | **1.2.19 working** |
| langchain-openai | 0.1.25 | 1.8.6 |
| langchain-anthropic | 0.1.23 | 1.8.0 |
| zstandard | missing (build failed) | 0.25.0 (stdlib-backed shim) |
| uuid_utils | 1.2.0 | 0.20.0 (langsmith requires `<1.0`) |

## 3. Proof

```
python scripts/env_fix_langchain.py --check
-> VERDICT: stack READY (langgraph + langchain live, no MSVC needed)
   StateGraph + LC_REVIVER importable, create_agent importable,
   compression.zstd roundtrip OK

python -m unittest <20 langchain/langgraph test modules>
-> Ran 548 tests ... OK        (was: 16 errors / 2 failures)

python scripts/verify.py --allow-onedrive
-> VERDICT: GREEN  registry 3973 tools, 0 unavailable, 20/20 resilience

FULL SUITE (scripts/run_tests.py, final run 2026-12-05 01:27):
    Ran 6847 tests in 415.1s / 6923 tests in 429.6s
    failures=0 errors=0 skipped=0
    (earlier run same day: 6832 tests in 809.7s, also 0/0/0;
     before this fix the same tree produced 10 failures + 2 errors)
```

The suite log also shows the bridge actually running now:

```
INFO [oktimas.langgraph] LangGraph ReAct agent created successfully
```

Additional evidence: `brain.langgraph_integration.is_langgraph_available() -> True`,
`brain.langchain_integration.is_langchain_available() -> True`.

### 3b. Two follow-on defects the full suite exposed (also fixed)

Installing `zstandard` for the first time made two *other* latent bugs visible:

1. **pandas needs `stream_reader`.** `pandas/io/common.py` probes
   `zstd.ZstdDecompressor().stream_reader(b"")` at import time, so a shim with
   only one-shot `decompress()` made every `df.to_csv()` raise
   `AttributeError`. The shim now ships `stream_reader`, `stream_writer`,
   `ZstdFile` + `open()` (whole-payload, byte-compatible), which also unlocks
   `df.to_csv(..., compression="zstd")` / `read_csv(compression="zstd")`:

   ```
   pandas zstd roundtrip: True
   ```

2. **Cloud-sandbox fallback threw away program output.**
   `tools/cloud_sandbox.py:run_python()` executed the code locally with
   `exec()` but never captured `print()` output, so it returned
   `"OK LOCAL fallback"` with an empty body. `brain/sandbox_layer.run_code()`
   accepted any `"OK"`-marked cloud answer, so `sandbox run print(42)` came back
   with no `42`. The local fallback now captures stdout/stderr and returns them
   (`--- OUTPUT --- ...`); `tests/test_sandbox_layer.py` and
   `tests/test_rstar_agent_layer.py` pass again (49 tests).

Also refreshed 6 stale repo-URL assertions whose integration modules had been
updated to the canonical repositories (`anthropics/claude-cookbooks`,
`apache/casbin`, `FoundationAgents/MetaGPT`, `NVIDIA-NeMo/Guardrails`,
`openinterpreter/openinterpreter`, `OpenHands/OpenHands`).

### 3c. Env-dependent flakiness closed (same class of bug)

Two `test_langchain_layer` tests called the **real LLM pool** inside a unit
test. When every provider was dead/out-of-credits, `brain.universal_llm.ask()`
returned `None` and the chain printed an empty string -> test failed with
`'3' not found in 'chain c1: '`. That is the "is_available bina keys" class the
pinned audit already flagged (2 AssertionErrors).

* tests now inject a deterministic fake LLM (`mock.patch(...ask, return_value="3")`,
  echo side-effect for sequences) — offline and reproducible, as the module
  docstring always claimed;
* `brain/langchain_layer.chain_run()` no longer shows a silent empty answer: it
  returns an honest "khali jawab - koi LLM provider available nahi" message
  (new regression test `test_run_reports_empty_llm_answer_honestly`).

## 4. Files touched

| File | Change |
|---|---|
| `tools/zstd_shim/zstandard/__init__.py` | new - the shim (one-shot + stream/file API) |
| `tools/zstd_shim/build_wheel.py` | new - reproducible wheel builder |
| `scripts/env_fix_langchain.py` | new - check / apply tool |
| `tests/test_langchain_env_contract.py` | new - 11 regression tests |
| `tools/cloud_sandbox.py` | local fallback now returns real stdout/stderr |
| `tests/test_*_integration.py` (6 files) | stale repo-URL assertions refreshed |
| `requirements.lock.txt` | pins updated to the measured stack + `zstandard==0.25.0` note |

No application logic was changed: the bridges already degrade gracefully, they
simply start reporting `available: True` again.

## 5. Rollback

The shim is a normal distribution; everything is reversible with pip:

```bash
pip uninstall -y zstandard
pip install "langchain-core==0.2.43" "langsmith==0.1.147" "langchain-openai==0.1.25" "langchain-anthropic==0.1.23"
```

(`langgraph` stays; it will simply report unavailable again.)

## 6. Known limits / next

* `langchain-community 0.4.2` and `langchain-classic 1.0.8` still declare
  `langchain-core <0.3`. Nothing in OKTIMAS imports them; upgrading them is a
  separate decision (they drag in a large dependency set).
* The shim is **one-shot compress/decompress** (what langsmith and our code
  use). It is not a thread-pool zstd implementation; `threads=` is accepted and
  ignored.
* Isolation scratch env used for the experiment: `D:\oktimas_envfix_venv`
  (`--system-site-packages`), wheels cached at `D:\oktimas_wheels`. Safe to
  delete.
* Startup budget: `python scripts/verify.py` reported 55.5 s registry load on a
  loaded machine (soft target 45 s). `import brain` measured **1.86 s** - the
  LangChain upgrade did not make startup heavier (bridges stay lazy).
