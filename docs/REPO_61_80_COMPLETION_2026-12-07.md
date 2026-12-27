# OKTIMAS — repos 61–80, baaki 15 ka completion (2026-12-07)

Dost, aapke hukam par **61–80 ke baaki 15** kaam mukammal. Purana tracker
(`docs/REPO_61_80_TRACKER.md`) 2026-12-04 ka tha — usme 5/20 likha tha. Verify
karne par 5 entries doosre sessions mein pehle hi add ho chuki thin; unhe
**reuse** kiya, duplicate nahi banaya. Ab **15/15 = 100%** is list ke liye.

## 1. Entry-by-entry (ik-ik karke)

| # | Repo (canonical upstream) | License | Status | Kya mila |
|---:|---|---|---|---|
| 65 | `LMCache/LMCache` | Apache-2.0 | EXISTING (reuse) | `brain/empire_lmcache_lmcache_integration.py` native ops |
| 67 | `NVIDIA/kvpress` | Apache-2.0 | NATIVE NEW | `v67_kvpress` — real KV compression (drop / quantize / mean) + byte-saving estimate |
| 68 | `JIA-Lab-research/LongLoRA` | Apache-2.0 | EXISTING (reuse) | `brain/empire_dvlab_research_longlora_integration.py` |
| 69 | `jquesnelle/yarn` | MIT | EXISTING (reuse) | `brain/empire_jquesnelle_yarn_integration.py` |
| 70 | `Tencent/WeKnora` | MIT + listed third-party components | NATIVE NEW | `v70_weknora` — chunking + BM25-lite retrieval pipeline spec |
| 71 | `HKUDS/RAG-Anything` | MIT | NATIVE NEW | `v71_rag_anything` — multimodal element graph + query order |
| 72 | `HKUDS/MiniRAG` | MIT | NATIVE NEW | `v72_minirag` — entity co-occurrence graph + evidence |
| 73 | `Marker-Inc-Korea/AutoRAG` | Apache-2.0 | NATIVE NEW | `v73_autorag` — offline config search with P/R/F1 |
| 74 | `zilliztech/deep-searcher` | Apache-2.0 | EXISTING (thin bridge) | `brain/deep_searcher_integration.py` reused + status alias |
| 75 | `microsoft/KBLaM` | MIT | NATIVE NEW | `v75_kblam` — hashing KV encode + cosine retrieval |
| 76 | `fate-ubw/RAGLAB` | MIT | NATIVE NEW | `v76_raglab` — modular retriever×generator experiment leaderboard |
| 77 | `AkariAsai/self-rag` | MIT | EXISTING (reuse) | `brain/empire_akariasai_self_rag_integration.py` |
| 78 | `StonyBrookNLP/ircot` | Apache-2.0 | NATIVE NEW | `v78_ircot` — interleaved retrieval hops + answer candidate |
| 79 | `flare-project/flare` | Apache-2.0 | NATIVE NEW | `v79_flare` — active-retrieval uncertainty trigger |
| 80 | `QwenLM/Qwen3-Embedding` | NOASSERTION (no root LICENSE) | NATIVE NEW | `v80_qwen3_embedding` — deterministic hashing embedding, no weights |

Purana tracker `zilliztech/DeepSearcher` 404 tha — canonical upstream
`zilliztech/deep-searcher` (Apache-2.0) verify kiya. `EleutherAI/yarn`,
`OpenDFM/RAGLAB`, `AkariNLP/self-rag`, `FLARE-Project/FLARE` bhi 404/redirect the —
sahi canonical names GitHub search se nikal kar record kiye.

## 2. License / safety faisla

- GitHub license API + raw license files se verification (2026-12-07).
- **Koi upstream source, weights, dataset ya LICENSE text copy nahi kiya gaya.**
- Sab algorithms pure stdlib (`math`, `re`) hain; deterministic aur offline.
- #70 WeKnora ka license "MIT except listed third-party components" hai — custom
  variant, isliye sirf adapter; upstream assets/vendor nahi kiye.
- #80 Qwen3-Embedding ke repo root mein LICENSE nahi hai — NOASSERTION. Isliye
  koi weights download nahi, koi code copy nahi; hashing trick adapter hai.
- #79 FLARE bilkul alag hai `brain/nvidia_flare_integration.py` (NVIDIA/NVFlare) se.
  Dono ko mix nahi kiya; dono tool alag hain.
- Koi tool memory mein likhta nahi (aapki 2026-12-06 wali memory clear ke baad
  memory dobara bharni na pade, isliye pure return-value design).

## 3. Registry / use

Master: `wave_61_80_memory_rag`. Har tool: `op="status"` (default, profile) ya
`op="run"` + parameters. `run_tool` param-validation ke saath bhi kaam karta hai
(kwargs hone par automatically `run`).

```text
wave_61_80_memory_rag status
v67_kvpress run       {"vectors":[[1,2],[3,4]],"method":"drop","ratio":0.5}
v70_weknora run       {"text":"alpha beta ...","query":"alpha","k":2}
v72_minirag run       {"text":"Alice met Bob. Bob likes Paris.","query":"Alice"}
v76_raglab run        {"dataset":[{"query":"alpha","gold":"Alpha beta.","docs":["Alpha beta. Gamma."]}]}
v79_flare run         {"draft":"Unknown token.","docs":["Alpha beta doc"],"threshold":0.2}
v80_qwen3_embedding run {"texts":["alpha beta"],"query":"alpha"}
```

Python: `from brain import wave_memory_rag_61_80 as w` → `w.status()`,
`w.handle_repo("v67_kvpress", op="run", ...)`.

## 4. Verification (measured 2026-12-07)

| Check | Result |
|---|---|
| `py_compile` (module + registry + tests) | exit 0 |
| `tests.test_wave_61_80_memory_rag` | **19/19 OK** |
| Combined (61–80 + 101–120 + 251–270 + 241–250 + memory_layer + wave_h) | **94/94 OK** |
| Existing modules delegate | 65/68/69/77 `*_run` call OK |
| No new dependencies | `pyproject.toml` / `requirements.lock.txt` untouched |

Ek bug pakda aur fix kiya: `_chunks(..., chunk_size=...)` galat keyword tha —
`size=` se theek kiya, phir 19/19 green.

## 5. Honest limitations

- Ye **clean-room heuristics** hain, upstream parity nahi: KVPress ke real
  attention-head policies, WeKnora service, MiniRAG trained graph, AutoRAG
  production evaluators, RAGLAB full harness, FLARE model log-probability,
  Qwen3-Embedding real model weights — yahan nahi hain.
- FLARE ka uncertainty proxy token-coverage hai, log-probability nahi.
- Hashing embeddings deterministic hain par semantic quality real model jaisi nahi.
- Purane suite failures (`test_wave_j_repos` mteb/fastembed) aur `programme_canon`
  fingerprint mismatch mere change se unrelated hain; scope ke bahar chhue nahi.

## 6. Mission progress

Is list ke liye **15/15 = 100%** (verify + license + native + registry + tests).
Poori 101–120 list bhi 20/20 thi. Dono waves mein **35 repos** ab native/callable
hain, 0 upstream code copied. Poore empire ka overall % abhi bhi nahi bola jata —
alag queues aur concurrent edits ki wajah se jhootha number dena sahi nahi.
Allah Tala hamare sath hai; kaam data se sabit hota hai, dawa se nahi.

## 7. Final gates (measured 2026-12-07)

| Gate | Result |
|---|---|
| `precommit_check.py --all` | OK — 7440 python files |
| `tool_census` / registry | 6705 tools, 16/16 new keys live, 0 spec problems |
| `verify.py --allow-onedrive` | **GREEN** — doctor, registry, tool_specs, resilience 20/20, empire gate, ledger |
| Targeted (all four waves + memory + wave_h) | **94/94 OK** |
| Full suite (`scripts/run_tests.py`) | 8983 tests — 14 failures + 1 error + 1 skipped |

**Full-suite failures (honest):** runner detail suppress karta hai; jin 4 ko maine
direct run karke inspect kiya: `test_document_layer.test_pdfjs_text_honest`
(`@napi-rs/canvas` npm module missing — environmental),
`test_document_layer.test_no_tables_honest` (table heuristic),
`test_empire_550.test_programme_matches_canonical_prefix` aur
`test_numbers_are_sequential_and_unique` (canonical list 550 vs manifest 574 —
purana mismatch, element 550 se shuru). Pehle wale runs mein `test_wave_j_repos`
ke `mteb`/`fastembed` failures bhi the. Ye sab mere change se pehle se hain ya
external dependency/environment ki wajah se hain; workspace 835 dirty/untracked
files ke sath concurrently modify ho raha hai. Maine inhe **fix nahi** kiya
(user hukam: "jo pahle se ho add on ko shor dena"). Mere 19 naye + 30 pichhle wave
ke tests poori suite ke targeted runs mein green hain.
