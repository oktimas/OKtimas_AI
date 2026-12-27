"""MCP Auth Layer v1.0 — brain/mcp_auth.py

Feature sources (architecture/pattern adopt — koi upstream source copy nahi):
  sigbit/mcp-auth-proxy            (MIT)         -> bearer/API-key gate + rate limit
  atrawog/mcp-oauth-gateway        (Apache-2.0)  -> OAuth 2.1 resource server:
                                                    RFC 9728 metadata, RFC 8414 AS discovery
  loglux/authmcp-gateway           (MIT)         -> token verification + scope enforcement

MCP (2025-06-18) auth model: MCP server = OAuth 2.1 resource server;
client `Authorization: Bearer <token>` bhejta hai; 401 par
`WWW-Authenticate` mein protected-resource metadata URL aata hai.

Yahan jo hai (stdlib-only, offline-testable):
  - bearer parse + constant-time secret compare + token masking
  - API-key gate (sha256-hashed registry) aur JWT gate (HS256/384/512;
    exp/nbf/iat/aud/iss + leeway; `alg=none` hard reject)
  - OAuth 2.1 PKCE (S256) pair + verify (RFC 7636)
  - scope enforcement (resource + action)
  - per-client token-bucket rate limit (injectable clock)
  - RFC 9728 resource metadata + RFC 8414 AS metadata documents
  - redacted audit (super_guard.AuditLog reuse)
  - secrets sirf env/vault se (config mein sirf sha256 hashes)

Commands (`mcpauth ...` + tool #240 `mcp_auth`):
    mcpauth check | clients | metadata | limits | audit [n]
    mcpauth pkce | validate <jwt> | gate <headers-json> [scopes]

Honest limits: RS256/ES256 ke liye `cryptography` optional dep chahiye
(missing => honest error); live OAuth provider exchange (authorize/token
endpoints) network + client secrets maangta hai — yahan sirf metadata +
verification layer hai.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import re
import secrets
import time
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

VERSION = "1.0.0-oktimas-port"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_CONFIG_DEFAULT = _DATA_DIR / "mcp_auth.yaml"
_AUDIT_DEFAULT = _DATA_DIR / "mcp_auth_audit.jsonl"

JWT_ALGS = {"HS256": hashlib.sha256, "HS384": hashlib.sha384,
            "HS512": hashlib.sha512}
DEFAULT_LEEWAY = 30
JWT_SECRET_ENV = "OKTIMAS_MCP_JWT_SECRET"

_CONFIG: Optional[Dict[str, Any]] = None


class AuthError(Exception):
    """Auth failure with HTTP-ish status + machine code."""

    def __init__(self, code: str, message: str, status: int = 401):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status


# ── encoding / secret helpers ────────────────────────────────────────
def _b64url(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64url_decode(text: str) -> bytes:
    pad = "=" * (-len(text) % 4)
    return base64.urlsafe_b64decode(text + pad)


def sha256_hex(text: str) -> str:
    return hashlib.sha256(str(text or "").encode("utf-8")).hexdigest()


def mask(secret: str) -> str:
    """Token preview: sirf pehle 4 chars (logs/audit ke liye)."""
    s = str(secret or "")
    return (s[:4] + "…") if s else ""


def constant_time_eq(a: str, b: str) -> bool:
    return hmac.compare_digest(str(a or "").encode("utf-8"),
                               str(b or "").encode("utf-8"))


def parse_bearer(header: str) -> Optional[str]:
    """'Bearer xyz' -> 'xyz'; kuch aur / khaali -> None."""
    m = re.match(r"^\s*Bearer\s+(\S+)\s*$", str(header or ""), re.IGNORECASE)
    return m.group(1) if m else None


def _clock() -> float:
    return time.time()


# ── PKCE (RFC 7636, S256 only — OAuth 2.1 mandate) ───────────────────
def pkce_pair(verifier: Optional[str] = None,
              length: int = 64) -> Dict[str, str]:
    """(verifier, challenge, method). Verifier 43-128 chars per RFC."""
    if verifier:
        v = str(verifier)
        if not 43 <= len(v) <= 128:
            raise AuthError("invalid_verifier",
                            "PKCE verifier 43-128 chars hona chahiye")
    else:
        n = max(43, min(int(length or 64), 128))
        v = _b64url(secrets.token_bytes(48))[:n]
    challenge = _b64url(hashlib.sha256(v.encode("ascii")).digest())
    return {"verifier": v, "challenge": challenge, "method": "S256"}


def pkce_verify(verifier: str, challenge: str,
                method: str = "S256") -> bool:
    m = str(method or "S256").upper()
    if m != "S256":
        raise AuthError("unsupported_pkce_method",
                        "sirf S256 allowed (OAuth 2.1); plain reject")
    if not verifier or not challenge:
        return False
    calc = _b64url(hashlib.sha256(str(verifier).encode("ascii")).digest())
    return constant_time_eq(calc, str(challenge))


# ── JWT (HS256/384/512, stdlib only) ─────────────────────────────────
def jwt_encode(claims: Dict[str, Any], secret: str,
               alg: str = "HS256") -> str:
    a = str(alg or "HS256").upper()
    if a not in JWT_ALGS:
        raise AuthError("unsupported_alg", "alg allowed: %s"
                        % ", ".join(sorted(JWT_ALGS)), status=400)
    if not secret:
        raise AuthError("missing_secret", "JWT secret khaali", status=400)
    header = {"alg": a, "typ": "JWT"}
    h = _b64url(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    p = _b64url(json.dumps(dict(claims or {}),
                           separators=(",", ":")).encode("utf-8"))
    signing_input = ("%s.%s" % (h, p)).encode("ascii")
    sig = hmac.new(str(secret).encode("utf-8"), signing_input,
                   JWT_ALGS[a]).digest()
    return "%s.%s.%s" % (h, p, _b64url(sig))


def jwt_decode(token: str, secret: str,
               algorithms: Iterable[str] = ("HS256",),
               audience: Optional[str] = None,
               issuer: Optional[str] = None,
               leeway: int = DEFAULT_LEEWAY,
               now: Optional[float] = None,
               require_exp: bool = True) -> Dict[str, Any]:
    """Verify signature + claims. AuthError on any failure."""
    parts = str(token or "").split(".")
    if len(parts) != 3:
        raise AuthError("malformed_token", "JWT 3 parts ka nahi hai")
    h_b64, p_b64, s_b64 = parts
    try:
        header = json.loads(_b64url_decode(h_b64).decode("utf-8"))
        claims = json.loads(_b64url_decode(p_b64).decode("utf-8"))
        sig = _b64url_decode(s_b64)
    except Exception:
        raise AuthError("malformed_token", "JWT decode fail (base64/json)")

    alg = str(header.get("alg") or "").upper()
    if alg == "NONE" or not alg:
        raise AuthError("alg_none_rejected", "alg=none hamesha reject")
    allowed = {str(a).upper() for a in (algorithms or ())}
    if alg not in allowed:
        raise AuthError("alg_not_allowed",
                        "alg %s allowed nahi (%s)" % (alg, sorted(allowed)))
    if alg not in JWT_ALGS:
        raise AuthError("unsupported_alg",
                        "%s ke liye optional crypto dep chahiye" % alg)
    if not secret:
        raise AuthError("missing_secret",
                        "JWT secret nahi mila (env %s)" % JWT_SECRET_ENV)
    expected = hmac.new(str(secret).encode("utf-8"),
                        ("%s.%s" % (h_b64, p_b64)).encode("ascii"),
                        JWT_ALGS[alg]).digest()
    if not hmac.compare_digest(expected, sig):
        raise AuthError("bad_signature", "signature match nahi hui")

    ts = _clock() if now is None else float(now)
    lee = max(0, int(leeway or 0))
    if "exp" in claims:
        try:
            if ts > float(claims["exp"]) + lee:
                raise AuthError("token_expired", "token expire ho gaya")
        except (TypeError, ValueError):
            raise AuthError("bad_exp", "exp numeric nahi")
    elif require_exp:
        raise AuthError("missing_exp", "exp claim zaroori hai")
    if "nbf" in claims:
        try:
            if ts + lee < float(claims["nbf"]):
                raise AuthError("token_not_yet_valid", "nbf abhi nahi aaya")
        except (TypeError, ValueError):
            raise AuthError("bad_nbf", "nbf numeric nahi")
    if "iat" in claims:
        try:
            if float(claims["iat"]) > ts + lee:
                raise AuthError("bad_iat", "iat future mein hai")
        except (TypeError, ValueError):
            raise AuthError("bad_iat", "iat numeric nahi")
    if audience:
        aud = claims.get("aud")
        auds = aud if isinstance(aud, list) else ([aud] if aud else [])
        if str(audience) not in [str(a) for a in auds]:
            raise AuthError("invalid_audience", "audience match nahi")
    if issuer and str(claims.get("iss") or "") != str(issuer):
        raise AuthError("invalid_issuer", "issuer match nahi")
    claims["_header"] = header
    return claims


# ── scopes ───────────────────────────────────────────────────────────
def scopes_parse(value: Any) -> List[str]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        items = [str(v) for v in value]
    else:
        items = re.split(r"[\s,]+", str(value))
    return [i.strip() for i in items if i.strip()]


def scopes_allow(granted: Iterable[str], required: Iterable[str]) -> bool:
    """Har required scope granted mein ho (exact, wildcard nahi —
    `mcp:*` jaan bujh kar support nahi, warna over-grant chhup jata)."""
    g = set(scopes_parse(granted))
    return all(r in g for r in scopes_parse(required))


# ── rate limiting ────────────────────────────────────────────────────
class TokenBucket:
    """Per-client token bucket (injectable clock => deterministic tests)."""

    def __init__(self, capacity: float = 30.0,
                 refill_per_sec: float = 1.0,
                 now: Optional[float] = None):
        self.capacity = max(1.0, float(capacity or 1))
        self.refill = max(0.0, float(refill_per_sec or 0))
        self.tokens = self.capacity
        self.updated = _clock() if now is None else float(now)

    def _refill(self, now: float) -> None:
        if now > self.updated and self.refill:
            self.tokens = min(self.capacity,
                              self.tokens + (now - self.updated) * self.refill)
        self.updated = max(self.updated, now)

    def allow(self, n: float = 1.0, now: Optional[float] = None) -> bool:
        ts = _clock() if now is None else float(now)
        self._refill(ts)
        if self.tokens >= float(n or 1):
            self.tokens -= float(n or 1)
            return True
        return False

    def snapshot(self, now: Optional[float] = None) -> Dict[str, Any]:
        ts = _clock() if now is None else float(now)
        self._refill(ts)
        return {"tokens": round(self.tokens, 2),
                "capacity": self.capacity, "refill_per_sec": self.refill}


# ── config ───────────────────────────────────────────────────────────
def config_path() -> Path:
    p = os.environ.get("OKTIMAS_MCP_AUTH_CONFIG")
    return Path(p) if p else _CONFIG_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_MCP_AUTH_AUDIT_LOG")
    return Path(p) if p else _AUDIT_DEFAULT


def load_config(path: Optional[Path] = None, force: bool = False) -> Dict[str, Any]:
    global _CONFIG
    if _CONFIG is not None and not force and path is None:
        return _CONFIG
    p = Path(path) if path else config_path()
    if not p.exists():
        raise AuthError("config_missing", "config file nahi mili: %s" % p,
                        status=500)
    try:
        import yaml
    except Exception:
        raise AuthError("yaml_missing",
                        "PyYAML chahiye config parse ke liye", status=500)
    try:
        data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    except Exception as exc:
        raise AuthError("config_parse", "YAML parse fail: %s" % exc,
                        status=500)
    if not isinstance(data, dict):
        raise AuthError("config_parse", "config root dict hona chahiye",
                        status=500)
    data["_path"] = str(p)
    if path is None:
        _CONFIG = data
    return data


def reload_config() -> Dict[str, Any]:
    return load_config(force=True)


def validate_config(cfg: Dict[str, Any]) -> List[str]:
    """Config sanity — honest list of problems (khaali = theek)."""
    errs: List[str] = []
    if not isinstance(cfg, dict):
        return ["config dict nahi hai"]
    clients = cfg.get("clients") or {}
    if not isinstance(clients, dict) or not clients:
        errs.append("clients section khaali")
    for cid, meta in (clients or {}).items():
        if not isinstance(meta, dict):
            errs.append("client %s: dict nahi" % cid)
            continue
        digest = str(meta.get("secret_sha256") or "")
        if digest and not re.fullmatch(r"[0-9a-f]{64}", digest):
            errs.append("client %s: secret_sha256 64-hex nahi" % cid)
        if not digest and not meta.get("jwt_only"):
            errs.append("client %s: na secret_sha256 na jwt_only" % cid)
        if not scopes_parse(meta.get("scopes")):
            errs.append("client %s: scopes khaali" % cid)
    algs = [str(a).upper() for a in (cfg.get("algorithms") or ["HS256"])]
    for a in algs:
        if a not in JWT_ALGS:
            errs.append("alg %s support nahi (HS256/384/512 only)" % a)
    return errs


def jwt_secret() -> str:
    """Secret sirf env/vault se — config file mein plaintext nahi."""
    return os.environ.get(JWT_SECRET_ENV, "")


# ── metadata documents ───────────────────────────────────────────────
def resource_metadata(base_url: Optional[str] = None,
                      authorization_servers: Optional[List[str]] = None,
                      scopes_supported: Optional[List[str]] = None
                      ) -> Dict[str, Any]:
    """RFC 9728 protected resource metadata."""
    cfg = _safe_config()
    base = (base_url or os.environ.get("OKTIMAS_MCP_RESOURCE_URL")
            or cfg.get("resource") or "http://127.0.0.1:8765").rstrip("/")
    servers = authorization_servers or [os.environ.get("OKTIMAS_MCP_ISSUER")
                                        or cfg.get("issuer")
                                        or base]
    scopes = scopes_supported or scopes_parse(cfg.get("scopes_supported"))
    doc = {
        "resource": base,
        "authorization_servers": [str(s).rstrip("/") for s in servers],
        "bearer_methods_supported": ["header"],
    }
    if scopes:
        doc["scopes_supported"] = scopes
    doc["resource_metadata_url"] = (
        "%s/.well-known/oauth-protected-resource" % base)
    return doc


def as_metadata(issuer: Optional[str] = None,
                authorize_endpoint: Optional[str] = None,
                token_endpoint: Optional[str] = None,
                registration_endpoint: Optional[str] = None,
                scopes_supported: Optional[List[str]] = None
                ) -> Dict[str, Any]:
    """RFC 8414 authorization-server metadata."""
    cfg = _safe_config()
    iss = str(issuer or os.environ.get("OKTIMAS_MCP_ISSUER")
              or cfg.get("issuer") or "https://auth.oktimas.local").rstrip("/")
    doc = {
        "issuer": iss,
        "authorization_endpoint":
            authorize_endpoint or "%s/authorize" % iss,
        "token_endpoint": token_endpoint or "%s/token" % iss,
        "response_types_supported": ["code"],
        "grant_types_supported": ["authorization_code", "refresh_token"],
        "code_challenge_methods_supported": ["S256"],
        "token_endpoint_auth_methods_supported":
            ["client_secret_basic", "client_secret_post", "none"],
    }
    if registration_endpoint:
        doc["registration_endpoint"] = registration_endpoint
    scopes = scopes_supported or scopes_parse(cfg.get("scopes_supported"))
    if scopes:
        doc["scopes_supported"] = scopes
    return doc


def _safe_config() -> Dict[str, Any]:
    try:
        return load_config()
    except AuthError:
        return {}


# ── audit ────────────────────────────────────────────────────────────
def _audit(op: str, args: Dict[str, Any], status: str,
           detail: str = "", risk: str = "auth") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), human_owner="oktimas").record(
            tool="mcp_auth", arguments=dict(args),
            decision="ok" if status in ("allow", "success", "dry-run")
            else "deny",
            status=status, risk=risk, detail=detail[:500],
            mode="mcp-auth")
    except Exception:
        pass        # audit failure NEVER breaks the gate


# ── gate ─────────────────────────────────────────────────────────────
class AuthGate:
    """MCP resource-server gate: token -> client -> rate -> scopes."""

    def __init__(self, config: Optional[Dict[str, Any]] = None,
                 now: Optional[float] = None):
        self.config = config if config is not None else _safe_config()
        self.leeway = int(self.config.get("leeway") or DEFAULT_LEEWAY)
        self.audience = self.config.get("audience")
        self.issuer = self.config.get("issuer")
        self.algorithms = [str(a).upper() for a in
                           (self.config.get("algorithms") or ["HS256"])]
        self.clients: Dict[str, Any] = self.config.get("clients") or {}
        self._buckets: Dict[str, TokenBucket] = {}
        self._t0 = _clock() if now is None else float(now)

    # -- helpers
    def _rate_conf(self, client_id: str) -> Dict[str, Any]:
        meta = self.clients.get(client_id) or {}
        rate = meta.get("rate") if isinstance(meta, dict) else None
        if not isinstance(rate, dict):
            rate = self.config.get("rate") or {}
        return {"capacity": float(rate.get("capacity", 30) or 30),
                "refill_per_sec": float(rate.get("refill_per_sec", 1) or 0)}

    def bucket(self, client_id: str) -> TokenBucket:
        if client_id not in self._buckets:
            conf = self._rate_conf(client_id)
            self._buckets[client_id] = TokenBucket(
                conf["capacity"], conf["refill_per_sec"], now=self._t0)
        return self._buckets[client_id]

    def _client_from_api_key(self, token: str) -> Optional[Tuple[str, Dict]]:
        digest = sha256_hex(token)
        for cid, meta in self.clients.items():
            if not isinstance(meta, dict):
                continue
            stored = str(meta.get("secret_sha256") or "")
            if stored and constant_time_eq(stored, digest):
                return cid, meta
        return None

    def _www_authenticate(self, error: str) -> str:
        meta_url = resource_metadata().get("resource_metadata_url")
        return ('Bearer resource_metadata="%s", error="%s"' %
                (meta_url, error))

    def check(self, headers: Any, required_scopes: Iterable[str] = (),
              now: Optional[float] = None,
              path: str = "/mcp") -> Dict[str, Any]:
        """Decision dict — kabhi raise nahi karta."""
        ts = _clock() if now is None else float(now)
        hdrs = self._normalize_headers(headers)
        req = scopes_parse(required_scopes)
        token = parse_bearer(hdrs.get("authorization", ""))
        if not token:
            return self._deny(401, "missing_bearer", req, path, ts,
                              detail="Authorization header missing/invalid")

        client_id = None
        granted: List[str] = []
        try:
            if token.count(".") == 2:            # JWT path
                claims = jwt_decode(
                    token, jwt_secret(), algorithms=self.algorithms,
                    audience=self.audience, issuer=self.issuer,
                    leeway=self.leeway, now=ts)
                client_id = str(claims.get("client_id")
                                or claims.get("sub") or "jwt")
                granted = scopes_parse(claims.get("scope")
                                       or claims.get("scopes"))
            else:                                 # API-key path
                found = self._client_from_api_key(token)
                if not found:
                    raise AuthError("invalid_token", "API key match nahi")
                client_id, meta = found
                granted = scopes_parse(meta.get("scopes"))
        except AuthError as exc:
            return self._deny(exc.status, exc.code, req, path, ts,
                              detail=exc.message, token=token)

        bucket = self.bucket(client_id)
        if not bucket.allow(1, now=ts):
            return self._deny(429, "rate_limited", req, path, ts,
                              client=client_id, token=token,
                              detail="token bucket khaali")
        if not scopes_allow(granted, req):
            return self._deny(403, "insufficient_scope", req, path, ts,
                              client=client_id, token=token,
                              detail="granted=%s" % granted)

        res = {"allowed": True, "status": 200, "client": client_id,
               "scopes": granted, "required_scopes": req,
               "reason": "ok", "token_preview": mask(token),
               "path": path, "rate": bucket.snapshot(now=ts)}
        _audit("gate", {"client": client_id, "path": path,
                        "scopes": req, "token": mask(token)},
               "allow", "ok")
        return res

    def _deny(self, status: int, code: str, req: List[str], path: str,
              ts: float, client: Optional[str] = None,
              token: str = "", detail: str = "") -> Dict[str, Any]:
        res = {"allowed": False, "status": status, "client": client,
               "required_scopes": req, "reason": code, "detail": detail,
               "path": path, "token_preview": mask(token),
               "www_authenticate": self._www_authenticate(
                   "invalid_token" if status == 401 else code)}
        _audit("gate", {"client": client, "path": path, "scopes": req,
                        "token": mask(token)},
               "deny", "%s: %s" % (code, detail))
        return res

    @staticmethod
    def _normalize_headers(headers: Any) -> Dict[str, str]:
        out: Dict[str, str] = {}
        if isinstance(headers, dict):
            items = headers.items()
        elif isinstance(headers, str):
            try:
                parsed = json.loads(headers)
            except Exception:
                parsed = {}
            items = parsed.items() if isinstance(parsed, dict) else []
        elif isinstance(headers, (list, tuple)):
            items = headers
        else:
            items = []
        for k, v in items:
            out[str(k).strip().casefold()] = str(v)
        return out


# ── status / tool surface ────────────────────────────────────────────
def status_view() -> str:
    cfg = _safe_config()
    errs = validate_config(cfg) if cfg else ["config load nahi hui"]
    algs = [str(a).upper() for a in (cfg.get("algorithms") or ["HS256"])]
    lines = [
        "🔐 MCP AUTH LAYER v%s (auth-proxy + OAuth 2.1 gateway patterns)"
        % VERSION,
        "  config:  %s" % config_path(),
        "  clients: %d | algorithms: %s | leeway: %ss"
        % (len(cfg.get("clients") or {}), ",".join(algs),
           cfg.get("leeway") or DEFAULT_LEEWAY),
        "  issuer:  %s" % (cfg.get("issuer") or "-"),
        "  audience:%s" % (cfg.get("audience") or "-"),
        "  jwt secret: %s" % ("✅ env se mila (masked)"
                              if jwt_secret() else
                              "⚠️ missing (%s)" % JWT_SECRET_ENV),
        "  resource metadata: %s"
        % resource_metadata().get("resource_metadata_url"),
        "  audit:   %s" % audit_path(),
    ]
    if errs:
        lines.append("  ⚠️ config issues:")
        lines += ["    - %s" % e for e in errs]
    else:
        lines.append("  ✅ config valid")
    return "\n".join(lines)


def clients_view() -> str:
    cfg = _safe_config()
    clients = cfg.get("clients") or {}
    if not clients:
        return "🔐 clients: koi nahi (config khaali)"
    lines = ["🔐 MCP AUTH CLIENTS (%d):" % len(clients)]
    for cid, meta in clients.items():
        if not isinstance(meta, dict):
            lines.append("  • %s — invalid entry" % cid)
            continue
        conf = AuthGate(cfg).bucket(cid)
        lines.append("  • %s — scopes=%s | rate=%s/%ss | secret=%s"
                     % (cid, ",".join(scopes_parse(meta.get("scopes"))),
                        int(conf.capacity), conf.refill,
                        "sha256" if meta.get("secret_sha256") else
                        ("jwt-only" if meta.get("jwt_only") else "none")))
    return "\n".join(lines)


def audit_tail(limit: int = 20) -> str:
    p = audit_path()
    if not p.exists():
        return "(mcp_auth audit: khaali — abhi koi decision nahi)"
    rows: List[Dict[str, Any]] = []
    for raw in p.read_text(encoding="utf-8",
                           errors="replace").splitlines()[-max(1, int(limit)):]:
        try:
            rows.append(json.loads(raw))
        except Exception:
            continue
    if not rows:
        return "(mcp_auth audit: khaali)"
    lines = ["🔐 MCP AUTH AUDIT (latest %d):" % len(rows)]
    for r in rows:
        args = r.get("arguments") or {}
        lines.append("  • [%s] %s %s client=%s → %s %s"
                     % (r.get("ts_utc", "?"), r.get("tool", "?"),
                        args.get("path", "-"),
                        args.get("client") or "-", r.get("status", "?"),
                        (r.get("detail") or "")[:60]))
    return "\n".join(lines)


def tool_mcp_auth(op: str = "check", token: str = "", headers: str = "",
                  scopes: str = "", audience: str = "", issuer: str = "",
                  claims: str = "", verifier: str = "",
                  challenge: str = "", limit: int = 20) -> str:
    """Registry tool #240 `mcp_auth` — op dispatch, never raises."""
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return status_view()
        if o == "config_show":
            cfg = _safe_config()
            safe = json.loads(json.dumps(cfg, default=str))
            for meta in (safe.get("clients") or {}).values():
                if isinstance(meta, dict) and meta.get("secret_sha256"):
                    meta["secret_sha256"] = \
                        str(meta["secret_sha256"])[:12] + "…(masked)"
            return json.dumps(safe, indent=2, ensure_ascii=False)
        if o == "clients":
            return clients_view()
        if o == "pkce":
            pair = pkce_pair(verifier or None)
            if challenge:
                pair["verified"] = pkce_verify(pair["verifier"], challenge)
            return json.dumps(pair, indent=2)
        if o == "validate":
            cfgg = _safe_config()
            cl = jwt_decode(
                token, jwt_secret(),
                algorithms=[str(a).upper() for a in
                            (cfgg.get("algorithms") or ["HS256"])],
                audience=audience or cfgg.get("audience"),
                issuer=issuer or cfgg.get("issuer"),
                leeway=int(cfgg.get("leeway") or DEFAULT_LEEWAY))
            return json.dumps({"status": "ok", "claims": cl,
                               "token_preview": mask(token)},
                              indent=2, default=str)
        if o == "gate":
            gate = AuthGate()
            return json.dumps(gate.check(headers or "{}", scopes),
                              indent=2, default=str)
        if o == "metadata":
            return json.dumps({"protected_resource": resource_metadata(),
                               "authorization_server": as_metadata()},
                              indent=2)
        if o == "limits":
            gate = AuthGate()
            rows = []
            for cid in (gate.config.get("clients") or {}):
                rows.append({cid: gate.bucket(cid).snapshot()})
            return json.dumps({"rate_limits": rows}, indent=2)
        if o == "audit":
            return audit_tail(limit)
        if o == "token":
            cfgg = _safe_config()
            body = json.loads(claims) if claims else {}
            body.setdefault("iss", issuer or cfgg.get("issuer"))
            body.setdefault("aud", audience or cfgg.get("audience"))
            body.setdefault("exp", int(_clock()) + 3600)
            body.setdefault("scope", scopes or "mcp:read")
            return json.dumps(
                {"token": jwt_encode(body, jwt_secret()),
                 "claims": body, "alg": "HS256"}, indent=2, default=str)
        if o == "reload":
            reload_config()
            return "✅ config reload ho gayi: %s" % config_path()
        return ("❌ mcp_auth ops: check | config_show | clients | pkce | "
                "validate | gate | metadata | limits | audit | token | "
                "reload")
    except AuthError as exc:
        return "❌ %s: %s" % (exc.code, exc.message)
    except Exception as exc:
        return "❌ mcp_auth %s: %s: %s" % (o, type(exc).__name__,
                                          str(exc)[:150])


def handle_mcp_auth_command(text: str, raw: str = ""):
    """`mcpauth ...` dispatcher — None agar prefix match na ho."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0].casefold() not in ("mcpauth", "mcp-auth"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""
    if sub in ("", "check", "status"):
        return status_view()
    if sub == "clients":
        return clients_view()
    if sub == "metadata":
        return tool_mcp_auth(op="metadata")
    if sub in ("pkce", "limits", "reload"):
        return tool_mcp_auth(op=sub)
    if sub == "validate":
        return tool_mcp_auth(op="validate", token=rest)
    if sub == "audit":
        n = rest or "20"
        return audit_tail(int(n) if str(n).isdigit() else 20)
    if sub == "gate":
        hdrs, scopes = "{}", ""
        if rest.startswith("{"):
            try:
                obj, idx = json.JSONDecoder().raw_decode(rest)
                hdrs = json.dumps(obj)
                scopes = rest[idx:].strip()
            except ValueError:
                hdrs = rest
        else:
            pieces = rest.split(maxsplit=1)
            hdrs = pieces[0] if pieces else "{}"
            scopes = pieces[1] if len(pieces) > 1 else ""
        return tool_mcp_auth(op="gate", headers=hdrs, scopes=scopes)
    return ("❌ mcpauth ops: check | clients | metadata | pkce | validate "
            "<jwt> | gate <headers-json> [scopes] | limits | audit [n] | "
            "reload")
