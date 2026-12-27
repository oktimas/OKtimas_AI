# Wave 15 — 87-Features Integration Tracker

> User's master list (deduped): **~60 unique features** in 9 groups.
> Process per feature: license check → analysis → integration style →
> code in → registry → deps merge → no duplication → tests → docs.
> Rule: **ik ik karke** — ek feature mukammal, phir agla. Time ki koi limit nahi.

## Status Legend
- ✅ INTEGRATED — native OKTIMAS layer/test live
- 🔁 ALREADY-DONE — pehle wave mein integrated, gap re-check karke closed
- ⏭ PATTERN-ONLY — license/heavy build reason, pattern adopt kiya
- ⬜ TODO — queue mein

## Group A: Voice Agents & Real-Time (1-8)
| # | Feature | License | Status | Layer |
|---|------|---------|--------|-------|
| 1 | livekit/agents | Apache-2.0 | ⬜ | voice_layer |
| 2 | pipecat-ai/pipecat | BSD-2 | ⬜ | voice_layer |
| 3 | pipecat-ai/pipecat-flows | BSD-2 | ⬜ | voice flows |
| 4 | pipecat-ai/skills | MIT | ⬜ | skills registry |
| 5 | livekit/livekit (server) | Apache-2.0 | ⬜ | infra — pattern-only |
| 6 | livekit/sip | Apache-2.0 | ⬜ | sip pattern |
| 7 | snakers4/silero-vad | MIT | ⬜ | VAD |
| 8 | pipecat-ai/smart-turn | Apache-2.0 | ⬜ | turn detect |

## Group B: ASR/STT (9-12)
| 9 | openai/whisper | MIT | 🔁 | universal_llm/facade — offline STT planning |
| 10 | SYSTRAN/faster-whisper | MIT | ⬜ | stt_layer |
| 11 | whisper.cpp | MIT | ⬜ | stt cpp pattern |
| 12 | OpenNMT/CTranslate2 | MIT | ⬜ | inference engine |

## Group C: TTS (13-17)
| 13 | hexgrad/kokoro | Apache-2.0 | ⬜ | tts_layer |
| 14 | kokoro-onnx | Apache-2.0 | ⬜ | tts onnx |
| 15 | rhasspy/piper | MIT | ⬜ | tts offline |
| 16 | coqui-ai/TTS | MPL-2.0 | ⬜ | tts suite |
| 17 | xiph/rnnoise | BSD | ⬜ | denoise |

## Group D: Media/Video CV (18, 20-24, 26-38)
| 20 | anthropic-sdk-python | MIT | ⬜ | sdk facade |
| 21 | FFmpeg | LGPL/GPL | ⏭ binary pattern |
| 22 | opencv | Apache-2.0 (5.x, LICENSE verbatim) | 🔅 | cv_layer DONE (feature #8) |
| 23 | yt-dlp | Unlicense (LICENSE verbatim) | 🔅 | media_layer v1.1 DONE (feature #5) |
| 24 | PySceneDetect | BSD | ⬜ | scene detect |
| 26 | whisperX | BSD-4 | ⬜ | alignment |
| 28 | pyannote-audio | MIT | ⬜ | diarization |
| 29 | ultralytics (YOLO) | AGPL-3.0 | ⏭ pattern-only |
| 30 | tesseract | Apache-2.0 | ⬜ | ocr_layer |
| 31 | PaddleOCR | Apache-2.0 | ⬜ | ocr alt |
| 32 | sam2 | Apache-2.0 | ⬜ | segmentation |
| 33 | Qwen3-VL | Apache-2.0 | ⬜ | vl model |
| 34 | Video-LLaVA | Apache-2.0 | ⬜ | video llm |
| 35 | LLaVA-NeXT | Apache-2.0 | ⬜ | image llm |
| 36 | VideoLLaMA3 | MIT | ⬜ | video llm |
| 37 | InternVL | MIT | ⬜ | vl model |
| 38 | NVIDIA video-search | Apache-2.0 | ⬜ | blueprint |

## Group E: Vector DB & Language (39, 40-43, 44-52)
| 40 | chroma | Apache-2.0 | ⬜ | vector_layer |
| 41 | faiss | MIT | ⬜ | vector alt |
| 42 | qdrant | Apache-2.0 | ⬜ | vector alt |
| 43 | fastText | MIT | ⬜ | embeddings |
| 44 | lingua-py | Apache-2.0 | ⬜ | lang detect |
| 45 | cld3 | Apache-2.0 | ⬜ | lang detect |
| 46 | langdetect | Apache-2.0 | ⬜ | lang detect |
| 47 | urduhack | MIT | ⬜ | URDU NLP |
| 48 | IndicXlit | MIT | ⬜ | translit |
| 49 | indic_transliteration | MIT | ⬜ | translit |
| 50 | fairseq | MIT | ⬜ | mt framework |
| 51 | IndicTrans2 | MIT | 🔅 | mt_layer DONE (feature #4) |
| 52 | Opus-MT | MIT (LICENSE verbatim) | 🔅 | mt_layer DONE (feature #4) |

## Group F: Memory/Observability (53-54, 59-60)
| 53 | mem0 | Apache-2.0 | 🔁 | memory_layer (done) |
| 54 | letta (MemGPT) | Apache-2.0 (LICENSE verbatim) | 🔅 | letta_memory DONE (feature #7) |
| 59 | langfuse | MIT | ⬜ | observability |
| 60 | promptfoo | MIT | ⬜ | eval — pattern |

## Group G: Document Processing (61-68)
| 61 | docling | MIT | ⬜ | doc_layer |
| 62 | docling-agent | MIT | ⬜ | doc agent |
| 63 | markitdown | MIT | ⬜ | markitdown |
| 64 | unstructured | Apache-2.0 | ⬜ | unstructured |
| 65 | PyMuPDF | AGPL-3.0 | ⏭ pdf existing (pypdf) |
| 66 | tesseract | (dup #30) | 🔁 | |
| 67 | pdfplumber | MIT | ⬜ | pdf tables |
| 68 | python-docx | MIT | 🔁 | docx_tools (done) |

## Group H: RAG/Search (69-74)
| 69 | llama_index | MIT | ⬜ | rag_layer |
| 70 | langchain | MIT | ⬜ | chain pattern |
| 71 | haystack | Apache-2.0 | ⬜ | rag alt |
| 74 | ripgrep | MIT/Unlicense | ⬜ | fast search |

## Group I: MCP/Auth (77-87)
| 77-79 | claude sdk family | 🔁 | done (Wave 2-5 + demos) |
| 80,82 | MCP servers | 🔁 | mcp_client (done) |
| 83 | composio | 🔁 | tool hub (done) |
| 84 | NangoHQ/nango | Elastic-2.0 | ⏭ oauth pattern |
| 85 | mcp-auth-proxy | MIT (LICENSE verbatim) | 🔅 | mcp_auth DONE (feature #6) |
| 86 | mcp-oauth-gateway | **Apache-2.0** (tracker correction) | 🔅 | mcp_auth DONE (feature #6) |
| 87 | authmcp-gateway | MIT (LICENSE verbatim) | 🔅 | mcp_auth DONE (feature #6) |

## Log (ik ik karke)
- [x] Tracker bana (ye file)
- [ ] A: voice_group layer + tests
- [ ] B: stt_layer
- [ ] C: tts_layer
- [ ] D: cv/ocr/media layer
- [ ] E: vector + language layer
- [ ] F: letta/langfuse
- [ ] G: doc processing
- [ ] H: rag/search
- [ ] I: mcp auth gateways
- [ ] Final: full verify (saari layers) + snapshot + CHANGELOG


## Wave 16 Progress (2026-10-31)
- [x] **Feature feature audit** — `tools/repo_feature_audit.py`: 74 features
  mapped vs OKTIMAS layers → DONE 16 / TODO 15 / SKIP 14 / cloned-nahi 29
  (unki layers already DONE)
- [x] **Urdu NLP layer DONE** (`brain/urdu_nlp.py` + 20 tests) — features:
  urduhack (normalize/tokenize), lingua-py + langdetect (script-ratio
  detection incl. Roman-Urdu heuristic), IndicXlit (roman→urdu map,
  punctuation-preserving). Wire: master_brain `urdu ...` route. LIVE ✓
- [ ] NEXT: yt-dlp media tool → MCP-auth gateways (85-87) → letta memory →
  opencv cv-layer → fairseq mt framework

## Wave 16 Progress (2026-11-01)
- [x] **Translation layer DONE (feature #4)** — Opus-MT + IndicTrans2 dono MIT
  (LICENSE files verbatim vendored, external/mt_translations/ ORIGIN.md
  skip-reasons). Native: `brain/mt_layer.py` — 26 FLORES-200 pairs, adapter
  chain (glossary → local_model → cloud_gateway [tool_translate reuse] →
  llm_bridge [ask_routed reuse]), glossary fast-path + term hints, quality
  gates (identical/too_short/too_long), back-translation verify (forced
  pair — roman-urdu navsaanjh detect par bhi sahi), LRU cache, redacted
  audit (super_guard.AuditLog reuse). Privacy-first: cloud OFF default
  (OKTIMAS_MT_CLOUD=1 se on), NO auto-download. Tool #238 `mt` wired
  (check/config_show/pairs/models/detect/translate/batch/verify/glossary/
  cache/audit/reload). Tests 56/56 OK (offline, tmp env). Config
  brain/data/mt_config.yaml + docs/mt_layer.md. LIVE 🟢

## Wave 16 Progress (2026-11-03) — Full-suite verification (honest counts)
- [x] **Suite mystery CLOSED** — pehle jo "freeze" lagta tha wo sirf **slow
  heavy imports** tha (pandas ~3s, langgraph subtree ~8s) + mere taskkill;
  koi hang/bug nahi. DISCOVERY_OK marker ke saath discovery hamesha complete
  hoti hai.
- [x] **Per-module isolated runs (killer isolation)** — 77/77 modules in
  `tests/` green: 68 ek hi sweep mein + 4 LLM-loop modules alag re-verified
  (`advanced_agents` 11/11 — 126s, `ag2_layer` 6/6 — 10s,
  `agent_execution` 17/17 — 182s, `claude_agent` 50/50 — 18s) + 6 Nov-02
  modules (`agents_landscape` 8, `anthropic_skills` 5, `media_layer` 10,
  `ollama_bridge` 15, `prompt_packs` 13, `translation_layer` 16).
- [x] **pytest-style modules** — `test_cu_v3` (26) + `test_memory` (4) +
  `test_memory_integration` (1) = **31 passed** (py3.15 pytest 9.1.1;
  py3.10 par pytest module installed nahi — unittest discovery inhe 0
  count karta hai, is liye alag run).
- [x] **projects/ tests** — todo_cli 6 + modern_portfolio 1 = **7 OK**;
  discovery ka extra +13 = `test_all.py` re-export duplicates (6) + inhi 7.
- [x] **Voice layer regression fix** — `pipeline_view()` canonical stage
  codes lowercase (`1. vad — ...` ... `6. playback — ...`) + `voice agent`
  bina sub-command par usage line; `tests/test_voice_layer.py` **17/17 OK**.
- [x] **Verified totals:** 840 unittest (tests/) + 31 pytest + 7 projects
  = **878 tests green**; discovery 853 (unique 847 unittest); tools **250**.
- Note: pre-existing `brain/translation_layer.py` (Wave 17.5, LLM-first
  facade + `translate ...` route) ko chheda nahi — `mt_layer` uske niche
  ka deterministic/model engine hai (tool #238 `mt`); dono coexist, koi
  feature break nahi.
- [ ] NEXT: yt-dlp media tool → MCP-auth gateways (85-87) → letta memory →
  opencv cv-layer → fairseq mt framework


## Wave 17 Progress (2026-10-31) — Features 1-16 (User's NEW 20-feature list)
- [x] **#1 anthropics/skills** — 19 official Anthropic skills imported
  (`tools/import_anthropic_skills.py`, attribution MIT, name-prefix
  `anthropic-` avoid collision). Registry: pptx/docx/xlsx/pdf/
  mcp-builder/frontend-design/claude-api/skill-creator/webapp-testing...
  Junction `brain/skills -> skills` (OneDrive path fix).
- [x] **#2 simonw/claude-skills + #3 claude-skills-base** — duplicates of
  #1 (verified) — music-generation example added as
  `anthropic-music-generation`
- [x] **#4-5 docxgen/docxgenui** — tool_docx already covers (skip-dup)
- [x] **#6-10 prompt features** — `brain/prompt_packs.py`: curated 12-prompt
  starter catalog (coding/research/business/writing/language/teaching/
  security), search/add/show/stats. `prompt ...` commands.
- [x] **#11-16 awesome-agents ×6** — `brain/agents_landscape.py`:
  framework map (7 categories, OKTIMAS coverage marks), SDK catalog,
  GAP ANALYSIS (Urdu NLP + Empire Kernel + Trust = unique edges),
  top-agents consensus. `landscape ...` commands.
- [x] **#17-20 langchain/langgraph/crewAI/autogen** — 🔁 pehle se done
  (Wave 8/9/14)
- Tests: 46/46 green (5 anthropic + 13 prompt + 8 landscape + 20 urdu)
- Wire: master_brain `prompt ...`, `landscape ...` routes added


## Wave 17.5 Progress (2026-10-31) — Translation Layer DONE
- [x] **Translation layer DONE** (`brain/translation_layer.py` + 16 tests)
  — features: Opus-MT (pair registry), IndicTrans2 (urdu pivot),
  fairseq (batch interface pattern). Features:
  auto-detect (roman-urdu/urdu/en/hi/ar) → LLM-first with deterministic
  phrase-map fallback, `_explicit` no-op guard bug fixed.
  Wire: master_brain `translate ...` route. LIVE ✓ (roman→urdu offline
  path verified without LLM)
- Wire verified via live python: `detect_language('salaam dost aap
  kaise ho')` → Roman Urdu detected ✓
- [ ] NEXT: yt-dlp media tool → MCP-auth gateways → letta memory →
  opencv cv-layer

## Wave 18 Progress (2026-11-03) — Feature #5: yt-dlp media layer DONE
- [x] **License first:** yt-dlp = **Unlicense** (public domain), GitHub API
  `/repos/yt-dlp/yt-dlp/license` se verified (blob sha
  `68a49daa…`, 1211 bytes) → `external/yt_dlp/LICENSE` verbatim +
  `ORIGIN.md` (skip-reasons: extractors/jsinterp/postprocessor/plugins/
  upstream network tests).
- [x] **Native port (loose copy nahi):** `brain/media_layer.py` rewrite v1.1
  — CLI/module wrapper with: URL guard (http/https + literal localhost/
  private-IP **SSRF block**, IPv4+IPv6 ranges), quality ladder
  best/1080/720/480/360, audio extract mp3 (ffmpeg check), playlist
  **opt-in** (`--no-playlist` default), subs (manual+auto→srt) + thumbnails
  (jpg), `--max-filesize` cap (`OKTIMAS_MEDIA_MAX_MB`), `--windows-filenames`,
  deterministic `build_args`/`quality_selector`/`sanitize_filename`,
  dry-run (engine missing par bhi plan dikhta hai), metadata + formats table
  (`--dump-json`), JSONL history (keep 500) + redacted audit
  (`super_guard.AuditLog` reuse), bounded timeouts, `shell=False`,
  fail-honest messages, injectable `RUNNER` (offline tests).
- [x] **Registry:** tool **#239 `media`** (op: check/info/formats/download|
  video/audio/playlist/subs/thumb/history) — `len(TOOLS)=251` verified;
  `master_brain` ka `media ...` route pehle se maujood (koi break nahi).
- [x] **Tests:** `tests/test_media_layer.py` **54/54 OK** (offline:
  guards, argv builders, run-flow success/already/fail/size-cap/timeout/
  missing-binary/dry-run, info+formats parsing, history+audit rows
  env-isolated, dispatcher, tool boundary never-raises) + regression
  `test_tool_registry_contract`+`test_tool_wiring`+`test_tool_safety`
  **19/19 OK**.
- [x] **Docs:** `docs/media_layer.md` (commands, safety, env knobs, honest
  limitations: DNS-based SSRF not blocked, ffmpeg/engine prerequisites,
  no live-network test).
- [ ] NEXT: MCP-auth gateways (85-87) → letta memory → opencv cv-layer →
  fairseq mt framework

## Wave 19 Progress (2026-11-03) — Feature #6: MCP auth gateways DONE
- [x] **License first (correction mili):** GitHub API se verified —
  `sigbit/mcp-auth-proxy` **MIT**, `atrawog/mcp-oauth-gateway`
  **Apache-2.0** (tracker mein pehle MIT likha tha → fix), `loglux/
  authmcp-gateway` **MIT**. Teeno LICENSE files byte-for-byte vendored
  (`external/mcp_auth/<feature>/LICENSE`) + ORIGIN.md (blob shas + skip-reasons).
- [x] **Native port (stdlib-only):** `brain/mcp_auth.py` — MCP 2025-06-18
  resource-server auth model: bearer parse + constant-time API-key gate
  (sha256 registry), JWT HS256/384/512 verify (exp/nbf/iat/aud/iss, leeway,
  `alg=none` hard reject, alg allow-list), OAuth 2.1 **PKCE S256** pair +
  verify (plain reject), scope enforcement (wildcard over-grant reject),
  per-client **token bucket** (injectable clock), RFC **9728** protected-
  resource + RFC **8414** AS metadata, `WWW-Authenticate resource_metadata=`
  on 401, redacted audit (super_guard.AuditLog reuse), secrets sirf env
  (`OKTIMAS_MCP_JWT_SECRET`) — config mein sirf hashes.
- [x] **Registry:** tool **#240 `mcp_auth`** (check/config_show/clients/pkce/
  validate/gate/metadata/limits/audit/token/reload) — `len(TOOLS)=252`
  verified; master_brain route `mcpauth ...` / `mcp-auth ...` added.
- [x] **Tests:** `tests/test_mcp_auth.py` **61/61 OK** (offline + fixed
  clock: JWT edge cases, PKCE, scopes, buckets, config validate, metadata
  shapes, gate 401/403/429/200 + audit rows, tool + dispatcher); regression
  (registry contract + wiring + safety + media) **73/73 OK**.
- [x] **Live gate proof:** demo key → `allowed=True status=200 client=demo`;
  no header → `401 missing_bearer`; metadata issuer + resource URLs,
  PKCE verifier 64 chars. Config: `brain/data/mcp_auth.yaml`,
  docs: `docs/mcp_auth.md`.
- [ ] NEXT: opencv cv-layer (#22) → fairseq mt framework (#50) → langfuse observability (#59) → promptfoo eval (#60)

## Wave 20 Progress (2026-11-03) — Feature #7: letta memory DONE
- [x] **License first:** `letta-ai/letta` = **Apache-2.0** (GitHub API
  `/repos/letta-ai/letta/license`, blob sha `f75c3422…`, 10759 B) →
  `external/letta/LICENSE` verbatim + `ORIGIN.md` (skip-reasons: server app,
  services/jobs, LLM summarizer + embeddings, vector backends, ADE UI,
  upstream network tests).
- [x] **Native port (MemGPT tiers, stdlib-only):** `brain/letta_memory.py`
  — **CORE** char-limited self-editable blocks (persona/human/project +
  custom; `append` / `replace` / `set` / `add_block`; overflow = hard reject
  with remaining-chars hint, Letta behaviour), **RECALL** JSONL buffer
  (keep 2000) with term-AND search + **pagination** (`page`/`num_pages`),
  **ARCHIVAL** unbounded tier on the existing `brain/memory` SQLite store
  (reuse — koi naya schema nahi), **consolidation** (memory pressure: bhare
  block ka purana hissa archival mein + marker, summarizer injectable,
  default deterministic = no network), block **history** JSONL
  (before/after deltas) + redacted audit (super_guard.AuditLog reuse),
  `context_window()` for prompt assembly, `close_all()` store cleanup.
- [x] **Registry:** tool `letta` wired (check/blocks/get/history/append/
  replace/set/addblock/recall/search/archive_add/archive_search/consolidate/
  context/reset) — **`len(TOOLS)=253`** verified; master_brain route
  `letta ...` added (existing `memory`/`media` routes untouched).
- [x] **Tests:** `tests/test_letta_memory.py` **84/84 OK** (offline,
  env-isolated: core CRUD/overflow/persistence/labels, history+audit rows,
  recall search/pagination/cap/clear, archival insert/search/tags/count,
  consolidation threshold/marker/newest-kept/limit-safe/summarizer inject+
  failure, facade stats/context, views, tool ops incl. reset dry-run +
  confirmed + never-raises, dispatcher) + regression (registry contract +
  wiring + safety + mcp_auth + media) **218/218 OK**.
- [x] **Live tier demo:** check → 3 blocks 195/4500 chars; append →
  83/1500; overflow reject (1600 > 1500); recall search hit; archival
  insert+search hit; consolidate (block 300 limit) → 1 block moved,
  134 chars archived; context window shows `<memory_blocks>`; audit 24 rows.
- [x] **Docs:** `docs/letta_memory.md` (commands, Python API, env knobs,
  honest limits: archival LIKE search not vector, default summarizer
  deterministic, Letta server not included).

