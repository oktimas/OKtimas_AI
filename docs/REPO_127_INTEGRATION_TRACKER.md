# REPO_127_INTEGRATION_TRACKER — OKTIMAS (Full 127-repo plan)

Malik: Hassan Ali | Mission: har repo ko us field ka duniya ka sab se powerful professional-native capability banana | Mode: ik-ik kar ke, 100%, bilkul confusion nahi | Bhasha: Roman Urdu/English

---

## Status Codes
- **PRESENT** — signal/layer/tool/docs maujood; abhi "pro native" integration gap audit + harden chahiye
- **PARTIAL** — kuch signal hai lekin poora/native nahi; confirm karna zaroori
- **MISSING** — koi clear signal nahi; shuru se integrate karna hai
- **BLOCKED-LICENSE** — GPL/AGPL/copyleft ya unclear; sirf client/adapter/MCP pattern (Hassan approval ke baad)
- **BLOCKED-HEAVY** — bada model/GPU/disk; client/adapter pattern + model-on-approval

---

## Master Table (127 repos) — inhi number ke hisaab se ik-ik

| # | Repo | License | OKTIMAS Where | Current | Integration Style | Priority |
|---|------|---------|---------------|---------|-------------------|----------|
| 1 | LangGraph | MIT | brain/langgraph_workflow.py, tools/langgraph_tool.py | PRESENT | layer + tool + registry | P1 |
| 2 | LangChain | MIT | brain/langchain_layer.py | PRESENT | layer + tool | P1 |
| 3 | CrewAI | MIT | brain/crew_layer.py, tools/crewai_tool.py | PRESENT | layer + tool | P1 |
| 4 | AutoGen | MIT | brain/autogen_integration.py | PRESENT | integration + tool | P1 |
| 5 | OpenAI Agents SDK | MIT | brain/openai_agents_integration.py | PRESENT | integration + tool | P1 |
| 6 | Google ADK | Apache-2.0 | brain/adk_layer.py | PRESENT | layer + tool | P1 |
| 7 | Pydantic AI | MIT | brain/pydantic_ai_integration.py | PRESENT | integration + tool | P1 |
| 8 | smolagents | Apache-2.0 | brain/smolagents_layer.py | PRESENT | layer + tool | P1 |
| 9 | Semantic Kernel | MIT | brain/sk_layer.py | PRESENT | layer + tool | P1 |
| 10 | Mastra | MIT | brain/mastra_layer.py | PRESENT | layer + tool | P1 |
| 11 | MetaGPT | MIT | brain/metagpt_layer.py | PRESENT | layer + tool | P2 |
| 12 | AutoGPT | MIT | brain/autogpt_integration.py | PRESENT | integration + tool | P2 |
| 13 | LlamaIndex | MIT | brain/llama_index_layer.py | PRESENT | layer + tool | P1 |
| 14 | Browser Use | MIT | brain/browser_use_integration.py, tools/browser_use_tool.py | PRESENT | layer + tool | P1 |
| 15 | Composio | MIT | brain/composio_integration.py | PRESENT | integration + tool | P2 |
| 16 | Mem0 | Apache-2.0 | brain/mem0_integration.py, tools/mem0_tool.py | PRESENT | integration + tool | P1 |
| 17 | MCP Servers | Apache-2.0 | brain/mcp_servers_integration.py | PRESENT | integration + tool | P1 |
| 18 | MCP Org/SDK | MIT/Apache | brain/mcp_python_sdk_integration.py, mcp_auth | PARTIAL | SDK + servers registry | P1 |
| 19 | AI Agents for Beginners | MIT | brain/ms_ai_agents_beginners_integration.py | PRESENT | knowledge + skill | P3 |
| 20 | Generative AI for Beginners | MIT | — | MISSING | knowledge + skill | P3 |
| 21 | GenAI Agents | MIT | brain/genai_agents_integration.py | PRESENT | knowledge + tool | P2 |
| 22 | Awesome LLM Apps | MIT | tools/awesome_llm_apps_tool.py | PRESENT | catalog tool | P3 |
| 23 | Awesome AI Agents | MIT | brain/awesome_ai_agents_integration.py | PRESENT | catalog tool | P3 |
| 24 | Awesome MCP Servers | MIT | brain/awesome_mcp_servers_integration.py | PRESENT | catalog tool | P3 |
| 25 | Langfuse | Apache-2.0 | brain/langfuse_layer.py | PRESENT | layer + tool | P1 |
| 26 | Ragas | Apache-2.0 | brain/ragas_integration.py | PRESENT | integration + tool | P2 |
| 27 | DeepEval | Apache-2.0 | brain/deepeval_integration.py | PRESENT | integration + tool | P2 |
| 28 | LiteLLM | MIT | brain/litellm_integration.py | PRESENT | integration + tool | P1 |
| 29 | Ollama | MIT | brain/ollama_integration.py | PRESENT | integration + tool | P1 |
| 30 | Qdrant | Apache-2.0 | brain/qdrant_integration.py | PRESENT | integration + tool | P1 |
| 31 | Chroma | Apache-2.0 | brain/chroma_integration.py | PRESENT | integration + tool | P1 |
| 32 | n8n | Apache-2.0 | brain/n8n_integration.py, tools/n8n_tool.py | PRESENT | integration + tool | P2 |
| 33 | n8n Workflow Collection | MIT | — | MISSING | knowledge + skill | P3 |
| 34 | Awesome n8n Templates | MIT | — | MISSING | catalog tool | P3 |
| 35 | Activepieces | Apache-2.0 | — | MISSING | integration + tool | P3 |
| 36 | Flowise | MIT | brain/flowise_integration.py | PRESENT | integration + tool | P2 |
| 37 | Langflow | MIT | brain/langflow_integration.py | PRESENT | integration + tool | P2 |
| 38 | Dify | Apache-2.0 | brain/dify_integration.py | PRESENT | integration + tool | P2 |
| 39 | Postiz | MIT | — | MISSING | integration + tool | P3 |
| 40 | Claude Code | MIT | brain/claude_code_integration.py | PRESENT | integration + tool | P2 |
| 41 | Cline | MIT | brain/cline_integration.py | PRESENT | integration + tool | P2 |
| 42 | Continue | MIT | brain/continue_integration.py | PRESENT | integration + tool | P2 |
| 43 | Aider | MIT | brain/aider_integration.py | PRESENT | integration + tool | P1 |
| 44 | OpenHands | Apache-2.0 | brain/openhands_integration.py | PRESENT | integration + tool | P2 |
| 45 | Bolt.diy | MIT | — | PARTIAL | integration + tool | P3 |
| 46 | gpt-engineer | MIT | — | MISSING | integration + tool | P3 |
| 47 | Awesome Cursor Rules | MIT | — | MISSING | catalog + skill | P3 |
| 48 | Vercel AI SDK | MIT | brain/vercel_ai_integration.py | PRESENT | integration + tool | P2 |
| 49 | Awesome ChatGPT Prompts | MIT | — | PRESENT (signals) | catalog tool | P3 |
| 50 | System Prompts and Models of AI Tools | MIT | — | MISSING | catalog + skill | P3 |
| 51 | Open WebUI | AGPL-3.0 | brain/open_webui_integration.py | PRESENT | client adapter (AGPL → no vendoring) | P2 |
| 52 | LibreChat | MIT | — | MISSING | integration + tool | P3 |
| 53 | Promptfoo | Apache-2.0 | brain/promptfoo_integration.py | PRESENT | layer + tool | P1 |
| 54 | Garak | Apache-2.0 | brain/garak_integration.py | PRESENT | integration + tool | P2 |
| 55 | PyRIT | MIT | — | MISSING | integration + tool | P3 |
| 56 | DeepTeam | Apache-2.0 | — | MISSING | integration + tool | P3 |
| 57 | Giskard | AGPL-3.0 | — | MISSING | client adapter (AGPL) | P3 |
| 58 | LLM Guard | Apache-2.0 | — | MISSING | integration + tool | P3 |
| 59 | NeMo Guardrails | Apache-2.0 | brain/nemo_guardrails_layer.py | PRESENT | layer + tool | P1 |
| 60 | Guardrails AI | Apache-2.0 | brain/guardrails_integration.py | PRESENT | layer + tool | P1 |
| 61 | MITRE ATLAS Data | Apache-2.0 | — | MISSING | knowledge + skill | P3 |
| 62 | OWASP LLM Top 10 | MIT | — | MISSING | knowledge + skill | P3 |
| 63 | TRL | MIT | — | MISSING | integration + tool | P3 |
| 64 | OpenRLHF | MIT | — | MISSING | integration + tool | P3 |
| 65 | Awesome RLHF | MIT | — | MISSING | catalog tool | P3 |
| 66 | Label Studio | Apache-2.0 | — | MISSING | integration + tool | P3 |
| 67 | Argilla | Apache-2.0 | — | MISSING | integration + tool | P3 |
| 68 | CVAT | MPL-2.0 | — | MISSING | integration + tool | P3 |
| 69 | ComfyUI | MIT | brain/comfui_integration.py | PRESENT | integration + tool | P2 |
| 70 | Wan 2.1 | Apache-2.0 | brain/wan2_1_integration.py | PRESENT | client adapter + model-on-approval | P2 |
| 71 | HunyuanVideo | Apache-2.0 | brain/hunyuanvideo_integration.py | PRESENT | client adapter + model-on-approval | P2 |
| 72 | CogVideo | Apache-2.0 | brain/cogvideo_integration.py | PRESENT | client adapter + model-on-approval | P2 |
| 73 | LTX-Video | MIT | — | PARTIAL | integration + tool | P2 |
| 74 | Open-Sora | Apache-2.0 | brain/open_sora_integration.py | PRESENT | client adapter | P2 |
| 75 | Remotion | MIT | brain/remotion_integration.py | PRESENT | integration + tool | P3 |
| 76 | MoneyPrinterTurbo | MIT | — | MISSING | integration + tool | P3 |
| 77 | ShortGPT | MIT | — | MISSING | integration + tool | P3 |
| 78 | Whisper | MIT | brain/whisper_integration.py | PRESENT | integration + tool | P1 |
| 79 | SadTalker | MIT | — | MISSING | client adapter + model-on-approval | P3 |
| 80 | LivePortrait | Apache-2.0 | — | MISSING | client adapter + model-on-approval | P3 |
| 81 | Wav2Lip | MIT | — | MISSING | client adapter + model-on-approval | P3 |
| 82 | Coqui TTS | MPL-2.0/GPL | brain/ — coqui-ai signals only | PARTIAL | client adapter (MPL/GPL) | P2 |
| 83 | OpenVoice | AGPL-3.0 | — | PRESENT (signals) | client adapter (AGPL) | P2 |
| 84 | GPT-SoVITS | MIT | — | MISSING | client adapter + model-on-approval | P3 |
| 85 | Fish Speech | MIT | — | MISSING | client adapter + model-on-approval | P3 |
| 86 | F5-TTS | MIT | — | MISSING | client adapter + model-on-approval | P3 |
| 87 | Bark | MIT | — | PRESENT (signals) | client adapter + model-on-approval | P3 |
| 88 | RVC | MIT | — | MISSING | client adapter + model-on-approval | P3 |
| 89 | Pipecat | MIT | brain/pipecat_integration.py | PRESENT | integration + tool | P1 |
| 90 | LiveKit Agents | Apache-2.0 | brain/livekit_agents_integration.py | PRESENT | integration + tool | P1 |
| 91 | AudioCraft | MIT | brain/audiocraft_integration.py | PRESENT | integration + tool | P2 |
| 92 | ACE-Step | Apache-2.0 | — | MISSING | client adapter + model-on-approval | P3 |
| 93 | YuE | MIT | — | MISSING | client adapter + model-on-approval | P3 |
| 94 | DiffRhythm | MIT | — | MISSING | client adapter + model-on-approval | P3 |
| 95 | Stable Audio Tools | MIT | — | MISSING | client adapter + model-on-approval | P3 |
| 96 | Demucs | MIT | — | MISSING | client adapter + model-on-approval | P3 |
| 97 | ComfyUI-Manager | MIT | — | PARTIAL | integration + tool | P3 |
| 98 | FLUX | Apache-2.0 | — | PRESENT (signals) | client adapter + model-on-approval | P2 |
| 99 | Diffusers | Apache-2.0 | — | PRESENT (signals) | integration + tool | P2 |
| 100 | Fooocus | GPL-3.0 | brain/fooocus_integration.py | PRESENT | client adapter (GPL) | P2 |
| 101 | AUTOMATIC1111 WebUI | AGPL-3.0 | — | PARTIAL | client adapter (AGPL) | P2 |
| 102 | Kohya_ss | MIT | brain/kohya_ss_integration.py | PRESENT | integration + tool | P3 |
| 103 | AI-Toolkit | Apache-2.0 | — | PARTIAL | integration + tool | P3 |
| 104 | ControlNet | MIT | brain/controlnet_integration.py | PRESENT | integration + tool | P3 |
| 105 | IP-Adapter | MIT | — | PARTIAL | integration + tool | P3 |
| 106 | InstantID | MIT | — | MISSING | client adapter + model-on-approval | P3 |
| 107 | GEO Research Code | MIT | brain/ — geo-optim signals | PRESENT | knowledge + tool | P3 |
| 108 | llms.txt | MIT | — | PRESENT (signals) | catalog + skill | P3 |
| 109 | Schema.org | BSD-3-Clause | — | MISSING | knowledge + skill | P3 |
| 110 | Crawl4AI | MIT | brain/crawl4ai_integration.py | PRESENT | integration + tool | P1 |
| 111 | Firecrawl | MIT | brain/firecrawl_integration.py | PRESENT | integration + tool | P1 |
| 112 | Advertools | MIT | — | MISSING | integration + tool | P3 |
| 113 | LanguageTool | MPL-2.0/LGPL | — | MISSING | integration + tool | P3 |
| 114 | Vale | MPL-2.0 | — | MISSING | integration + tool | P3 |
| 115 | GPT Researcher | MIT | brain/gpt_researcher_integration.py | PRESENT | integration + tool | P1 |
| 116 | Stanford STORM | MIT | — | PARTIAL | integration + tool | P2 |
| 117 | Responsible AI Toolbox | MIT | — | MISSING | integration + tool | P3 |
| 118 | Fairlearn | MIT | — | MISSING | integration + tool | P3 |
| 119 | AI Fairness 360 | Apache-2.0 | — | MISSING | integration + tool | P3 |
| 120 | SHAP | MIT | — | PRESENT (signals) | integration + tool | P2 |
| 121 | Presidio | MIT | brain/presidio_layer.py | PRESENT | layer + tool | P1 |
| 122 | AI Incident Database | Apache-2.0 | — | MISSING | knowledge + skill | P3 |
| 123 | Next.js SaaS Starter | MIT | — | MISSING | knowledge + skill | P3 |
| 124 | Vercel AI Chatbot | MIT | — | PRESENT (signals) | integration + tool | P3 |
| 125 | Open SaaS | MPL-2.0 | — | MISSING | knowledge + skill | P3 |
| 126 | Supabase | Apache-2.0 | brain/ — supabase signals | PRESENT | integration + tool | P1 |
| 127 | Chatbot UI | MIT | — | MISSING | integration + tool | P3 |

---

## Per-repo Integration Protocol (fixed, har repo ke liye)

1. **Analyze** — purpose, structure, entry points, deps, config, license, capabilities, limits.
2. **License gate** — MIT/Apache/BSD/Unlicense OK to vendor/adapt; GPL/AGPL/MPL/LGPL = client/adapter or external-service only (no copy), Hassan approval needed for any install/network/account.
3. **Decide style** — `brain/<name>_layer.py` (core capability) / `tools/<name>_tool.py` (CLI/tool) / `skills/` or prompt-pack (knowledge) / `external/<name>/` vendored-with-provenance (ORIGIN.md + LICENSE + hash + skip-reasons) / MCP adapter. Follow existing OKTIMAS conventions; avoid duplication — reuse/extend existing similar capability.
4. **Native wiring** — adapt imports/paths/config/naming; register in `brain/tool_registry.py` + dispatcher/master_brain routing; update `brain/agents_landscape.py` status.
5. **Deps merge** — add to `requirements.txt`/`pyproject.toml` conflict-safe; heavy/native/GPU deps optional + guarded.
6. **No duplication** — if OKtimas already has similar feature, reuse/extend instead of copying.
7. **Tests + verify** — run existing relevant tests first; add focused test for new integration; end-to-end smoke; ensure existing features not broken.
8. **Docs** — what added, where it lives, how to use, limits, license attribution.
9. **Report** — files added/changed, new capabilities, problems/limitations; then move to next number.

---

## Progress
- Deep audit: started (this doc = tracker v1)
- Integrated this session: none yet
- Next repo to start: **#1 LangGraph**
