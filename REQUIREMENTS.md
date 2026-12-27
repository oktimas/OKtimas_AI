# Action History — Requirements Checklist

**Source:** User-provided spec (66 lines)
**Stack:** TypeScript, Next.js, Postgres, Tailwind (assumed per Step 0)
**Assumptions:** Single-user desktop agent with web dashboard; local Postgres; no external auth provider.

---

## Data Model

| ID | Requirement | Where Implemented | Status |
|----|-------------|-------------------|--------|
| DM-1 | `actions` table: id (ULID), session_id, parent_action_id, agent_id, tool_name, action_type, target_resource, summary_human_readable, input_redacted, output_redacted, status (pending/success/failed/denied/cancelled/undone), risk_level (low/medium/high/critical), started_at, ended_at, duration_ms, reason_trace, prev_hash, hash | `migrations/001_actions.sql` | ☐ |
| DM-2 | `permissions` table: id, user_id, tool_or_scope, access_level (read/write/send/delete/spend), granted_at, granted_via (prompt/settings/policy), expires_at, usage_limit, revoked_at, revoked_reason | `migrations/001_actions.sql` | ☐ |
| DM-3 | `action_permission_links` table: action_id, permission_id, scope_check_result (within_scope/exceeded/none_required) | `migrations/001_actions.sql` | ☐ |
| DM-4 | `undo_records` table: action_id, reversible (bool), undo_method, undone_at, undone_by | `migrations/001_actions.sql` | ☐ |
| DM-5 | `alerts` table: id, action_id, type, severity, acknowledged_at | `migrations/001_actions.sql` | ☐ |
| DM-6 | Indexes on session_id, started_at, tool_name, status, risk_level, user_id | `migrations/001_actions.sql` | ☐ |
| DM-7 | Foreign keys and constraints (ON DELETE RESTRICT where appropriate) | `migrations/001_actions.sql` | ☐ |

---

## Core Behavior

| ID | Requirement | Where Implemented | Status |
|----|-------------|-------------------|--------|
| CB-1 | Middleware wrapper around EVERY tool call: check permission → write "pending" event → execute → write result → update hash chain | `lib/action-middleware.ts` | ☐ |
| CB-2 | Fail-closed on logging error: action blocked if logging fails | `lib/action-middleware.ts` | ☐ |
| CB-3 | Permission linkage: every action stores exact permission ID; denied attempts logged with reason | `lib/permission-checker.ts` | ☐ |
| CB-4 | Tamper evidence: each record contains hash of previous record; verify-integrity function; UI badge "Log verified" | `lib/hash-chain.ts`, `components/LogVerifiedBadge.tsx` | ☐ |
| CB-5 | Redaction: auto-mask passwords, API keys, tokens, card numbers, personal identifiers before storage | `lib/redaction.ts` | ☐ |
| CB-6 | Real-time streaming: new actions stream into UI live (SSE) | `app/api/actions/stream/route.ts`, `hooks/useActionStream.ts` | ☐ |
| CB-7 | Undo: reversible actions (file edit, calendar, draft) one-click Undo with confirmation; irreversible show "Cannot be undone" + compensating action | `lib/undo-engine.ts`, `components/UndoButton.tsx` | ☐ |
| CB-8 | Anomaly alerts: flag scope exceed, unusual time, unusual volume, high-risk resource; notify user | `lib/alert-rules.ts` | ☐ |
| CB-9 | Kill switch: one button to pause OKTIMAS and revoke all active permissions instantly; itself logged | `lib/kill-switch.ts`, `components/KillSwitch.tsx` | ☐ |

---

## User Interface

| ID | Requirement | Where Implemented | Status |
|----|-------------|-------------------|--------|
| UI-1 | Timeline view grouped by day: icon, human-readable sentence, time, status chip, risk dot, permission badge | `components/TimelineView.tsx` | ☐ |
| UI-2 | Search bar + filters: date range, tool, status, risk level, permission, keyword | `components/ActionFilters.tsx` | ☐ |
| UI-3 | Detail drawer: full input/output (redacted), reason, permission chain, related actions, undo button, copy link | `components/ActionDetailDrawer.tsx` | ☐ |
| UI-4 | "Permissions" tab: active/expired/revoked permissions with usage counts, Revoke button | `components/PermissionsTab.tsx` | ☐ |
| UI-5 | Summary dashboard: actions today, denied attempts, high-risk actions, permissions expiring | `components/SummaryDashboard.tsx` | ☐ |
| UI-6 | Empty, loading, error, offline states for every screen | All components | ☐ |
| UI-7 | Light/dark mode, keyboard navigation, screen-reader labels, English + Urdu (RTL) | `app/globals.css`, `lib/i18n.ts` | ☐ |
| UI-8 | Export to CSV, JSON, PDF with date range selection | `lib/export.ts`, `components/ExportDialog.tsx` | ☐ |

---

## Security & Privacy

| ID | Requirement | Where Implemented | Status |
|----|-------------|-------------------|--------|
| SP-1 | Encryption at rest and in transit, row-level security per user | `migrations/001_actions.sql` (RLS), TLS config | ☐ |
| SP-2 | Append-only storage; no UPDATE/DELETE on log rows except legally required erasure (itself logged) | `migrations/001_actions.sql` (triggers), `lib/legal-erasure.ts` | ☐ |
| SP-3 | Configurable retention policy and "delete my history" flow | `lib/retention.ts`, `components/DeleteHistoryDialog.tsx` | ☐ |
| SP-4 | Prompt injection protection: log content displayed as plain text only, never executed/rendered as HTML | All components use `dangerouslySetInnerHTML` never; text only | ☐ |
| SP-5 | Rate-limit and authenticate all history APIs | `lib/rate-limit.ts`, `middleware.ts` | ☐ |

---

## Deliverables

| ID | Deliverable | Where Implemented | Status |
|----|-------------|-------------------|--------|
| DV-1 | Architecture overview with Mermaid diagram | `docs/architecture.md` | ☐ |
| DV-2 | Complete database schema (SQL migrations) | `migrations/001_actions.sql` | ☐ |
| DV-3 | Backend: middleware, permission checker, logger, hash-chain verifier, undo engine, alert rules, REST/stream API with OpenAPI spec | `lib/`, `app/api/` | ☐ |
| DV-4 | Frontend: all components and screens | `components/`, `app/` | ☐ |
| DV-5 | Test suite: unit, integration, tamper-detection, permission-bypass, redaction, load test plan | `tests/` | ☐ |
| DV-6 | Threat model (STRIDE) and mitigations | `docs/threat-model.md` | ☐ |
| DV-7 | Rollout plan, monitoring metrics, future improvements | `docs/rollout.md` | ☐ |
| DV-8 | Self-critique: 10 biggest weaknesses + fixes | `docs/self-critique.md` | ☐ |

---

## Quality Bar

| ID | Requirement | Status |
|----|-------------|--------|
| QB-1 | Production-grade code, typed, commented where non-obvious, no placeholders/TODOs | ☐ |
| QB-2 | Every design decision has one-line justification in code comments | ☐ |
| QB-3 | Self-critique as hostile security reviewer + first-time user; top 10 weaknesses fixed | ☐ |
| QB-4 | All deliverables complete; no stopping early | ☐ |

---

## TONE

- UI text understandable by non-technical user
- Backend code implementable by engineer without guessing