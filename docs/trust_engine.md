# OKTIMAS Trust Engine — usage guide (2026-10-29)

**Origin:** AgentGuard kernel (MIT) port — provenance:
`external/agentguard/ORIGIN.md`. Upstream-compatible API rakhta hai
(+ OKTIMAS upgrades). DB: `brain/data/trust.db` (override:
`OKTIMAS_TRUST_DB`). Stdlib-only (sqlite3/hashlib) — zero deps.

## Trust ladder
TRUSTED (0-19) -> LIMITED (20-39) -> OBSERVED (40-59) ->
SUSPICIOUS (60-79) -> QUARANTINED (80-99) -> REVOKED (100)

- Penalties: spam 20, multiple_flags 25, abuse 30, high_risk_activity 35,
  unsafe_tool_use 35, drug_listing/unauthorized_access 40,
  prompt_injection_attempt 45, fake_verification 50, secret_leak_attempt
  55, hate_speech 60, destructive_request 65, sandbox_escape_attempt 70
- Recovery: bibbhoop -15 (good behaviour); approved appeal -30.
- Cap 100.

## OKTIMAS tier gate (Trust Core ke 0-3 tiers ka mapping)
| Level | Max tier |
|---|---|
| TRUSTED | 3 |
| LIMITED | 2 |
| OBSERVED | 1 |
| SUSPICIOUS | 0 (read-only) |
| QUARANTINED / REVOKED | deny ALL (hard block) |

`gate(agent_id, tier) -> (allowed, reason)` — is_allowed sab se pehle
check karo koi action se pehle.

## Tamper-evident audit
Har violation/recovery/appeal row hash-chained (prev_hash chain).
`verify_chain(agent_id) -> (ok, problems)` — koi bhi DB tampering
pakra lega. (OKTIMAS rule: append-only audit.)

## Tool (agent ke liye): `trust` (tool #235)
    run_tool("trust", op="check", agent_id="x")
    run_tool("trust", op="penalty", agent_id="x", violation="spam",
             details="why")
    run_tool("trust", op="recover", agent_id="x", reason="review ok")
    run_tool("trust", op="revoke", agent_id="x", reason="critical")
    run_tool("trust", op="appeal", agent_id="x", reason="...",
             evidence="...")
    run_tool("trust", op="review", agent_id="x", verdict="approve",
             review_note="human reviewed")
    run_tool("trust", op="history" | "gate" | "verify", agent_id="x", ...)
    op=check bina agent_id => sab agents ki list

## Wiring options (stage-1 committed)
- Manual/agent-driven: `trust` tool.
- Next (optional wiring, Hassan ke hukam par): run_tool dispatch mein
  `is_allowed` + `gate()` pre-check hooks Sin per risky tool; dashboard
  Trust panel (purple neon glass); approval flow auto-apply penalties.
