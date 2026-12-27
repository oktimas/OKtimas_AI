# User-Requested 109-Repository Integration Progress

This queue follows the exact order of the 109-repository list submitted on
2026-11-29. It is separate from the existing 92- and 127-repository inventories;
do not combine their counts or progress percentages.

## Current position

- **#1 Ollama — adapter implemented; local runtime not environment-verified.**
  Added localhost-only live status, model-list, chat, and generate operations,
  kept the offline simulator separate, and wired the live operations into the
  `ollama` registry tool. Focused offline tests pass **39/39**. The Ollama
  server was not running during the local check; no model was downloaded.
- **#2 vLLM — adapter implemented; local runtime not environment-verified.**
  Added localhost-only OpenAI-compatible status, model-list, chat, and
  completion operations; blocked proxy and redirect routing; wired live and
  memory operations into the registry. Focused offline tests pass **41/41**.
  No vLLM server was listening on localhost:8000; no package or model was
  installed.
- **#3 llama.cpp — adapter implemented; local runtime not environment-verified.**
  Added local `llama-server` status, model-list, chat, and completion routes;
  replaced placeholder memory methods with the OKTIMAS memory bridge; made
  optional native bindings lazy; shared the loopback-safe HTTP transport with
  vLLM. Combined tests pass **88/88**. No server was listening on localhost:8080
  and no GGUF weights were downloaded.
- **#4 LiteLLM — native SDK adapter implemented; provider call not made.**
  Verified upstream's MIT license and corrected the 127-repository tracker's
  license label. Added lazy client creation and non-streaming
  completion support, connected chat to the registry, removed runtime
  auto-install behavior from the compatibility wrapper, rejected inline
  provider credentials, and aligned the dependency floor with the existing
  pinned LiteLLM 1.111.0. Focused offline tests pass **11/11**. No provider
  request was made; model availability, credentials,
  provider billing, and live response remain environment-dependent.
- **#5 Transformers — local-only Hugging Face runtime adapter implemented;
  live model not environment-verified.** Verified Apache-2.0 and kept the
  existing upstream license/provenance. Added a lazy adapter for local/cached
  text generation, text-to-text generation, and classification; first model
  load requires confirmation, downloads and remote model code are disabled,
  and only one model is cached. Added registry tools and tests. Combined
  adapter + existing-layer tests pass **46/46**; registry lookup and argument
  validation pass. PyTorch 2.15.0+cpu is installed, but Transformers and model
  weights are absent. Upstream currently enumerates Python 3.11–3.14 support
  while this workspace uses 3.15, so no base dependency/lock entry was added
  and live model execution remains unverified.
- **#6 Qwen3 — model-family chat adapter implemented; live inference not
  environment-verified.** Confirmed the upstream README's Qwen3 inference
  requirements (`transformers>=4.51.0`) and its model-specific license note:
  open-weight models are Apache-2.0, with each model card authoritative. The
  GitHub repo has no root LICENSE; no source or weights were copied. Added
  Qwen3 chat-template and optional thinking-mode support on top of the local
  Transformers runtime; downloads and remote code remain disabled. Combined
  adapter + legacy tests pass **47/47**; runtime registry checks pass. The
  Transformers SDK and model weights are absent, and the Python 3.15 support
  caveat from #5 remains.
- **#7 llama-models — restricted, local-only adapter implemented; model use
  not environment-verified.** Inspected the package entrypoint/dependencies,
  model-specific Llama 3.1 and Llama 4 Community Licenses, and Llama 4 use
  policy. The root LICENSE is a README link rather than one permissive license;
  no upstream package, CLI, source, or weights were copied/installed. Added
  model-specific license links plus a local Transformers chat bridge that
  requires a model-version declaration and parent/guardian or authorized
  license-owner confirmation. No downloads or remote code. Added tests and
  registry tools. Combined Transformers, Qwen3, Llama, and existing-layer
  tests pass **49/49**; active registry lookup, chat argument validation, and
  model-version/license metadata checks pass. Live inference remains
  unverified because Transformers and model weights are absent.
- **#8 DeepSeek-V3 — local vLLM model-family adapter implemented; live
  inference not environment-verified.** Verified that upstream separates its
  MIT code license (`LICENSE-CODE`) from the DeepSeek model agreement
  (`LICENSE-MODEL`), which contains use-based restrictions. No upstream
  source or weights were copied, and no server/dependencies were installed.
  Added metadata, local vLLM status/chat operations, active registry entries,
  tests, and license/runtime documentation. DeepSeek and vLLM focused tests
  pass **11/11**; live server/model availability is unverified.
- **#9 mistral-inference — local-only adapter implemented; live inference not
  environment-verified.** Verified the upstream repository is archived and
  Apache-2.0; its README notes GPU-oriented `xformers` install requirements,
  while individual model checkpoints can have different license terms.
  Added lazy SDK integration for local model folders, tokenizer path
  containment, explicit model-license acknowledgment and weight-load
  confirmation, one-model cache, registry tools, and tests/docs. No SDK,
  dependencies, or weights were installed. Focused Mistral, DeepSeek, and
  vLLM tests pass **18/18**; live inference is unverified.
- **Next: #10 LangGraph.** LangGraph already has a native adapter; the
  remaining list still needs a systematic per-repository verification pass.
- **#10–#109: pending verification**, in the order supplied by the user.

For each repository: inspect purpose/API/dependencies/license first, avoid
vendoring incompatible licenses, reuse existing OKTIMAS functionality, add a
native adapter or layer with registry wiring, focused tests, documentation, and
an explicit statement of any runtime or dependency that remains unavailable.
