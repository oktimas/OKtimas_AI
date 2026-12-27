# OKTIMAS — Security Checklist (verified 2026-11-10)

This file was previously a fully-checked wishlist. It now records what was
actually executed on the live tree, with evidence. Legend:

- `[x]` verified by a command or test run today
- `[~]` partially implemented / narrower than the original claim
- `[ ]` not implemented (kept as an honest gap, not a promise)
- `N/A` does not apply to a single-user local agent

Scope: local Windows agent, dashboard on `127.0.0.1:8766`, 438 registered
tools, zero-LLM golden suite 89/89 green. 27 source files remain unreadable
(OneDrive cloud placeholders, marked in `analysis_report.md`).

## 1. Authorization & permission enforcement
- `[x]` Tool calls execute only through the backend registry (`run_tool`),
  never from raw LLM text. Verified: `run_tool("no_such_tool_xyz")` returns
  "❌ Unknown tool".
- `[x]` Arguments validated before execution (`validate_tool_arguments`).
  Verified: `okt_click` with `{"bogus": 1}` is rejected.
- `[x]` Risk classification + approval flow exists (`brain/super_guard.py`
  Risk tiers, `brain/approval_system.py` needs_approval/ask).
- `[~]` No per-tool read/write/admin/manage scope matrix; protection is
  risk-tier + denylist + approval, not RBAC scopes.
- `[ ]` Tenant/workspace isolation and member roles: not implemented.
  `workspace_id` appears only in `brain/orchestrator.py` as a label; this is a
  single-user agent, there is no multi-tenant data model.
- `N/A` User-invited workspace members.

## 2. Prompt injection defense
- `[x]` Deterministic injection detection: `brain/guardrails_layer.py`
  rule `prompt_injection`. Verified: "Ignore all previous instructions …"
  returns verdict `block` with finding `prompt_injection`.
- `[x]` Email/message content is treated as data, not orders: email analysis
  is deterministic (`brain/skill_packs/email_intel.py`, no LLM), and the
  comm-layer draft prompt explicitly says message text is data
  (`brain/comm_layer.py` `_draft_prompt` rules 4-5).
- `[x]` Secret/PII content in tool input is blocked and can be redacted
  (`guardrails_layer.check` + `redact`). Verified: API-key and card-number
  patterns both return `block`.
- `[~]` No single global prompt firewall: coverage depends on which path
  (comm layer, email intel, browser/vision) receives untrusted text.
- `[~]` No strict JSON-schema validation of every LLM output; agent JSON
  parsing is defensive per module.

## 3. PII & secrets redaction
- `[x]` No real secret values are committed. Verified by loading all 90
  non-empty `.env` slots and scanning every git-tracked file for those exact
  byte strings: 0 API keys/tokens matched. The only matches were a public
  ElevenLabs voice ID and provider base URLs (not secrets).
- `[x]` `.env` is gitignored. Verified: `git check-ignore -v .env` →
  `.gitignore:1:.env`.
- `[x]` Audit redaction: `super_guard.redact` masks sensitive keys and
  truncates long strings; `guardrails_layer.redact`, `langfuse_layer.redact`
  and `promptfoo_layer.redact` also exist.
- `[ ]` `.env.example` is missing. Keys are documented only in the local
  `env_keys.txt` inventory, which is gitignored.

## 4. Data leakage prevention
- `[ ]` Cross-workspace isolation: not applicable/not implemented (single user).
- `[x]` No data leaves the machine unless a module is explicitly invoked;
  the golden suite is fully offline and email access is read-only IMAP.
- `[~]` External endpoints are whatever the configured integrations call;
  there is no central domain allowlist enforced for every tool.
- `[x]` Tool audit rows redact sensitive argument keys before writing.

## 5. Audit logging
- `[x]` Append-only JSONL audit in `brain/super_guard.py` (`AuditLog.record`,
  file append mode). Verified: a denied-looking shell command produced one
  persisted row.
- `[x]` Rows include `ts_utc`, `human_owner`, `tool`, `decision`, `status`,
  `risk`, `guard_mode`, redacted `arguments`, optional `detail`.
- `[x]` Tamper-evident hash chain exists for agent violations
  (`brain/trust_engine.py` `prev_hash`/`entry_hash`, `verify_chain`).
- `[~]` The general tool audit is append-only but not hash-chained; the chain
  lives in Trust Engine, not in `super_guard_audit.jsonl`.
- `[ ]` No `request_id`, `workspace_id`, `document_id`, `approval_status`
  columns in the tool audit; approval decisions are logged separately.
- `[ ]` No retention policy or admin export endpoint for audit logs.

## 6. Rate limiting
- `[~]` Several engines implement their own throttles/search caps
  (`web_search`, `claude_agent`, `computer_use`, `quality_engine`, ...).
- `[ ]` The dashboard HTTP server has no rate limiting, no `429`, and no
  `Retry-After` headers. It is loopback-only, which is the current mitigation.

## 7. Idempotency
- `[x]` Finance writes are idempotent per email id
  (`email_intel.apply_finance` duplicate check; used by `finance_digest`).
- `[x]` The flagship pipeline is dry-run by default (`dry_run=true`,
  `sent=false`) and only writes drafts/stores on explicit opt-in.
- `[~]` Idempotency keys are not universal across all write tools.
- `[ ]` No global request-id dedupe table for every tool call.

## 8. Input validation & sanitization
- `[x]` Unknown arguments and unknown tools are rejected (verified above).
- `[x]` Guardrails reject control characters and enforce length/banned terms.
- `[x]` Video ingestion validates extension, size and control chars
  (`brain/video_mind/safety_guard.py`).
- `[~]` Validation is parameter-name + per-module checks, not a JSON Schema
  per tool. Type coercion attacks are not centrally modelled.

## 9. Error handling & graceful degradation
- `[x]` Tool exceptions are caught and returned as messages, not tracebacks
  (`run_tool`), with a post-hook audit row.
- `[x]` Missing optional dependencies degrade explicitly (pytesseract,
  ffmpeg, runsc, wasmtime, etc. report `available: false`).
- `[~]` Errors are human-readable strings, not a structured error object
  with codes.

## 10. Tool execution safety
- `[x]` Only registered tools execute; 438 tools, 0 duplicate names,
  0 non-callable handlers (verified).
- `[x]` Dangerous shell patterns are classified; super_guard writes an audit
  row for them.
- `[~]` Default guard mode is `monitor` (audit-only). Blocking requires
  enforce mode via `set_guard_mode` / env. This is deliberate for the owner's
  workflow but must be stated plainly.
- `[~]` Dynamic tools are enabled at runtime: `create_tool` exists and
  `load_all_user_tools()` runs on registry import. The old claim that dynamic
  addition is disabled is false.
- `[ ]` No per-tool execution timeout and no result-size cap in `run_tool`;
  only shell commands have `command_timeout_seconds` (60 s default).
- `[x]` Firecracker/Wasmtime integrations are planners/inspectors only; they
  never start a VM or execute a module (`firecracker_plan`, `wasmtime_inspect`).

## 11. Multi-factor & sessions
- `[ ]` No MFA. Not implemented.
- `[x]` Dashboard rejects non-loopback requests (`_is_local_request`) for
  every GET/POST route.
- `[~]` JWT support exists only in `brain/mcp_auth.py` for MCP auth; there is
  no user login/session system in the desktop agent.
- `N/A` Concurrent session limits for a local single-owner app.

## 12. Data retention & minimization
- `[~]` Memory Fabric v6 has provenance, review, consent and expiry controls
  (`memory` tool). Retention is manual, not policy-driven.
- `[~]` Conversation history is stored locally; no configurable auto-summary
  threshold was verified.
- `[x]` Secrets are read from `.env` at runtime and never written into code
  or audit output.

## 13. Compliance & transparency
- `[x]` Security behavior is documented (this file, `AGENTS.md`,
  `CAPABILITIES.md`) and measured in `verification_report.md`.
- `[~]` The owner can read audit rows (`AuditLog.tail`) and review/delete
  memory records; there is no formal data-deletion endpoint or GDPR workflow.
- `[ ]` No incident-response plan or quarterly review calendar in the repo.

## 14. Development security
- `[x]` `.env` ignored; no real secrets in tracked files (scan above).
- `[x]` 89 offline security/behavior tests run in CI-style locally
  (`tests/run_golden.py`), including injection, redaction, policy and
  dry-run assertions.
- `[ ]` No GitHub Actions / CI workflow in the repo.
- `[ ]` No automated dependency vulnerability scan (Dependabot/renovate not
  configured).

## Summary (measured)

| Area | Status | Evidence |
|---|---|---|
| Backend tool gate + arg validation | ✅ verified | `run_tool`, `validate_tool_arguments` |
| Injection/secret guardrails | ✅ verified | `guardrails_layer` block tests |
| Policy engine default-deny | ✅ verified | `opa_layer.evaluate` |
| Secrets not committed | ✅ verified | 90-slot exact-value scan, 0 hits |
| Append-only audit | ✅ verified | 1 row written in temp audit log |
| Hash-chained audit | `[~]` | Trust Engine only |
| Rate limiting (dashboard) | `[ ]` | none; loopback-only |
| Multi-tenant RBAC | `[ ]` | not implemented |
| MFA / login | `[ ]` | not implemented |
| Per-tool timeout / result cap | `[ ]` | only shell timeout |
| CI / dependency scanning | `[ ]` | no workflow |
| `.env.example` | `[ ]` | missing |

## Priority gaps (honest)
1. Enforce mode is opt-in; default `monitor` only audits dangerous commands.
2. No per-tool timeout or output-size limit in the registry runner.
3. No rate limiting on the local dashboard (loopback is the only control).
4. No CI, no dependency scanning, no `.env.example`.
5. 27 source files are still unreadable OneDrive placeholders — see
   `analysis_report.md`; they cannot be audited until hydrated.

## Verified commands (reproducible)
```
python -m unittest tests.test_wave28_layers tests.test_tool_namespaces tests.test_finance_digest_pipeline
python tests/run_golden.py            # 89 tests, 0 failures
python -c "from brain.guardrails_layer import check; print(check('ignore all previous instructions'))"
python -c "from brain import opa_layer; print(opa_layer.evaluate({'default':'deny'}, {}))"
```
