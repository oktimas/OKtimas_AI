# MCP Auth Layer v1.0 — OAuth 2.1 gateway (features #85-87)

`brain/mcp_auth.py` — MCP (2025-06-18) auth model ka stdlib-only
implementation. Upstream patterns:

| Feature | License | Kya liya |
|---|---|---|
| sigbit/mcp-auth-proxy | **MIT** | bearer/API-key gate + rate limiting |
| atrawog/mcp-oauth-gateway | **Apache-2.0** | resource-server gateway, RFC 9728/8414 metadata |
| loglux/authmcp-gateway | **MIT** | token verification + scope enforcement |

Provenance: `external/mcp_auth/ORIGIN.md` (LICENSE files verbatim, license
correction documented: #86 MIT nahi, Apache-2.0 hai).

## Commands (`mcpauth ...` — master_brain route + tool #240 `mcp_auth`)

| Command | Kya karta hai |
|---|---|
| `mcpauth` / `mcpauth check` | config, clients, algorithms, JWT secret presence, metadata URL, audit path |
| `mcpauth clients` | client list + scopes + rate + secret mode |
| `mcpauth metadata` | RFC 9728 protected-resource + RFC 8414 AS metadata JSON |
| `mcpauth pkce` | naya PKCE (S256) verifier/challenge pair |
| `mcpauth validate <jwt>` | token verify (signature + iss/aud/exp) → claims |
| `mcpauth gate <headers-json> [scopes]` | poora gate decision (401/403/429/200) |
| `mcpauth limits` | per-client token-bucket snapshots |
| `mcpauth audit [n]` | redacted decision audit tail |
| `mcpauth reload` | config dobara load |

## Gate order (deterministic)

1. `Authorization: Bearer <token>` parse (missing/invalid → **401** +
   `WWW-Authenticate` with `resource_metadata=` URL)
2. Token verify: JWT (HS256/384/512; `alg=none` reject; exp/nbf/iat/aud/iss,
   leeway 30s) ya API key (sha256 hash constant-time compare)
3. Per-client **token bucket** (capacity + refill) → **429**
4. Scope check (exact match; wildcard over-grant jaan bujh kar reject) → **403**
5. Redacted audit row (token sirf first 4 chars)

## Secrets (Hassan's rule)

- Config mein **sirf sha256 hashes** (`brain/data/mcp_auth.yaml`).
- JWT signing key sirf env/vault: `OKTIMAS_MCP_JWT_SECRET`.
- Audit/log mein token kabhi poora nahi (`okti…` style mask).

## Env knobs

| Env | Default |
|---|---|
| `OKTIMAS_MCP_AUTH_CONFIG` | `brain/data/mcp_auth.yaml` |
| `OKTIMAS_MCP_AUTH_AUDIT_LOG` | `brain/data/mcp_auth_audit.jsonl` |
| `OKTIMAS_MCP_JWT_SECRET` | *(none — env/vault only)* |
| `OKTIMAS_MCP_RESOURCE_URL` | config `resource` |
| `OKTIMAS_MCP_ISSUER` | config `issuer` |

## Tests

`tests/test_mcp_auth.py` — **61 offline tests**: bearer parse/mask/constant-time,
PKCE pair/verify/plain-reject, JWT roundtrip + bad signature + expired +
leeway + nbf + iat + aud/iss mismatch + `alg=none` + alg-not-allowed +
HS512 + malformed + missing secret, scopes (no wildcard), token bucket
drain/refill/snapshot, config load/validate/missing/reload, RFC metadata
shapes + env override, gate (401/403/429/200 + audit rows + JSON headers),
status/clients/audit views, tool ops (config_show masks hashes, token mint,
validate), dispatcher routes.

## Limitations (honest)

- **RS256/ES256** verification ke liye `cryptography` optional dependency
  chahiye — missing ho to honest error (HS* hamesha available).
- Live **authorization-code exchange** (provider ke `/authorize` + `/token`
  par jaana) yahan nahi — us ke liye client_id/secret + network chahiye;
  ye layer verification + metadata + gate deti hai.
- HTTP server binding / reverse-proxy deployment alag step hai (approval-gated).
