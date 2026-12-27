# Repo-Intake: Wave-6A — Repo #2 aider (pending install) + Repo #3 continue

## aider (Aider-AI/aider) — Apache-2.0, Python
- CLI pair-programmer: git-integrated AI edits, repo-map, multi-model.
- Integration style: pip package (aider-chat) + thin wrapper tool.
- Wrapper plan: `tools/aider_bridge.py` — shell-out to `aider` CLI, deny-list
  guarded, D:-cache install. Install in progress (background).

## continue (continuedev/continue) — Apache-2.0, TypeScript
- IDE assistant: chat/edit/autocomplete w/ local+cloud models, context providers.
- Integration style: house-pattern module (TS core can't pip-install).
- Wrapper plan: `tools/continue_context.py` — context-gathering engine:
  - gather workspace context (file tree, open-file hints, embeddings-lite TF-IDF)
  - feed to universal_llm for code Q&A / edit suggestions
  - graceful offline degradation.

## Rules kept
- One repo at a time, safety first, no fake success, D: drive installs.
