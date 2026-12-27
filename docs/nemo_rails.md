# OKTIMAS NeMo Rails — usage guide (2026-10-31)

**Origin:** NVIDIA NeMo Guardrails v0.23.0 (Apache-2.0) offline port —
provenance: `external/nemo_guardrails/ORIGIN.md` (canonical
LICENSE-Apache-2.0.txt vendored). Module: `brain/nemo_rails.py` (tool
#237 `nemo_rails`). Stdlib + PyYAML (optional). Zero SaaS, zero LLM
deps, zero network.

## Chain mein kahan
1. **Trust Engine** (#235 `trust`) — agents ladder governance (agentguard port)
2. **Super Guard** (#236 `super_guard`) — tool-calls policy choke point (superuser port)
3. **NeMo Rails** (#237 `nemo_rails`) — **messages/Input/Retrieval rails** (NVIDIA port)
4. Approval System — human `confirm` prompts (existing)

## Kya karta hai (upstream ka same skeleton, offline deterministic)
Canonical flow names verbatim upstream — config mein `rails.*.flows`
lists se chalte hain:

| Rail | Upstream say | Offline engine |
|---|---|---|
| `self check input` / `self check output` | LLM self-check | policy regex table + banned phrases |
| `topic safety check input` | LLM + disallowed.co | keyword-group topics ({"on_topic": bool} parity) |
| `injection detection` | yara-python | compiled regex rules template/sqli/xss/code; actions reject(block)/omit(strip)/sanitize(NotImplementedError — upstream parity) |
| `detect sensitive data on <input/output/retrieval>` | presidio+spacy | regex + Luhn (hit => block) |
| `mask sensitive data on <input/output/retrieval>` | presidio anonymizer | single-pass overlap-resolve mask, `mask_token` config |
| `detect regex pattern` | regex library | config `blocked` patterns (`{is_match,text,detections}`) |
| `jailbreak detection` | GPT2 perplexity + server | pattern list + garble heuristics (thresholds parity-inert) |
| `super guard evaluate` | tool input rails | `brain/super_guard.evaluate` passthrough — single policy path (enforce-mode guard → real block) |

Pipeline (upstream `generate()` order): **input rails -> generator ->
output rails**. Blocked input => refusal_message + `mask_prev_user_message`
event, generator NAHI chalta. rail_events aage ke UI/flows events ka
parity signal.

## Config
`brain/data/nemo_rails_config.yaml` (upstream config.yml format):
flows lists, self_check patterns + banned phrases, injection action +
rule list, SDD entities per-source + custom patterns, regex blocked,
topic groups (11), jailbreak patterns, refusal_message.
Env vars: `OKTIMAS_NEMO_RAILS_CONFIG` (yaml path),
`_AUDIT_LOG` (audit JSONL path — default
`brain/data/nemo_rails_audit.jsonl`), `_HUMAN_OWNER`.
- **fail-open honest**: unknown flow => passthrough + `missing_flows`
  report (config_show mein dikhta hai) — hard error nahi.
- Rails audit rows bhi `super_guard.redact` se masked (single
  redaction path).
- YAML invalid => ValueError; missing file =>
  FileNotFoundError (from_path).

## Tool #237 ops
```
run_tool("nemo_rails", op="check")              # status + flows + yaml flag
run_tool("nemo_rails", op="config_show")        # full JSON config + missing_flows
run_tool("nemo_rails", op="list")               # 13 registered flows
run_tool("nemo_rails", op="explain", rail="injection detection")
run_tool("nemo_rails", op="check_input", text="user message")
run_tool("nemo_rails", op="check_output", text="bot message")
run_tool("nemo_rails", op="check_retrieval", text="kb chunk")
run_tool("nemo_rails", op="process", text="user message")  # no generator
run_tool("nemo_rails", op="tool", tool="tg", text='{"command": "echo"}')
run_tool("nemo_rails", op="tool_output", tool="tg", text="payload")
run_tool("nemo_rails", op="audit_tail", limit=20)
run_tool("nemo_rails", op="audit", limit=20)
run_tool("nemo_rails", op="reload")             # env config re-build
```

## Library surface (code use)
```
from brain.nemo_rails import (
    RailsConfig, NemoRailsEngine, RailResult,
    injection_detection, detect_sensitive_data, mask_sensitive_data,
    topic_safety_check_input, check_jailbreak, detect_regex_pattern,
    get_engine, reset_engine, set_engine_audit)
```
- `engine.process(text, generator=callable)` — full pipeline.
- `engine.on_tool_call(tool, args, confirm)` — tool input rails.
- `engine.on_tool_output(tool, payload)` — tool output masking.

## Tests
`tests/test_nemo_rails.py` — **71/71 OK** (injection/SDD/topic/
jailbreak/regex/config/engine/tool-rails/audit/dispatch/registry/metadata).
Suite: 655 tests expected (584 + 71).

## Wiring architecture (single policy path)
```
message -> check_input:  self check input                (#237)
tool call -> run_tool:   super_guard pre/post hooks      (#236 — UNCHANGED)
tool rails:              super guard evaluate passthrough (#237 read-only audit)
kb chunk -> check_retrieval: injection detection         (#237)
bot msg  -> check_output: mask sensitive data on output + self check output (#237)
```
Super Guard run_tool hooks pehle se live hain — NeMo Rails unko
**duplicate nahi karta**; tool rail sirf verdict passthrough karta hai.

## Duplicates saaf
- audit/redaction: `super_guard.AuditLog` + `redact` (reuse — no dup)
- tool policy: super_guard (reuse — no dup)
- naye dependencies: 0 (PyYAML already project load)
