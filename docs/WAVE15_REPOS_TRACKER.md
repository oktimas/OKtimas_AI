# Wave 15 — 87 Repos Integration Tracker

> **Status legend:** 🔅 = humara integration DONE (native port + tests +
> provenance + docs) | 🔁 = pattern already covered (module evidence) |
> ⏭ = pattern-only skip (binary/dup) | ⬜ = pending
>
> ⚠️ **Reconstruction note (2026-11-04):** original
> `docs/WAVE15_REPOS_TRACKER.md` aur `memory-bank/REPOS_87_LIST.md` server
> restart ke baad workspace se gayab mile (OneDrive sync/restore; repo mein
> abhi koi git commit nahi hai, recycle bin mein bhi nahi). Ye file
> **verified evidence** se reconstruct ki gayi hai: `brain/*.py` module
> docstrings (kaunsa upstream pattern kis module mein hai) + is session ke
> real test runs. Waves 1-17 ke original detailed logs restore nahi ho
> sake — OneDrive version history se original mil jaye to merge kar lena.
> Canonical 87-repo list: `memory-bank/FEATURES_87_LIST.md`.

## Group A: Voice / STT / TTS (1-19)

| # | Repo | Status | Evidence |
|---|---|---|---|
| 1 | livekit/agents | 🔁 | voice_layer — VoicePipelineAgent stages (vad/turn/stt/llm/tts) |
| 2 | pipecat-ai/pipecat | 🔁 | voice_layer — pipeline services + turn detect |
| 3 | pipecat-ai/pipecat-flows | 🔁 | voice_layer — dialog flow name→steps |
| 4 | pipecat-ai/skills | 🔁 | voice_layer — skill stage registry |
| 5 | livekit/livekit | 🔅 | **livekit_infra DONE (repo #5, 2026-11-30)** — Apache-2.0, LICENSE+NOTICE verbatim (`external/livekit_infra/`, SHA256 `3DDF9BE5…`): room registry, participant grants, simulayer tracks (q/h/m/f), SFU fan-out planner, stdlib HS256 JWT tokens, hash-linked redacted audit; `brain/livekit_infra.py`, tool `livekit_infra`, route `livekit_infra`, `tests/test_livekit_infra.py` **46/46 OK**, `docs/livekit_infra.md` |
| 6 | livekit/sip | 🔅 | **livekit_sip DONE (repo #6, 2026-11-30)** — Apache-2.0, LICENSE.txt+NOTICE verbatim (`external/livekit_sip/`, SHA256 `3DDF9BE5…`): SIP URI parsing, endpoint registry, dialog FSM, codec negotiation, DTMF, transfer, conference bridge, CDR + redacted audit; `brain/livekit_sip.py`, tool `livekit_sip`, route `livekit_sip`, `tests/test_livekit_sip.py` **41/41 OK**, `docs/livekit_sip.md` |
| 7 | snakers4/silero-vad | 🔁 | voice_layer — energy VAD threshold |
| 8 | pipecat-ai/smart-turn | 🔁 | voice_layer — silence-duration endpointing |
| 9 | openai/whisper | 🔁 | voice_layer — STT engine registry |
| 10 | SYSTRAN/faster-whisper | 🔁 | voice_layer — STT engine registry |
| 11 | ggml-org/whisper.cpp | 🔁 | voice_layer — STT engine registry |
| 12 | OpenNMT/CTranslate2 | 🔅 | **ctranslate2 DONE (repo #12, 2026-11-30)** — MIT, LICENSE verbatim (`external/ctranslate2/`, SHA256 `9C508DB5…`): quantization registry, Urdu-safe tokenizer, injectable batched translation with beam/length-penalty/cache, benchmark, redacted audit; `brain/ctranslate2_layer.py`, tool `ctranslate2`, route `ctranslate2`, `tests/test_ctranslate2_layer.py` **30/30 OK**, `docs/ctranslate2_layer.md` |
| 13 | hexgrad/kokoro | 🔁 | voice_layer — TTS engine registry |
| 14 | thewh1teagle/kokoro-onnx | 🔁 | voice_layer — TTS engine registry |
| 15 | rhasspy/piper | 🔁 | voice_layer — TTS engine registry |
| 16 | coqui-ai/TTS | 🔁 | voice_layer — TTS engine registry |
| 17 | xiph/rnnoise | 🔁 | voice_layer — noise gate (energy floor) |
| 18 | livekit-examples/agent-starter-node | 🔁 | pattern covered by `brain/voice_layer.py` + new `brain/livekit_infra.py` (worker/room/participant/track flow); example app itself is a TS demo, not separately ported (2026-11-30) |
| 19 | pipecat-ai/pipecat (dup #2) | ⏭ | duplicate |

## Group B: Media / CV (21-38)

| # | Repo | Status | Evidence |
|---|---|---|---|
| 21 | FFmpeg/FFmpeg | ⏭ | binary pattern (LGPL/GPL; system binary) |
| 22 | opencv/opencv | 🔅 | **cv_layer DONE (repo #8)** — Apache-2.0, LICENSE verbatim |
| 23 | yt-dlp/yt-dlp | 🔅 | **media_layer v1.1 DONE (repo #5)** — Unlicense |
| 24 | Breakthrough/PySceneDetect | 🔅 | **scene_detect DONE (repo #24, 2026-11-30)** — BSD-3-Clause, LICENSE verbatim (`external/scene_detect/`, SHA256 `6C13853E…`): content/adaptive/histogram detectors, scene builder, JSONL export, redacted audit; `brain/scene_detect_layer.py`, tool `scene_detect`, route `scene_detect`, `tests/test_scene_detect_layer.py` **24/24 OK**, `docs/scene_detect_layer.md` |
| 25 | openai/whisper (dup #9) | ⏭ | duplicate |
| 26 | m-bain/whisperX | 🔅 | **audio_align DONE (repo #26, 2026-11-30)** — BSD-2-Clause (local clone LICENSE, `external/audio_align/LICENSE_whisperX.txt`, SHA256 `9CC4CA22…`): shared `brain/audio_align_layer.py`, tool `audio_align`, `tests/test_audio_align_layer.py` **25/25 OK** |
| 27 | faster-whisper (dup #10) | ⏭ | duplicate |
| 28 | pyannote/pyannote-audio | 🔅 | **audio_align DONE (repo #28)** — MIT (local clone LICENSE, `external/audio_align/LICENSE_pyannote_audio.txt`, SHA256 `210681E3…`): diarization + speaker stats in `brain/audio_align_layer.py` |
| 29 | ultralytics/ultralytics | 🔅 | **vision_detect DONE (repo #29, 2026-11-30)** — AGPL-3.0 (local clone LICENSE, `external/vision_detect/LICENSE_ultralytics.txt`, SHA256 `E0EEDBA6…`): shared `brain/vision_detect_layer.py`, tool `vision_detect`, `tests/test_vision_detect_layer.py` **29/29 OK** |
| 30 | tesseract-ocr/tesseract | 🔅 | **vision_detect DONE (repo #30)** — Apache-2.0 (GitHub raw LICENSE, `external/vision_detect/LICENSE_tesseract.txt`, SHA256 `CFC7749B…`): OCR line layout/read order in `brain/vision_detect_layer.py` |
| 31 | PaddlePaddle/PaddleOCR | 🔅 | **vision_detect DONE (repo #31)** — Apache-2.0 (GitHub raw LICENSE, `external/vision_detect/LICENSE_PaddleOCR.txt`, SHA256 `3840C5C0…`): weighted OCR confidence in `brain/vision_detect_layer.py` |
| 32 | facebookresearch/sam2 | 🔅 | **vision_detect DONE (repo #32)** — Apache-2.0 (local clone LICENSE, `external/vision_detect/LICENSE_sam2.txt`, SHA256 `1EB85FC9…`): seed region growing + mask RLE in `brain/vision_detect_layer.py` |
| 33 | QwenLM/Qwen3-VL | 🔅 | **video_vl DONE (repo #33, 2026-11-30)** — Apache-2.0 (local clone LICENSE, `external/video_vl/LICENSE_Qwen3-VL.txt`, SHA256 `1EB85FC9…`): shared `brain/video_vl_layer.py`, tool `video_vl`, `tests/test_video_vl_layer.py` **29/29 OK** |
| 34 | PKU-YuanGroup/Video-LLaVA | 🔅 | **video_vl DONE (repo #34)** — Apache-2.0 (GitHub raw LICENSE, `external/video_vl/LICENSE_VideoLLaVA.txt`, SHA256 `C71D239D…`): frame sampling + caption templates in `brain/video_vl_layer.py` |
| 35 | LLaVA-VL/LLaVA-NeXT | 🔅 | **video_vl DONE (repo #35)** — Apache-2.0 (GitHub raw LICENSE, `external/video_vl/LICENSE_LLaVA-NeXT.txt`, SHA256 `C71D239D…`): injectable caption model hook in `brain/video_vl_layer.py` |
| 36 | DAMO-NLP-SG/VideoLLaMA3 | 🔅 | **video_vl DONE (repo #36)** — Apache-2.0 (GitHub raw LICENSE, `external/video_vl/LICENSE_VideoLLaMA3.txt`, SHA256 `C71D239D…`): clip index + visual QA in `brain/video_vl_layer.py` |
| 37 | OpenGVLab/InternVL | 🔅 | **video_vl DONE (repo #37)** — MIT (GitHub raw LICENSE, `external/video_vl/LICENSE_InternVL.txt`, SHA256 `8F03D25F…`): tag→caption patterns in `brain/video_vl_layer.py` |
| 38 | NVIDIA video-search-and-summarization | 🔅 | **video_vl DONE (repo #38)** — upstream LICENSE verbatim (`external/video_vl/LICENSE_video_search.txt`, SHA256 `04F67B8F…`): cosine clip search + extractive summary in `brain/video_vl_layer.py` |

## Group C: Orchestration / Vector / Language (39-49)

| # | Repo | Status | Evidence |
|---|---|---|---|
| 39 | langchain-ai/langgraph | 🔁 | flow_layer — Graph/nodes/edges/END |
| 40 | chroma-core/chroma | 🔅 | **reconciled (2026-11-30)** — `brain/chroma_layer.py` + `tests/test_chroma_integration.py`,`test_chroma_native.py` **161/161 OK** (stdlib local vector-store pattern; no external Chroma server required) |
| 41 | facebookresearch/faiss | 🔅 | **reconciled (2026-11-30)** — `brain/faiss_layer.py` + `tests/test_faiss_layer.py` **55/55 OK** (local vector index pattern; stdlib/math-backed) |
| 42 | qdrant/qdrant | 🔅 | **reconciled (2026-11-30)** — `brain/qdrant_layer.py` + `tests/test_qdrant_integration.py` **2/2 OK** (local integration layer; external Qdrant service not required by tests) |
| 43 | facebookresearch/fastText | 🔅 | **fasttext DONE (repo #43, 2026-11-30)** — MIT (local clone `D:\github_research\repos\fastText\LICENSE`, `external/fasttext/LICENSE_fasttext.txt`): `brain/fasttext_layer.py` (char n-gram supervised classifier/predict/prob, hashed embeddings, similarity), tool `fasttext`, `tests/test_fasttext_layer.py` **12/12 OK**; no pretrained binary model, stdlib-only |
| 44 | pemistahl/lingua-py | 🔅 | **lang_detect DONE (repo #44, 2026-11-30)** — Apache-2.0 (GitHub raw LICENSE, `external/lang_detect/LICENSE_lingua_py.txt`, SHA256 `C71D239D…`): shared `brain/lang_detect_layer.py`, tool `lang_detect`, `tests/test_lang_detect_layer.py` **26/26 OK** |
| 45 | google/cld3 | 🔅 | **lang_detect DONE (repo #45)** — Apache-2.0 (local clone `D:\github_research\repos\cld3`, `external/lang_detect/LICENSE_cld3.txt`, SHA256 `2A2C2581…`): script/n-gram ID ported in `brain/lang_detect_layer.py` |
| 46 | Mimino666/langdetect | 🔅 | **lang_detect DONE (repo #46)** — Apache-2.0 (local clone, `external/lang_detect/LICENSE_langdetect.txt`, SHA256 `8AFBC48E…`): trainable language profiles in `brain/lang_detect_layer.py` |
| 47 | urduhack/urduhack | 🔅 | **reconciled (2026-11-30)** — `brain/urdu_nlp.py` + `tests/test_urdu_nlp.py` **20/20 OK** (stdlib Urdu normalization/tokenize/patterns) |
| 48 | AI4Bharat/IndicXlit | 🔅 | **indic_translit DONE (repo #48, 2026-11-30)** — MIT (GitHub raw LICENSE, `external/indic_translit/LICENSE_IndicXlit.txt`, SHA256 `76314452…`): shared `brain/indic_translit_layer.py`, tool `indic_translit`, `tests/test_indic_translit_layer.py` **29/29 OK** |
| 49 | indic_transliteration_py | 🔅 | **indic_translit DONE (repo #49)** — MIT (GitHub raw LICENSE.txt, `external/indic_translit/LICENSE_indic_transliteration_py.txt`, SHA256 `71E0BD64…`): de-romanization + cross-script map in `brain/indic_translit_layer.py` |

## Group D: MT framework / translation (50-52)

| # | Repo | Status | Evidence |
|---|---|---|---|
| 50 | facebookresearch/fairseq | 🔅 | **fairseq_layer DONE (repo #9)** — MIT, LICENSE verbatim (BPE + BLEU/chrF/TER + batch + registry) |
| 51 | AI4Bharat/IndicTrans2 | 🔅 | **mt_layer DONE (repo #4)** — MIT, LICENSE verbatim |
| 52 | Helsinki-NLP/Opus-MT | 🔅 | **mt_layer DONE (repo #4)** — MIT, LICENSE verbatim |

## Group E: Memory (53-54)

| # | Repo | Status | Evidence |
|---|---|---|---|
| 53 | mem0ai/mem0 | 🔁 | memory_layer (add/search/get + namespace + salience) |
| 54 | letta-ai/letta | 🔅 | **letta_memory DONE (repo #7)** — Apache-2.0, LICENSE verbatim |

## Duplicates (55-58)

| # | Repo | Status |
|---|---|---|
| 55-58 | dups (#9, #10, #15, #16) | ⏭ duplicate |

## Group F: Observability / Eval (59-60)

| # | Repo | Status | Evidence |
|---|---|---|---|
| 59 | langfuse/langfuse | 🔅 | **langfuse_layer DONE (repo #10-nayi, Wave 23)** — split MIT-Expat core + ee/ proprietary skip, LICENSE verbatim (traces + spans + gens cost-by-model + prompts + datasets + prune) |
| 60 | promptfoo/promptfoo | 🔅 | **promptfoo Eval Layer DONE (repo #11-nayi / #60-purani, Wave 24)** —
native Python port (promptfoo/promptfoo **MIT**; LICENSE verbatim sha
af3fa111…, 1053 B — `external/promptfoo/LICENSE` + `ORIGIN.md`).
`brain/promptfoo_layer.py` v2.0: 18 assertion types (equals/not_equals/
contains/icontains/not_contains/starts_with/ends_with/regex/contains-
all|any/icontains-all|any/is-json(+keys)/is-python SAFE-AST/len_min|max/
latency_ms/cost/safety_refusal/is_valid_url/llm_rubric injectable judge),
builtin providers (echo/upper/lower/reverse/strip/redact/safe/json) +
register_provider, matrix run + run_all suite report (pass-rate/p50/p95),
redteam packs injection(6)+harmful(5) refusal markers, cache, prune
keep-200, clean confirm-gated, tool never-raises, dispatcher
`promptfoo ...` / `pf ...`. `brain/promptfoo_integration.py` shim v2
(4 legacy fns). `tests/test_promptfoo_layer.py` **104/104 OK**; demo
5/5 harmful + 6/6 injection = 100% refused; registry tool `promptfoo`
(8 params, 14 ops) wired; master_brain route `^(promptfoo|pf)\b`;
docs `docs/promptfoo_layer.md`. |

## Group G: Docs / RAG (61-73)

| # | Repo | Status |
|---|---|---|
| 61 | docling-project/docling | 🔅 | **doc_struct DONE (repo #61, 2026-11-30)** — MIT (staged LICENSE, `external/doc_struct/LICENSE_docling.txt`): shared `brain/doc_struct_layer.py`, tool `doc_struct`, `tests/test_doc_struct_layer.py` **13/13 OK** |
| 62 | docling-project/docling-agent | 🔅 | **doc_struct DONE (repo #62)** — MIT (public GitHub raw LICENSE fetched 2026-11-30, `external/doc_struct/LICENSE_docling_agent.txt`): agent-style extraction plan in `brain/doc_struct_layer.py` |
| 63 | microsoft/markitdown | 🔅 | **doc_extract DONE (repo #63, 2026-11-30)** — MIT (GitHub raw LICENSE, `external/doc_extract/LICENSE_markitdown.txt`, SHA256 `C2CFCCB8…`): shared `brain/doc_extract_layer.py`, tool `doc_extract`, `tests/test_doc_extract_layer.py` **29/29 OK** |
| 64 | Unstructured-IO/unstructured | 🔅 | **doc_struct DONE (repo #64)** — Apache-2.0 (staged LICENSE, `external/doc_struct/LICENSE_unstructured.txt`): element extraction/chunking/metadata patterns in `brain/doc_struct_layer.py` |
| 65 | pymupdf/PyMuPDF | 🔅 | **doc_extract DONE (repo #65)** — AGPL-3.0 (`COPYING` verbatim, `external/doc_extract/COPYING_PyMuPDF.txt`, SHA256 `57C8FF33…`): page/text-block model + extract + search in `brain/doc_extract_layer.py` |
| 66 | tesseract (dup #30) | ⏭ duplicate |
| 67 | jsvine/pdfplumber | 🔅 | **doc_extract DONE (repo #67)** — MIT (GitHub raw `stable/LICENSE.txt`, `external/doc_extract/LICENSE_pdfplumber.txt`, SHA256 `0D48994D…`): `table_extract` in `brain/doc_extract_layer.py` |
| 68 | python-openxml/python-docx | 🔅 | **doc_extract DONE (repo #68)** — MIT (GitHub raw LICENSE, `external/doc_extract/LICENSE_python_docx.txt`, SHA256 `7652F271…`): `docx_parse` JSON-spec model in `brain/doc_extract_layer.py` |
| 69 | run-llama/llama_index | 🔅 | **reconciled (2026-11-30)** — `brain/llama_index_layer.py` + `tests/test_llama_index_layer.py`,`test_llama_index_advanced.py` **21/21 OK** |
| 70 | langchain-ai/langchain | 🔅 | **reconciled (2026-11-30)** — `brain/langchain_layer.py` + `tests/test_langchain_layer.py`,`test_langchain_integration.py` **27/27 OK** |
| 71 | deepset-ai/haystack | 🔅 | **reconciled (2026-11-30)** — `brain/haystack_layer.py` + `tests/test_haystack_layer.py`,`test_haystack_integration.py` **6/6 OK** |
| 72 | chroma (dup #40) | ⏭ duplicate |
| 73 | faiss (dup #41) | ⏭ duplicate |

## Group H: Search / Code / Agent SDK / MCP (74-87)

| # | Repo | Status | Evidence |
|---|---|---|---|
| 74 | BurntSushi/ripgrep | 🔅 | **fast_search DONE (repo #74, 2026-11-30)** — MIT/Unlicense (local clone `D:\github_research\repos\ripgrep`, `external/fast_search/LICENSE-MIT_ripgrep.txt`, `UNLICENSE_ripgrep.txt`): `brain/fast_search_layer.py`, tool `fast_search`, `tests/test_fast_search_layer.py` **13/13 OK** |
| 75 | Aider-AI/aider | 🔁 | aider_layer — repo map + edit loop pattern |
| 76 | tree-sitter/tree-sitter | 🔅 | **code_parse DONE (repo #76, 2026-11-30)** — MIT (GitHub raw LICENSE staged, `external/code_parse/LICENSE_tree-sitter.txt`): `brain/code_parse_layer.py`, tool `code_parse`, `tests/test_code_parse_layer.py` **12/12 OK** |
| 77 | anthropics/claude-agent-sdk-python | 🔁 | claude_agent.py — optional SDK runtime (tests 50) |
| 78 | anthropics/claude-agent-sdk-typescript | 🔅 | **reconciled (2026-11-30)** — `brain/claude_agent.py` + `tests/test_claude_agent.py` **50/50 OK** (local agent-sdk pattern port; no TS runtime dependency) |
| 79 | anthropics/claude-agent-sdk-demos | 🔁 | prompt_packs / anthropic_skills skill packs |
| 80 | modelcontextprotocol/servers | 🔅 | **reconciled (2026-11-30)** — `brain/mcp_layer.py` + `tests/test_mcp_layer.py`,`test_mcp_auth.py`,`test_mcp_integration.py` **71/71 OK** |
| 81 | pandas-dev/pandas | 🔅 | **dataframe DONE (repo #81, 2026-11-30)** — BSD-3-Clause (GitHub raw LICENSE staged, `external/dataframe/LICENSE_pandas.txt`): `brain/dataframe_layer.py`, tool `dataframe`, `tests/test_dataframe_layer.py` **15/15 OK** |
| 82 | mcp servers (dup #80) | ⏭ duplicate |
| 83 | ComposioHQ/composio | 🔅 | **reconciled (2026-11-30)** — `brain/composio_layer.py` + `tests/test_composio_integration.py` **4/4 OK** (local integration layer; external Composio service not required by tests) |
| 84 | NangoHQ/nango | 🔅 | **oauth_hub DONE (repo #84, 2026-11-30)** — upstream LICENSE verbatim (`external/oauth_hub/LICENSE_nango.txt`); pattern port only (no Nango server/network/OAuth flows): `brain/oauth_hub_layer.py`, tool `oauth_hub`, `tests/test_oauth_hub_layer.py` **12/12 OK** |
| 85 | sigbit/mcp-auth-proxy | 🔅 | **mcp_auth DONE (repo #6)** — bearer/JWT/PKCE/scope/token-bucket |
| 86 | atrawog/mcp-oauth-gateway | 🔅 | **mcp_auth DONE (repo #6)** — license correction: **Apache-2.0** (MIT nahi) |
| 87 | loglux/authmcp-gateway | 🔅 | **mcp_auth DONE (repo #6)** — metadata + WWW-Authenticate |

## Wave 18 — Repo #5: yt-dlp media layer (verified)

- [x] License: **Unlicense** (public domain) — `external/yt_dlp/LICENSE` verbatim.
- [x] Native port `brain/media_layer.py` v1.1: SSRF guard, quality ladder,
  audio mp3, playlist opt-in, subs/thumb, `--max-filesize`,
  `sanitize_filename`, dry-run (engine missing par bhi), info/formats
  `--dump-json`, JSONL history (keep 500), redacted audit, injectable
  `RUNNER`, `shell=False`.
- [x] Tests: **54/54 OK**; tool `media` wired; `docs/media_layer.md`.

## Wave 19 — Repo #6: MCP auth (verified)

- [x] `brain/mcp_auth.py`: bearer parse, constant-time API-key gate (sha256),
  JWT HS256/384/512 + exp/nbf/iat/aud/iss, `alg=none` reject, PKCE S256,
  exact scopes, token bucket, RFC 9728/8414 metadata, `WWW-Authenticate`,
  redacted audit; secrets sirf env.
- [x] Tests: **61/61 OK**; live gate demo 200/401; tool `mcp_auth`;
  `brain/data/mcp_auth.yaml`, `external/mcp_auth/` (3 LICENSE + ORIGIN),
  `docs/mcp_auth.md`; master_brain route `mcpauth|mcp-auth`.
- [x] License correction recorded: `atrawog/mcp-oauth-gateway` = **Apache-2.0**.

## Wave 20 — Repo #7: letta memory (verified)

- [x] License: **Apache-2.0** (blob sha `f75c3422…`, 10759 B) —
  `external/letta/LICENSE` verbatim + `ORIGIN.md`.
- [x] `brain/letta_memory.py`: CORE char-limited self-editable blocks
  (append/replace/set/add_block, overflow hard reject), RECALL JSONL buffer
  (keep 2000, term-AND search, pagination), ARCHIVAL on `brain/memory` store
  (reuse), consolidation (marker + injectable summarizer), block history
  JSONL, redacted audit, `context_window()`, `close_all()`.
- [x] Tests: **84/84 OK** (offline, env-isolated); tool `letta` wired;
  `docs/letta_memory.md`; live demo passed; regression **218/218**.

## Wave 21 — Repo #8: opencv CV layer (verified, 2026-11-04)

- [x] License: **Apache-2.0** (5.x, blob sha `d6456956…`, 11358 B) —
  `external/opencv/LICENSE` verbatim + `ORIGIN.md` (skip-reasons: C++
  core/build, DNN models, videoio, highgui, cascade zoo, contrib).
- [x] `brain/cv_layer.py`: info / quality (Laplacian blur + brightness +
  contrast + verdict) / resize (exact, aspect, fit) / thumbnail (never
  upscales) / crop / rotate / grayscale / edges (Canny density) / diff
  (mean-abs + changed %, PIL fallback) / faces (Haar) / qr (decode) /
  deskew (Hough + auto-rotate).
- [x] Safety: URL reject, extension allow-list, `OKTIMAS_CV_MAX_MB` (64MB),
  80 MP pixel-bomb guard, writes sirf `OKTIMAS_CV_OUT`, traversal-proof
  names, redacted audit, no network.
- [x] Tests: `tests/test_cv_layer.py` **93/93 OK**; regression
  (registry contract + wiring + safety + cv + letta + mcp_auth + media)
  **311/311 OK**.
- [x] Registry: tool `cv` wired — **`len(TOOLS)=254`**; master_brain route
  `cv ...` / `opencv ...`.
- [x] Live demo: info 640x480 0.31 MP, quality blur 5851 sharp, resize
  320x240, thumb 128x96, crop, rotate 15°, gray, edges 15.39%,
  diff engine=numpy, faces/QR none on blank, deskew straight, URL guard
  `url_rejected`, audit 7 rows (`tool=cv risk=local-file`), 6 out files.
- [x] Docs: `docs/cv_layer.md`.

## Wave 22 — Repo #9: fairseq MT framework (verified, 2026-11-04)

- [x] License: **MIT** (blob sha `b96dcb04…`, 1086 B) —
  `external/fairseq/LICENSE` verbatim + `ORIGIN.md` (skip-reasons: training
  loop, binarized format, model zoo weights, CUDA/fairseq2 runtime,
  example recipes, upstream GPU tests).
- [x] `brain/fairseq_layer.py`: normalize/tokenize/detokenize (Moses-style,
  Urdu + English punctuation, apostrophe-safe), `BPE` trainer + encoder +
  decoder (subword-nmt pattern, deterministic, JSON persist), metrics
  (corpus + sentence BLEU with brevity penalty + effective orders, chrF β=2,
  TER token edit rate, length ratio, exact match, `evaluate()` bundle),
  `translate_batch()` (batching, retries, JSONL cache, progress, dry-run),
  `load_parallel` + `filter_pairs` (min/max tokens, ratio, dedupe) +
  `backtranslate` (injectable), experiment registry (`log_run`/`list_runs`/
  `best_run`, config sha256).
- [x] Safety: URL reject, ext allow-list, `OKTIMAS_FAIRSEQ_MAX_MB` (16MB),
  writes sirf `OKTIMAS_FAIRSEQ_WORK`, traversal-proof names, redacted audit,
  zero network (translator injectable; CLI dry-run).
- [x] Tests: `tests/test_fairseq_layer.py` **113/113 OK**; regression
  (registry contract + wiring + safety + fairseq + cv + letta + mcp_auth +
  media + mt_layer) **480/480 OK**.
- [x] Registry: tool `fairseq` wired — **`len(TOOLS)=255`**; master_brain
  route `fairseq ...` / `mtf ...`.
- [x] Live demo: 255 tools; BPE 24 merges/11 words; eval BLEU 78.53 /
  chrF 85.19 / TER 14.29% (3 lines); batch dry-run 2 batches; real batch
  3/3 ok; cache hits 3; registry run hash `4c56b7099da3b004`; audit 7 rows.
- [x] Docs: `docs/fairseq_layer.md`.

## Wave 23 — Repo #10-nayi-list: langfuse observability (verified, 2026-11-04)

- [x] License: **split** — root LICENSE blob sha `eaa2e5e4…`, 1646 B,
  copyright ClickHouse Inc.; core/SDK = **MIT-Expat**, `ee/` folders =
  proprietary. `external/langfuse/LICENSE` verbatim + `ORIGIN.md`
  (skip-reasons: ee/ dirs proprietary, TS server + ClickHouse/Postgres,
  ingestion HTTP API, python/JS SDK batch, webhooks/RBAC, dashboard UI).
- [x] `brain/langfuse_layer.py`: SQLite store (`brain/data/langfuse.db`,
  WAL + `_OPEN_CONN` + `close_all()`), traces (create/end/list/filter/
  get composite), observations = spans (parent timeline) + generations
  (model/usage/cost), events, scores (trace-anchored + `score_mean`),
  prompts (auto-version, labels production/staging, usage counter,
  `render()` {{vars}} + missing-vars reject), datasets (items + runs
  accuracy), analytics (cost by model + error rate + latency
  p50/p95/p99), prune keep-caps (3000/10000/300, tie-break rowid),
  compute_cost (price file globs `gpt*` + `default`, per-1K),
  SECRET_RE redaction (sk-/gsk_/AIza/Bearer/ya29./api_key, 2000-char
  cap) at write time, redacted audit rows (super_guard reuse),
  `Observe` facade, 24-op `tool_langfuse` (never raises), dispatcher
  `langfuse ...` / `obs ...`.
- [x] Safety: local-only (SQLite WAL), zero network, secrets redact,
  clean op dry-run + `confirm=yes`, audit `tool:"langfuse"`.
- [x] Tests: `tests/test_langfuse_layer.py` **91/91 OK** (fixes: INSERT
  placeholder count 16→17, prune tie-break, get_prompt label loop
  rewrite, close_all self-ref bug, ds_add/err split-line syntax,
  compute_cost fnmatch); regression (registry contract + wiring +
  safety + langfuse + fairseq + cv + letta + mcp_auth + media +
  mt_layer) **571/571 OK**; pytest 31/31 OK (py3.15).
- [x] Registry: tool `langfuse` (16 params) wired — **`len(TOOLS)=256`**;
  master_brain route `^(langfuse|obs)\b`.
- [x] Live demo: trace `crm empire task` + 2 spans + generation
  (usage 1200/300) + event + score 0.94 + end 830ms; **db leak-proof 0**
  (sk- string never stored); registry call op=version/bogus OK;
  route positives (langfuse/obs) + negatives (observer/obscure) OK.
- [x] Docs: `docs/langfuse_layer.md`.
- [x] Note: kisi purane run ka **zombie dev-server** (pid 11476, port
  8014+8000 ghair-killable ghost) ne modern_portfolio project test
  block kiya — fix: `OKTIMAS_PORTFOLIO_PORT` /
  `OKTIMAS_PORTFOLIO_SECONDARY_PORT` env overrides
  (`server.py` + `tests/test_server.py`, defaults 8014/8000 unchanged);
  zombie report kiya, reboot par apne aap clear hoga.

## Counts (verified 2026-11-14, Wave 25)

- `MODULES 83` (brain module count — +1 nemo_guardrails_layer); unittest
  sum **~1477** (Wave 24 ~1430 + nemo_guardrails **47/47**); pytest-style
  **31** (py3.15, verified); `projects/` **7**; total green **~1515**;
  tools **257 core** + nemo_guardrails registered (8 params); len(TOOLS)
  measured 470 with dynamic user-tools. Scoped regression **299/299 OK**
  (nemo_guardrails + promptfoo + langfuse + super_guard + wiring +
  safety).

## NEXT

Repo #11-nayi **promptfoo DONE** (Wave 24) → **Repo #12: Super** (#2-nayi
fitzyracing1/Super) **DONE** → **Repo #13: NVIDIA-NeMo/Guardrails**
(#3, nemo_rails align) **DONE** (Wave 25) → **Repo #14: presidio** (#4)
**DONE** (Wave 26) → **Repo #15: SWE-bench** (#5) **DONE** (Wave 27) →
**Repo #16: scikit-learn** (#31-nayi) **DONE** (Wave 28) → **Repo #17:
xgboost** (#32-nayi) **DONE** (Wave 29) → **Repo #18: LightGBM** (#33-nayi)
**DONE** (Wave 30) → **Repo #19: transformers** (#34-nayi) **DONE** (Wave 31) →
**Repo #20: peft** (#35-nayi) **DONE** (Wave 32) — vendor external/peft
(Apache-2.0), brain/peft_layer.py port, tests/test_peft_layer.py **29/29 OK**,
docs/peft_layer.md, registry tool `peft` (14 params), master_brain route
`^(peft\|peft-layer)\b` → handle_peft_command. → **Repo #21: unsloth** (#36-nayi)
**DONE** (Wave 33) — vendor external/unsloth (Apache-2.0),
brain/unsloth_layer.py port, tests/test_unsloth_layer.py **30/30 OK**,
docs/unsloth_layer.md, registry tool `unsloth` (14 params), master_brain route
`^(unsloth)\b` → handle_unsloth_command. → **Repo #22: ollama** (#37-nayi)
**DONE** (Wave 34) — vendor external/ollama (MIT),
brain/ollama_layer.py port, tests/test_ollama_layer.py **32/32 OK**,
docs/ollama_layer.md, registry tool `ollama` (16 params), master_brain route
`^(ollama)\b` → handle_ollama_command. → **Repo #23: vllm** (#38-nayi)
**DONE** (Wave 35) — vendor external/vllm (Apache-2.0),
brain/vllm_layer.py port, tests/test_vllm_layer.py **33/33 OK**,
docs/vllm_layer.md, registry tool `vllm` (18 params), master_brain route
`^(vllm)\b` → handle_vllm_command. → **Repo #24: llama.cpp** (#39-nayi)
**DONE** (Wave 36) — vendor external/llama_cpp (MIT),
brain/llama_cpp_layer.py port, tests/test_llama_cpp_layer.py **36/36 OK**,
docs/llama_cpp_layer.md, registry tool `llama_cpp` (19 params), master_brain route
`^(llama_cpp|llama)\b` → handle_llama_cpp_command. → **Repo #25: ray** (#40-nayi)
**DONE** (Wave 37) — vendor external/ray (Apache-2.0),
brain/ray_layer.py port, tests/test_ray_layer.py **55/55 OK**,
docs/ray_layer.md, registry tool `ray` (26 params), master_brain route
`^(ray)\b` → handle_ray_command. → **Repo #26: optuna** (#41-nayi)
**DONE** (Wave 38) — vendor external/optuna (MIT),
brain/optuna_layer.py port, tests/test_optuna_layer.py **38/38 OK**,
docs/optuna_layer.md, registry tool `optuna` (14 params), master_brain route
`^(optuna)\b` → handle_optuna_command. → **Repo #27: shap** (#42-nayi)
**DONE** (Wave 39) — vendor external/shap (MIT),
brain/shap_layer.py port, tests/test_shap_layer.py **42/42 OK**,
docs/shap_layer.md, registry tool `shap` (12 params), master_brain route
`^(shap)\b` → handle_shap_command. → **Repo #28: deepeval** (#43-nayi)
**DONE** (Wave 40) — vendor external/deepeval (Apache-2.0),
brain/deepeval_layer.py port, tests/test_deepeval_layer.py **47/47 OK**,
docs/deepeval_layer.md, registry tool `deepeval` (14 params), master_brain route
`^(deepeval)\b` → handle_deepeval_command. → **Repo #29: wandb** (#44-nayi)
**DONE** (Wave 41) — vendor external/wandb (MIT),
brain/wandb_layer.py port, tests/test_wandb_layer.py **66/66 OK**,
docs/wandb_layer.md, registry tool `wandb` (16 params), master_brain route

`^(mlflow)\b` → handle_mlflow_command. → **Repo #30: mlflow** (#45-nayi)
**DONE** (Wave 42) — vendor external/mlflow (Apache-2.0),
brain/mlflow_layer.py port, tests/test_mlflow_layer.py **76/76 OK**,
docs/mlflow_layer.md, registry tool `mlflow` (18 params), master_brain route

^(dvc) → handle_dvc_command. → **Repo #32: dvc** (#45-nayi)
`^(dvc)\b` → handle_dvc_command. → **Repo #32: dvc** (#45-nayi)

✅ **DISK OK: C: ~1.30 GB free**. Above 1 GB threshold — safe to continue.

🛡 **Live corruption note:** 11 older brain files still broken
(NULL-byte: vllm/socketio/automerge/yjs; else-block: metagpt; mid-corruption:
agent_framework/chatdev/langchain/mcp/sk/smolagents). NOT lightgbm scope —
flagged for separate repair wave.

- **Git commit** — all Wave 22-30 changes uncommitted; commit only on
  Hassan's say-so.
## Part M — REMAINING REPOS (#85–#153), 69 rows

M #85. qelectrotech-source-mirror (https://github.com/qelectrotech/qelectrotech-source-mirror)
M #86. WireViz (https://github.com/wireviz/WireViz)
M #87. dwsim (https://github.com/DanWBR/dwsim)
M #88. idaes-pse (https://github.com/IDAES/idaes-pse)
M #89. pyomo (https://github.com/Pyomo/pyomo)
M #90. pandapower (https://github.com/e2nIEE/pandapower)
M #91. dexpi (https://gitlab.com/dexpi)
M #92. PySpice (https://github.com/PySpice-org/PySpice)
M #93. Xyce (https://github.com/Xyce/Xyce)
M #94. qucs_s (https://github.com/ra3xdh/qucs_s)
M #95. skidl (https://github.com/devbisme/skidl)
M #96. lcapy (https://github.com/mph-/lcapy)
M #97. pyvisa (https://github.com/pyvisa/pyvisa)
M #98. kicad (https://gitlab.com/kicad/code/kicad)
M #99. ODM (https://github.com/OpenDroneMap/ODM)
M #99.1. WebODM (https://github.com/OpenDroneMap/WebODM)
M #101. colmap (https://github.com/colmap/colmap)
M #102. OpenSfM (https://github.com/mapillary/OpenSfM)
M #103. micmac (https://github.com/micmacIGN/micmac)
M #104. Meshroom (https://github.com/alicevision/Meshroom)
M #105. gaussian-splatting (https://github.com/graphdeco-inria/gaussian-splatting)
M #106. ardupilot (https://github.com/ArduPilot/ardupilot)
M #107. MissionPlanner (https://github.com/ArduPilot/MissionPlanner)
M #108. qgroundcontrol (https://github.com/mavlink/qgroundcontrol)
M #109. PX4-Autopilot (https://github.com/PX4/PX4-Autopilot)
M #110. geemap (https://github.com/gee-community/geemap)
M #111. eemont (https://github.com/davemlz/eemont)
M #112. awesome-gee-community-catalog (https://github.com/samapriya/awesome-gee-community-catalog)
M #113. leafmap (https://github.com/opengeos/leafmap)
M #114. segment-geospatial (https://github.com/opengeos/segment-geospatial)
M #115. gdal (https://github.com/OSGeo/gdal)
M #116. rasterio (https://github.com/rasterio/rasterio)
M #117. geopandas (https://github.com/geopandas/geopandas)
M #117. QGIS (https://github.com/qgis/QGIS)
M #119. torchgeo (https://github.com/microsoft/torchgeo)
M #120. isce2 (https://github.com/isce-framework/isce2)
M #121. MintPy (https://github.com/insarlab/MintPy)
M #122. pyroSAR (https://github.com/johntruckenbrodt/pyroSAR)
M #123. snap-engine (https://github.com/senbox-org/snap-engine)
M #123.1. datacube-core (https://github.com/opendatacube/datacube-core)
M #125. EnergyPlus (https://github.com/NREL/EnergyPlus)
M #126. OpenStudio-HPXML (https://github.com/NREL/OpenStudio-HPXML)
M #127. resstock (https://github.com/NREL/resstock)
M #128. eppy (https://github.com/santoshphilip/eppy)
M #129. archetypal (https://github.com/samuelduchesne/archetypal)
M #130. ladybug-tools (https://github.com/ladybug-tools)
M #131. calliope (https://github.com/calliope-project/calliope)
M #132. oemof-solph (https://github.com/oemof/oemof-solph)
M #133. statsmodels (https://github.com/statsmodels/statsmodels)
M #134. pingouin (https://github.com/raphaelvallat/pingouin)
M #135. lmfit-py (https://github.com/lmfit/lmfit-py)
M #136. uncertainties (https://github.com/lebigot/uncertainties)
M #137. pint (https://github.com/hgrecco/pint)
M #138. SALib (https://github.com/SALib/SALib)
M #139. SciencePlots (https://github.com/garrettj403/SciencePlots)
M #139.1. pymeasure (https://github.com/pymeasure/pymeasure)
M #141. Qcodes (https://github.com/microsoft/Qcodes)
M #142. langgraph (https://github.com/langchain-ai/langgraph)
M #143. autogen (https://github.com/microsoft/autogen)
M #144. crewAI (https://github.com/crewAIInc/crewAI)
M #145. OpenHands (https://github.com/All-Hands-AI/OpenHands)
M #146. smolagents (https://github.com/huggingface/smolagents)
M #147. servers (https://github.com/modelcontextprotocol/servers)
M #148. n8n (https://github.com/n8n-io/n8n)
M #149. llama_index (https://github.com/run-llama/llama_index)
M #150. dify (https://github.com/langgenius/dify)
M #151. blender-mcp (https://github.com/ahujasid/blender-mcp)
M #152. freecad-mcp (check) (https://github.com/neka-nat/freecad-mcp)
M #153. qgis_mcp (check) (https://github.com/jjsantos01/qgis_mcp)
