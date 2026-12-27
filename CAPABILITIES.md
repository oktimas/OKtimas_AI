# OKTIMAS — Capabilities (single source of truth)

Last verified: 2026-11-10. Regenerate the evidence with `python tests/run_golden.py`
and see `verification_report.md`. If a capability is not listed here, do not claim it.

## Core numbers

| Metric | Value |
|---|---|
| Registered tools | 438 |
| Tool categories | 147 |
| Skill packs | 454 |
| Python modules (`brain/` + `tools/`) | 784 (194,964 lines) |
| Integration modules | 139 |
| Layer modules | 52 |
| Offline golden tests | 89 passing |

## Capability map

| Area | What actually works today | Limits |
|---|---|---|
| PC & Screen (22 tools) | Screenshots, human-like cursor moves, clicks, typing, hotkeys, screen reading, computer-use loop | Requires an unlocked desktop session |
| Apps & Websites (19) | Open/route apps and sites, browser automation bridge | Login-walled sites need existing browser session |
| Files, Docs, Media (12) | Create/read/list files, PDF/DOCX/XLSX/PPTX, video edit, media download (approval gate) | Large media limited by disk and ffmpeg availability |
| Knowledge & Research (12) | Deep research pipeline, data analysis, OCR, news | Network required; OCR needs tesseract |
| AI Brain & Memory (9) | Memory store, vector memory, monologue, self-heal, proactive engine | Memory data is local; never committed to git |
| Money & Markets (9) | Crypto/gold prices, trading backtest and risk engine | Live trading is not enabled by default |
| Agents & Swarm (9) | Multi-agent swarm, team tasks, engine, MCP, contracts | Heavy parallelism should respect 8 GB RAM |
| Trust & Safety (8) | Policy engine, guardrails, sandbox planner, safety gates, certificate checks | Firecracker/Wasmtime are planner-only unless CLIs are installed |
| Email intelligence | Finance extraction, todos, packages, urgency, phishing, labels, finance dashboard | Mailbox is read-only by design; no send/label/archive |
| Memory namespaces | One facade (`memory_note_add/search`) over 55 integration memory pairs + alias/fuzzy resolve + `tool_search` | Namespaces without an integration fall back to the local memory layer |
| Finance digest pipeline | Emails -> finance dashboard -> Excel + PDF -> WhatsApp draft, dry-run by default, never sends | Sample-driven; `persist`/`save_draft` are opt-in |
| VideoMind | Probe, frame sampling, scene cuts, visual stats, audio silence, events, extractive summary, trim plan | OCR needs pytesseract; summarization is extractive, not semantic |
| Prompt programming | DSPy-style signatures, prompt compile, token-F1 evaluation, template ranking | No automatic model calls; deterministic only |
| Dashboard | Local HTTP on 8766: health, skills, subagents, finance + latest digest manifest | Single listener; restart by PID only |

## Deliberate non-capabilities

- OKTIMAS never starts tasks on its own; every action needs a user instruction.
- Tier 2/3 actions require a dry-run preview and explicit approval.
- Secrets are read from `.env` / the OS vault and are never printed or committed.
- The mailbox watcher is read-only; it cannot send, label, archive or delete.
- Generated reports must match measured results; unverified claims are a bug.

## How to check right now

```bash
python tests/run_golden.py
python -m unittest tests.test_tool_namespaces tests.test_finance_digest_pipeline
python -c "from brain import tool_registry as tr; print(tr.run_tool('finance_digest', op='latest'))"
curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8766/health
```
