# OKTIMAS repositories 41-62 — professional integration status

Date: 2026-11-29. Scope: exact user-provided repositories **41-62**, applied on top of previously listed repositories and OKTIMAS-native work. This document does not claim full upstream vendoring or full live verification.

## What was added

- `brain/repo41_62_integration.py`
  - exact 22-entry sequential `RepoProfile` registry;
  - `repo41_62_list`, `repo41_62_status`, `tool_repo41_62`;
  - optional upstream package checks without installing anything;
  - honest `full_upstream_verified=false` and `upstream_code_vendored=false`;
  - license + no-code-copy + safety constraints.
- `brain/tool_registry.py`
  - real `TOOLS` registration `repo41_62`;
  - `langfuse_observability` → `tool_langfuse`;
  - `arize_phoenix_native` → honest profile + native Phoenix-style local status;
  - `nemo_rails`, `nemo_guardrails`, `guardrails_ai`, `guardrails_validate`;
  - `flowise`, `litellm`, `litellm_chat`, `pipecat`, `livekit_agents`;
  - known fake `create_flowise_workflow` is not registered.
- `tests/test_repo41_62_integration.py` — 7 tests.
- this document.

No upstream source is copied. No package is installed. No external network/send/workflow execution is enabled. No memory is wiped. No secrets are read or printed.

## Use

```python
from brain.tool_registry import run_tool

run_tool("repo41_62", op="list")
run_tool("repo41_62", op="status", number=41)
run_tool("repo41_62", op="status", number=47)
run_tool("langfuse_observability", op="check")
run_tool("nemo_rails", op="check")
run_tool("guardrails_ai", op="info")
run_tool("flowise", op="info")
run_tool("litellm", op="info")
```

Real `litellm_chat` calls `litellm.completion` through the installed upstream package. Provider credentials must come from environment/secret management, never arguments. **External provider calls, paid operations, model downloads, server starts, and sends require explicit approval and privacy/cost review.**

## Repository map

| # | Repo | Integration style | Native/optional mapping | License / constraints |
|---|---|---|---|---|
| 41 | openai/evals | optional upstream + native tool | `openai_evals`, `real_benchmarks`, `evals==3.0.1.post1` optional | MIT code; dataset licenses separate; upstream `evals` not installed; non-dummy completion needs approval |
| 42 | langfuse/langfuse | native local observability + optional upstream | `langfuse_observability`, `langfuse`; `langfuse` package optional | split license; no enterprise code; no network in native mode |
| 43 | Arize-ai/phoenix | native house implementation + optional upstream | `arize_phoenix_native`, `arize_phoenix`; `arize-phoenix` optional | Elastic-2.0; no vendoring; no managed rehost |
| 44 | NVIDIA/NeMo-Guardrails | native deterministic rails + optional upstream | `nemo_guardrails`, `nemo_rails`; `nvidia-nemo-guardrails` optional | Apache-2.0; notices required |
| 45 | guardrails-ai/guardrails | optional upstream + native safety interoperability | `guardrails_ai`, `guardrails_validate`, `super_guard`; `guardrails-ai` optional, import `guardrails` | Apache-2.0; `super_guard` authoritative |
| 46 | Helicone/helicone | optional proxy/SDK + native observability reuse | `langfuse_observability`, `opentelemetry`, `agentops` | Apache core + enterprise exclusions; no vendoring; telemetry privacy review |
| 47 | n8n-io/n8n | external self-hosted server; no vendoring | `n8n`, `n8n_memory_add`, `n8n_memory_search`; API adapter not registered for unapproved calls | Sustainable Use + `.ee` enterprise exclusions; no multi-tenant/commercial redistribution without permission |
| 48 | langgenius/dify | external self-hosted server; no vendoring | `dify`; not full Dify | modified Apache + commercial conditions; no multi-tenant without written auth; frontend logo/copyright |
| 49 | FlowiseAI/Flowise | external self-hosted server; no vendoring | `flowise`; fake workflow creation not registered | Apache core + enterprise/commercial exclusions; no enterprise copied |
| 50 | BerriAI/litellm | optional upstream + safe adapter | `litellm`, `litellm_chat`, `litellm_memory_add`, `litellm_memory_search`, `create_litellm_client` | MIT core + enterprise exclusions; not Apache; no credentials args; external calls approval-gated |
| 51 | ollama/ollama | upstream runtime + native tool | `ollama`, `ollama_memory_add`, `ollama_memory_search`; `ollama` optional | MIT; separate server + model licenses; model downloads approval-gated |
| 52 | ggml-org/llama.cpp | upstream runtime/library + native tool | `llama_cpp`; separate binary/library | MIT; separate model licenses; model downloads approval-gated |
| 53 | vllm-project/vllm | optional upstream + native tool | `vllm`; `vllm` optional | Apache-2.0; GPU/runtime separate; model licenses; serving approval-gated |
| 54 | pipecat-ai/pipecat | optional upstream + voice interoperability | `pipecat`, `voice_layer`; `pipecat` optional | BSD-2; providers separate; voice sends approval-gated |
| 55 | livekit/agents | optional upstream + voice interoperability | `livekit_agents`, `voice_layer`; `livekit-agents` optional | Apache-2.0; server/provider credentials separate; realtime approval-gated |
| 56 | microsoft/ai-agents-for-beginners | learning resource | existing `ms_ai_agents_beginners` scaffold + profile | MIT; separate example dependencies |
| 57 | huggingface/agents-course | learning resource | existing `hf_agents_course` scaffold + profile | Apache-2.0; separate model/dataset licenses |
| 58 | anthropics/anthropic-cookbook | learning resource | `anthropic_cookbook` + profile | MIT; provider credentials for live examples; not automatic safe tools |
| 59 | anthropics/anthropic-quickstarts | starter templates | profile; existing Anthropic scaffolds | MIT; per-quickstart dependencies; no automatic sends |
| 60 | dair-ai/Prompt-Engineering-Guide | prompt skill pack | `prompt_eng_guide`, `prompt_library` + profile | MIT; guidance not verified output |
| 61 | Shubhamsaboo/awesome-llm-apps | example catalog | `awesome_llm_apps` + profile | Apache-2.0; individual apps separate; no auto-install/run |
| 62 | e2b-dev/awesome-ai-agents | resource catalog | `awesome_ai_agents` + profile | root license detected; per-artifact review; no copying |

## Honest limitations

- Repositories 56-62 are learning/catalog resources, not fake runtime dependencies.
- `n8n`, `dify`, `Flowise`, `Helicone`, `Phoenix`, `Pipecat`, `LiveKit`, `vLLM`, `llama.cpp`, `Ollama` upstream servers/runtimes are not installed or started by this change.
- `n8n` API execution is not registered; no separate `tools/n8n_tool.py` is active (archived copy exists only under `_archive/dead_modules_2026-11-29/tools/n8n_tool.py` and is not safety-approved).
- `Dify` `brain.dify_layer` is a native house demo, not full upstream Dify; `create_dify_workflow` fake success is not used.
- `Flowise` `create_flowise_workflow` fake success is not registered.
- `Pipecat`/`LiveKit` memory stubs are not promoted.
- `Guardrails AI` `guardrails_validate` requires upstream package + registered guard; no fake validation.
- `LiteLLM` real `litellm_chat` requires installed package + configured provider; no network by default at OKTIMAS safety layer and explicit approval for external calls.
- Existing generated `tools/*`, `brain/*`, `tool_summary`, and `requirements.txt` may contain stale claims; `repo41_62_status` is the accurate source for this slice.
- Cloud-only/OneDrive files may not be readable; `safe_import` can provide stubs; those are not counted as full capability.
- Full `python scripts/run_tests.py` before/after was attempted; my run **timed out**, so full-suite green is not claimed. Targeted tests + syntax checks are reported separately.
- Memory was not cleared without explicit destructive-action approval.

## Original licenses / credits

No code was copied. Upstream projects retain their licenses. For any later vendoring, copy applicable license/NOTICE files verbatim, retain copyright, mark modifications, exclude enterprise/ee/commercial-restricted directories unless licensed, and re-check current upstream terms. Native OKTIMAS adapters are new code; they do not relicense upstream projects. See `docs/LICENSE_COMPLIANCE_PACK.md` and per-repo `license_url`.
