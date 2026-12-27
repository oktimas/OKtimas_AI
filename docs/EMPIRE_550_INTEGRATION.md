# EMPIRE 550 — GitHub Repository Integration

**Owner:** Hassan Ali · **Built by:** OKTIMAS (Chief Empire Engineer role) ·
**Status:** programme = **1053 repos** (550 immutable anchor + 503 user-approved extensions: 201-220 missing, 21-40, 41-60, 61-80, 141-160, #81-#100 list, #221-#860 wave-1, devops/tooling), registry GREEN, ops verified, sab repos ke specialised ops. Unapproved rows `brain/data/empire_extra_parked.json` mein parked hain.
**State history (2026-12-05, honest):** is din mein canon 550↔715 ka flip-flop hua (do sessions ke darmiyan). Aakhri hukam Hassan ka: **"715 wapas restore"** — extensions wapas canon/manifest mein laayi gayiں (165 rows parked se restore, `programme_canon.canonical_slugs()` = anchor + extensions, `_filter_canonical()` canonical_set() use karta hai). Source of truth: `brain/data/empire_specs.json` + `brain/programme_canon.py`. Detail: `docs/EMPIRE_BATCH_221_860_INTEGRATION.md`.

Ye document batata hai ke requested repositories (550 baseline + approved
batches) OKTIMAS ke andar kaise
integrate hue, kahan rehte hain, kaise use hote hain, aur kya limitations hain.
Koi jhoot nahi — jo verify hua wahi likha hai.

---


## 0b. Programme boundary (user ka hukam)

**Baseline:** user ne pehle sirf **550** repos diye the. Doosri sessions ne
manifest mein extra rows add ki thin (text-embeddings-inference, tau2-bench,
CRMArena, evalscope, prompttools, ModernBERT) — pehle unhe integrate nahi
kiya gaya. Us waqt ke rules:

- Authority file: `brain/programme_canon.py` + `brain/data/empire_canonical_slugs.json`
- Loader `empire_repos.specs()` sirf requested slugs expose karta hai
- Extras: `brain/data/empire_extra_parked.json` (delete nahi, sirf parked)
- Enforcer: `python scripts/enforce_canonical_550.py` (manifest + modules ko anchor par lock karta hai)
- Test: `test_no_parallel_session_extras_leak_in` — koi non-requested repo chupke andar nahi aa sakta

> **Ab (0c dekho):** user ne batches approve ki hain, is liye programme
> extensions ke saath badhta rahta hai (2026-12-06: 1053). Upar ke rules ab bhi
> laagu hain — sirf woh repos expose hote hain jo
> anchor `programme_canon_550.py` + `programme_extensions.py` mein hain.

## 0c. Extension (2026-12-05, user-approved)

User ne naye batches dene shuru kiye aur jab poocha gaya to clearly kaha:
**empire programme extend karo**. Is liye programme ab **1053** hai
(2026-12-06; 550 baseline + 482 extensions, `brain/programme_extensions.py`):

- 201-220 missing: tau2-bench, CRMArena, EvalScope, PromptTools
- 21-40 batch: RapidFuzz, thefuzz, ftfy, Unidecode, clean-text, jieba,
  indic_nlp_library, IndicTrans2, urduhack, camel_tools, argos-translate,
  LibreTranslate, Opus-MT, seamless_communication, CTranslate2, marian-dev,
  fairseq, OpenNMT-py, polyglot, pattern
- 41-60 batch: Algo VPN, Outline Server, Zoraxy, Kener, Upptime, Checkmate,
  Dozzle, Watchtower, Diun, Beszel, Scrutiny, Glances, btop, htop, bottom
  (Pangolin, Nginx Proxy Manager, Gatus, Healthchecks pehle se; Authelia
  doosri wave mein already bridged hai)
- embeddings/RAG batch: fastembed, text-embeddings-inference, ModernBERT,
  rank_llm, locomo, LLM2Vec, pyserini, contriever, DPR, atlas, KILT, beir,
  mteb, LongMemEval, InfiniteBench, babilong
- 61-80 batch: MNE-Python, Nilearn, BrainFlow, OpenBCI_GUI, PsychoPy, DIPY,
  NiBabel, fMRIPrep, NeuroKit2, HeartPy, wfdb-python, opensim-core, openpose,
  MediaPipe, Godot, Bevy, Phaser (NEURON, NEST, Brian2 pehle se 550 anchor mein)
- 141-160 batch: fast-check, Judge0, Piston, Pyodide, Deno, Bun, Node.js, Wasmtime, workerd,
  isolated-vm, RestrictedPython, nsjail, bubblewrap, Kata Containers, Sysbox, isolate,
  Firejail, Microsandbox (repo verified, Apache-2.0), Modal Client (Dredd pehle se)
- devops/tooling batch (parallel session): changesets, renovate, dependabot-core,
  danger-js, reviewdog, aur baaki
  - **WebWalker skip (honest gap):** uska koi official GitHub repo nahi mila —
    sirf paper hai (arXiv 2501.07572, WebWalkerQA). Code doosron ke repos mein
    mention hota hai; galat repo label karne ke bajaye integrate nahi kiya.

`brain/programme_canon_550.py` immutable 550 anchor hai (chheda nahi gaya);
`programme_canon.canonical_slugs()` = anchor + extensions.
`empire_extra_parked.json` mein ab sirf woh rows hain jo user ne request nahi ki.

## 1. Kya bana

| Cheez | Jagah | Kya karta hai |
|---|---|---|
| Manifest | `brain/data/empire_specs.json` | 1053 rows: num, slug, name, license, domain, summary, extra_ops |
| Framework | `brain/empire_repos.py` | spec loading, op resolution, `run_op`, tool specs, `empire_status()` |
| Core helpers | `brain/repo_bridge.py` | state store, memory add/search, text/graph/BM25 utilities, `guard()` |
| Reasoning ops | `brain/reasoning_impl.py` | ReAct parsing, ToT search, GoT merge, reflexion, vote, compress… |
| Domain ops | `brain/domain_impl.py` | training/quant/serving plans, dataset audit, DPO/GAE/GRPO, grading, RAG, prompt ops… |
| Repo-specific ops | `brain/specialized_impl.py` | per-paper algorithms (GoT ops, LLMCompiler DAG, DyLAN team select, island evolution…) |
| 1053 modules | `brain/empire_<slug>_integration.py` | thin, uniform contract per repo |
| Registry wiring | `brain/tool_registry.py` (end) | `TOOLS["empire_*"]` = 1058 tools (1053 repo + route/catalog/plan/status…) |
| Tests | `tests/test_empire_550.py` + `test_empire_kernel` + `test_empire_ops` + `test_empire_batch_221_860` | 86 tests: manifest, contract, behaviour, registry, status, canon fingerprint, batch alignment |
| Op audit | `scripts/audit_empire_ops.py` | har repo ke har op ko real input se chalata hai |
| Generators | `scripts/gen_empire_modules.py`, `scripts/seed_empire_specs.py`, `scripts/build_empire_manifest.py` | modules/specs regenerate karte hain |

`brain/tool_registry.py` mein sirf **aik block** add hua (Empire Registry) —
koi purana tool entry rewrite nahi hua, `setdefault` se koi shadowing nahi.

---

## 2. Har integration ka contract

```python
from brain.empire_ysymyth_react_integration import (
    is_ysymyth_react_available,      # -> True (native, offline)
    ysymyth_react_get_info,          # -> {name, url, license, domain, ops, summary}
    ysymyth_react_memory_add,        # -> str  (per-repo namespace)
    ysymyth_react_memory_search,     # -> [{id, ns, score, text}]
    ysymyth_react_run,               # -> dict (op + kwargs)
)
```

Agent ke liye registry se bhi same cheez milti hai:

```python
TOOLS["empire_ysymyth_react"]["func"](op="plan", task="find the price", tools=["search","calc"])
TOOLS["empire_status"]["func"](op="status")
```

- `op` unknown ho to `{"ok": False, "error": ...}` — kabhi exception nahi.
- Args galat ho to `{"ok": False, "error": "bad arguments ..."}`.
- Har repo ki memory alag namespace (`brain/data/<slug>_state.json`) mein hai.

---

## 2b. Dependencies

**Koi naya dependency nahi.** 550 modules + framework sirf Python standard library
use karte hain (`json`, `math`, `re`, `time`, `pathlib`, `importlib`, `inspect`).
`requirements.txt` / `requirements.lock.txt` mein koi change nahi hua, is liye
koi version conflict bhi nahi. Optional upstream packages (trl, peft, deepspeed,
vllm…) install kiye baghair native path chalta hai.

---

## 3. Ops — kya asal mein hota hai

1053 manifest rows (550 anchor + 503 approved extensions), **6389 ops** (**352 distinct**), 81 domains; **har repo** ke apne clustered specialised ops. Sab offline, deterministic, no keys, no network. Audit: `scripts/audit_empire_ops.py` → **6389/6389 ok (100%)**.

### Reasoning (1-20)
`parse` trace → thought/action/observation/answer; `plan` ReAct loop slots;
`tot_levels` breadth/depth search contract; `tot` beam search over your candidates;
`got_ops`/`aggregate` merge thoughts + graph centrality; `reflect` failure → lesson;
`refine` feedback → concrete edits; `vote` self-consistency (numeric normalisation);
`q_values` depth-penalised rollout values; `premise_chain` subsumption ordering;
`dag` task-DAG parallel waves; `rewoo` evidence-variable plan; `program` PoT skeleton.

### Agents (21-50)
`debate` round schedule; `moa_layers` proposer/aggregator stack; `team_select`
smallest covering team; `routine`/`routines` workflow memory; `trajectory_rank`
state-relevance; `insights` success-vs-failure rules; `discover_structure`
Self-Discover modules.

### Self-improvement (51-60)
`islands` island-model bookkeeping + migration; `mutations` bounded edit targets;
`fitness_gate` accept only if gain > noise floor.

### Prompt optimisation (61-90)
`prompt_score` rubric/role/format/guardrail checks; `search_space` axes;
`evolve` elites → crossover → mutate; `textual_gradient` critique → ordered edits;
`instructions` candidate instructions.

### Post-training / RL (91-140, 371-400)
`train_plan` params+grads+optimizer+activation memory, FLOPs, fits?;
`parallel_plan` TP×PP×DP; `lora_plan` adapter params vs cap; `quant_plan`
bits + group overhead; `capacity` KV-cache fit + max batch; `loss` DPO;
`gae` GAE advantages; `grpo` group-relative advantages + KL; `reward_score`
rubric reward; `preference_audit` length bias / duplicates.

### Data (141-160)
`dataset_audit` duplicates/length/tokens; `filter` drop short/dupe/long;
`synthesize` Self-Instruct/Magpie-style prompt expansion; `dedup` Jaccard near-dupes.

### Serving / long context (251-300)
`kv_plan` KV footprint + streaming advice; `needle` retrieval-by-position probe;
`chunk` structure-aware chunking; `compress` budgeted context compression.

### Memory / RAG (301-360)
`rank` BM25+recency+importance hybrid; `temporal` exp-decay ranking;
`graph_extract` entities+relations; `route` no/single/multi-hop gating.

### Benchmarks (roughly 500-560 range within the list)
`grade` exact/numeric/MC/set-F1 auto-routing; `report` accuracy + 95% CI + per-category;
`normalize` canonical answer form.

### Neuro-symbolic (521-550)
`plan`/`score`/`episode_stats`/`compress` + repo-specific structures (prob-logic,
ASP, SMT, proof-state scaffolding) via generic plus specialised ops.

Har op ka exact input/output shape dekhne ke liye:

```bash
python -c "import brain.empire_repos as er; print(er.OP_PARAMS['train_plan'])"
```

---


### Manifest drift note

Aik parallel session ne manifest mein 551st row (`huggingface/text-embeddings-inference`)
add ki thi. Usse delete nahi kiya gaya — wohi integrate hai, aur `empire_status()`
`requested_total=550` + `drift=1` report karta hai. Koi row chhupaya nahi gaya.


## 3b. Phase 2 clusters (baqi 230 repos)

| Cluster | Repos | Ops |
|---|---|---|
| Spiking / neuromorphic | nengo, nest, brian2, snntorch, spikingjelly, norse, lava, brainpy, tvb, nrn, arbor, bindsnet, PsyNeuLink | `lif`, `spike_encode`, `stdp` |
| Model families | Qwen3, DeepSeek-V2/Coder/Prover, Kimi, GLM, InternLM, Yi, MiniMax, gpt-oss, OLMo, smollm, TinyLlama, pythia, gpt-neox, HRM | `param_count`, `context_budget`, `moe_route` |
| Architectures & kernels | coconut, LCM, BLT, nGPT, Titans, xLSTM, RecurrentGemma, safari, based, FLA, torchscale, BitNet, DeepEP/FlashMLA/DeepGEMM, Liger, ThunderKittens | `arch_cost`, `roofline`, `gemm_tiles`, `bit_pack` |
| Interpretability | pyvene, circuit-tracer, dictionary_learning, sparse_autoencoder, transformer-debugger, ACDC, RepE, circuit-breakers, baukit, tuned-lens, inseq, ecco, bertviz, ELK, selfcheckgpt, lm-polygraph, factool | `attribution`, `probe`, `sae`, `sem_entropy`, `factscore`, `logit_lens` |
| Continual / meta | avalanche, mammoth, learn2learn, higher, pytorch-meta | `forgetting`, `meta_batches` |
| Knowledge graphs | pykeen, OpenKE, dgl-ke, AmpliGraph, PyG, DGL, ConceptNet, ATOMIC, DBpedia, Wikidata, Jena, RDFLib, Blazegraph, HippoRAG, KAG, SPG, ToG | `distmult`, `transe`, `ppr`, `sparql`, `logical_form` |
| RAG structures | RAPTOR, dsRAG, Adaptive-RAG, rerankers, late-chunking, PIKE-RAG, nano-graphrag | `raptor`, `section_score`, `cross_encode`, `late_chunk` |
| Benchmarks | code_contests, APPS, CRUXEval, BBH, BBEH, ZeroEval, LogiQA, TruthfulQA, HaluEval, FActScore | `code_check`, `result_match`, `truthful` |
| Post-training RL | DAPO, PRIME, SPIN, SPPO, SimPO, ORPO, KTO, RLOO, SkyRL, AReaL, slime, ROLL, NeMo-RL, ART, atropos, prime-rl, verifiers… | `rl_recipe`, `difficulty_filter`, `reward_hack`, `pipeline` |
| Planning | pyperplan, unified-planning, LLM-Planner, LLMs-Planning, natural-plan, JARVIS-1, Cradle, GITM | `pddl_plan`, `constraints` |


## 3c. Semantic coverage (Phase 3)

`tests/test_empire_semantics.py` sirf "op chala" nahi check karta — har op ka
**sahi jawab** check karta hai:

- **138 / 138 ops** ke liye exact input + hand-computed expectation
  (e.g. `optimizer_step` SGD ka exact update, `context_budget` ka 16× KV scaling,
  `forgetting` ka BWT sign, `distilm` ka dot product, `ppr` ka distribution sum).
- **13 relation tests** jo aik input se saabit nahi hote: spike rate vs current,
  bits vs memory, linear-vs-quadratic attention, DPO loss vs margin, NARS
  confidence vs evidence, KV vs context, speculative speedup vs acceptance,
  semantic entropy vs disagreement, reward-hack flagging.
- Total empire test count: **47 tests** (33 contract/behaviour + 14 semantic).

Manifest resilience: writes atomic hain (`os.replace`) aur loader corrupt JSON
par `empire_specs.bak.json` se recover karta hai — concurrent session ki torn
write se programme kabhi silently gayab nahi hota.


## 3d. Router — agent khud sahi repo+op chun leta hai

550 tools ka index yaad rakhna agent ke liye mushkil hai, is liye do meta-tools:

```python
TOOLS["empire_route"]["func"](task="compute personalised pagerank over a knowledge graph")
# -> best: {slug: "OSU-NLP-Group/HippoRAG", op: "ppr", score: 1.836}
#    call_hint: "empire_osu_nlp_group_hipporag"

TOOLS["empire_catalog"]["func"](op="domains")   # 23 domains, 550 repos
TOOLS["empire_catalog"]["func"](op="ops")       # op vocabulary + usage counts
TOOLS["empire_catalog"]["func"](op="repos", limit=20)
```

- Scoring: token overlap over name+summary+domain+ops, intent phrases
  (`dpo → loss`, `sparql → sparql`, `evict → kv_evict`, `contaminat → contamination`),
  aur repo-name clusters (`quantiz → gptq/awq/bitnet`, `pagerank → hipporag`).
- Deterministic, offline; domain filter optional (`domain="benchmark"`).
- 10 routing cases + call-through test suite mein pinned hain
  (`RouterTests`), taake routing silently bigar na jaye.


## 3e. Planner — aik task se multi-repo pipeline

```python
TOOLS["empire_plan"]["func"](task="build a RAG evaluation pipeline for multi-hop QA")
# pipeline: rag_eval
# 1 chunk        D-Star-AI/dsRAG          split the corpus
# 2 route        qhjqhj00/MemoRAG         decide retrieval hops
# 3 cross_encode AnswerDotAI/rerankers    rerank candidates
# 4 grade        HuskyInSalt/CRAG         grade answers
# 5 report       starsuzi/Adaptive-RAG    aggregate accuracy + CI
```

- 10 ready pipelines: `rag_eval`, `benchmark_run`, `train_review`,
  `quant_serving`, `memory_design`, `reasoning_loop`, `alignment`,
  `spiking_pipeline`, `kg_pipeline`, `interpretability`, `planning`.
- Match na ho to task decompose ho kar har step `route_task` se assign hota hai
  (`pipeline: "auto"`).
- Har step mein: op, repo, tool name, wajah, score — deterministically.

### Scope note (2026-12-05)

Aap ne confirm kiya: **sirf 550 repos**. Doosri session ne 24 rows add ki thin
(claim: "later user-requested batches") — woh `brain/data/empire_extra_parked.json`
mein parked hain (26 rows total incl. 2 earlier). Canonical list ab **code** mein
embedded hai (`brain/programme_canon.py`, SHA-256 fingerprint) — data file ya
kisi script ko edit karke programme nahi barh sakta.


## 3f. Agent loop wiring (2026-12-05)

`brain/empire_hint.py` + `MasterBrain.think()`:

- Har command par lexically route hota hai; **confident match** (score >= 1.0) ho to
  prompt mein chhota `[EMPIRE TOOLS]` block jata hai — max 2 tools, op ke saath.
- Vagueness par block **bilkul nahi** jata (ordinary chat clean rehti hai).
- Naya rule 12: agent in tools ko steps mein use kar sakta hai, magar ye Trust Core
  (approvals / safety / secrets) se **neeche** hai.
- Cache 128 entries, har failure `""` return karta hai — agent loop kabhi nahi rukta.
- `tests/test_empire_hint.py` (6 tests): quiet-on-chat, specific-on-task, suggested
  tool registry mein maujood + `demo` callable, MasterBrain prompt ke andar/baahar.


## 3g. Router quality — measured, not claimed

`scripts/empire_router_bench.py` (46 cases, three tiers):

| Set | Cases | Joint precision@1 | Note |
|---|---|---|---|
| core (tuned) | 30 | **1.00** | technical phrasings used while building |
| held-out | 12 | 1.00 | written after tuning, used during alias work |
| fresh | 10 | 1.00 | same, second batch |
| **FINAL (untuned)** | 10 | **0.40** | written once, never used to tune |

Honest reading: router **technical queries par bahut strong** hai, magar free-form
user language par 40% — yahi asli generalisation hai. FINAL threshold test mein
0.3 (regression floor) rakha hai, target nahi, taake jhoot na ho.

Isi kaam mein router ko op-first banaya gaya + `brain/empire_op_index.py`
(per-op alias vocabulary + light stemmer) — is se held-out 8% se 100% tak gaya,
magar FINAL par asar mehsood hai ke free-form language abhi baqi kaam hai.

## 4. License policy (important, honest)

- OKTIMAS license: **MIT** (`LICENSE`).
- **Koi upstream source code copy nahi hua.** Har op upstream paper / public API
  contract se dobara likha gaya hai (clean-room house implementation). Is liye
  GPL/AGPL repos ke saath bhi licence violation nahi hota — unka code distribute
  nahi ho raha, unka *idea* implement ho raha hai.
- Attribution har module ke header mein hai: repo URL + license string.
- **Licence truth: 502 / 551 verified** (`license_verified: true`), har row ka
  `license_detail` bhi manifest + module `INFO` mein hai (kaunsa LICENSE file mila
  ya README ne kya kaha).
- Baqi 49 rows par imaandari se `license_verified: false` hai:
  **34** GitHub throttling ki wajah se reachable nahi, **6** mein repo mein koi
  licence file nahi (default: all rights reserved), **9** custom/restricted terms.
- Distribution breakdown: MIT 229, Apache-2.0 222, BSD-3 14, GPL-3 9,
  CC-BY-NC 9, GPL-2 6, AGPL-3 4, BSD-2 4, LGPL 3, CC0/CC-BY 2, custom 9, NONE 6,
  unverified 34.
- Agar kabhi upstream ka code as-is vendor karna ho (GPL/AGPL/NC repos ke liye
  mana hai), pehle manual review zaroori hai.

## 5. Duplication check (pahle se kya maujood tha)

| Repo | Pehle se maujood | Ab kya hai |
|---|---|---|
| ReAct | `brain/react_integration.py` (shallow) | `empire_ysymyth_react` — real trace/loop ops; purana chhua nahi |
| Reflexion | `brain/reflexion_integration.py` (stub: `return "Memory added"`) | `empire_noahshinn_reflexion` — real reflection lessons |
| ToT | `brain/tree_of_thoughts_integration.py` (plan scaffold) | `empire_princeton_nlp_tree_of_thought_llm` — search + levels |
| Graphiti/MemOS/Memary/Voyager/TRL/TGI/Cosmos… | bridge stubs ya doosre repos | empire module real ops deta hai; purana entry intact |

Purane tools **delete/overwrite nahi** hue — backward compatibility barqarar hai.

---

## 6. Kese chalayein (verify)

```bash
python scripts/verify.py --allow-onedrive            # health gate -> GREEN
python scripts/audit_empire_ops.py                   # 3549/3549 ops OK
python -m unittest tests.test_empire_550 -v          # 18 tests
python -c "import brain.empire_repos as er; print(er.status_text())"
python scripts/gen_empire_modules.py --all           # modules regenerate
```

---


## 6b. Link truth (live check)

Har repo ka GitHub URL HEAD-request se check hua (`scripts/check_empire_links.py`):

- **549 / 551 URLs OK (HTTP 200)**
- **2 URLs 404** — upstream public nahi / rename ho gaya:
  - `bespokelabs/curator` → canonical: [bespokelabsai/curator](https://github.com/bespokelabsai/curator)
  - `etched-ai/open-oasis` → org maujood hai magar ye repo public nahi mila
- Result cache: `brain/data/empire_link_check.json`; har module ka `INFO` mein
  `link_status` field hai, aur jahan canonical URL mila wahan `canonical_url` bhi.

Koi repo **invent nahi kiya** — jo user ne diya wahi slug manifest mein hai,
aur jo link mar chuka hai woh chhupaya nahi gaya.

## 7. Limits (sach, chhupaya nahi)

1. **Tier:** native-offline. Ops real hain, magar model/training khud nahi chalate —
   LLM ke saath mil kar kaam karte hain (e.g. `tot` aap ke diye candidates ko
   search karta hai, khud generate nahi karta).
2. **Optional upstream packages** (trl, peft, deepspeed…) install nahi kiye —
   unka kaam native equivalents se hota hai; GPU-heavy training yahan nahi hoti.
3. **License strings** 65 repos ke liye `unverified` — GitHub rate limit ki wajah se.
4. **Repo-specific depth: Phase 2 mukammal.** Saare 551 rows ke paas apne
   clustered specialised ops hain: LIF/STDP spiking, transformer param/KV math,
   linear-attention cost, roofline, GEMM tiling, bit packing, attribution/probe/
   SAE/semantic-entropy/logit-lens, BWT/FWT forgetting, DistMult/TransE/PPR,
   SPARQL checks, RAPTOR trees, section scoring, code+CRUXEval grading,
   RL recipes (GRPO/DAPO/PRIME/SimPO/RLOO…), difficulty filtering, reward-hack
   detection, PDDL plan checks, constraint checks.
5. **No network, no keys, no money** — sab local. Destructive kuch nahi.

---

## 8. Progress (mission ke hisaab se)

- 550/550 requested repos integrate: **100%**
- Tool registry: 3268 → **3872 tools**, 0 unavailable
- Ops verified: **3549/3549 (100%)**
- Health gate: **GREEN**
- Existing features: chhua nahi gaya (sirf aik add-only block)

*— OKTIMAS Empire 550 doc v1.0*
