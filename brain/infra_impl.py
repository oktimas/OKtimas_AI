"""Infrastructure implementations (house code, stdlib only, offline).

Behind #518-#587 of Hassan's second list: Vault, OpenBao, Infisical, SOPS, age,
cryptography, libsodium, Tink, mkcert, Certbot, lego, step-ca, cosign, in-toto,
SLSA, Bitwarden, KeePassXC (secrets + crypto + PKI); tcpdump, iperf, mtr,
bandwhich, ntopng (network ops); Coolify, Dokploy, CapRover, Dokku, Kamal,
Portainer, Vaultwarden, Gitea, Woodpecker, Immich, Paperless-ngx (self-hosting);
Authentik, Authelia, Keycloak, ZITADEL (identity); Plausible, Umami, PostHog,
Matomo (analytics); Uptime Kuma, Healthchecks, Gatus, Homepage, Dashy,
Home Assistant (observability); Syncthing, Restic, Borg, Kopia, rclone, MinIO,
SeaweedFS, Ceph, Rook, Longhorn, Harbor, Zot (backup + storage); Pi-hole,
AdGuard Home, Caddy, Traefik, NPM, cloudflared, frp, bore, rathole, localtunnel,
Pangolin (DNS + proxy + tunnels).

Everything is a plan, a calculation or an audit of data the caller supplies.
No credential is ever emitted, no service is contacted, no certificate is issued.
"""
from __future__ import annotations

import hashlib
import math
import re
from typing import Any, Dict, List, Sequence, Tuple

from brain import repo_bridge as rb


def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    return [value]


def _num(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


# =========================================================================== #
# secrets + crypto + PKI (Vault, OpenBao, SOPS, age, cosign, step-ca, …)
# =========================================================================== #
def secret_plan(secrets: Any, roles: Any = ()) -> Dict[str, Any]:
    """Vault-style plan: secret paths, who may read them, TTL and rotation."""
    rows = []
    for item in _as_list(secrets):
        if isinstance(item, dict):
            path = rb.clean(item.get("path") or item.get("name"), 120)
            readers = [rb.clean(r, 60) for r in _as_list(item.get("readers")) if rb.clean(r, 60)]
            ttl = rb.clean(item.get("ttl") or "24h", 20)
            rotate = rb.clean(item.get("rotate") or "90d", 20)
        else:
            path, readers, ttl, rotate = rb.clean(item, 120), [], "24h", "90d"
        if path:
            rows.append({"path": path, "readers": readers, "ttl": ttl, "rotate": rotate})
    if not rows:
        return {"ok": False, "error": "secrets required",
                "example": {"secrets": [{"path": "kv/openai", "readers": ["agent"],
                                         "ttl": "12h", "rotate": "30d"}]}}
    known_roles = {rb.clean(r if not isinstance(r, dict) else r.get("name"), 60)
                   for r in _as_list(roles)} - {""}
    orphans = sorted({reader for row in rows for reader in row["readers"]
                      if known_roles and reader not in known_roles})
    long_lived = [row["path"] for row in rows if row["ttl"].endswith("d")
                  and int(re.sub(r"\D", "", row["ttl"]) or 0) > 7]
    policies = [{"name": "read-" + re.sub(r"[^a-z0-9]+", "-", row["path"].lower()),
                 "path": row["path"], "capabilities": ["read"], "identities": row["readers"]}
                for row in rows]
    return {"ok": True, "secrets": len(rows), "policies": policies[:50],
            "orphan_readers": orphans, "long_lived_ttl": long_lived,
            "audit": "enable the audit device before the first secret is written",
            "rule": "least privilege: one policy per path, no wildcard reads",
            "verdict": "plan ready" if not orphans else "fix the orphan readers first"}


_CRYPTO_MENU = {
    "symmetric": {"aes-gcm": "AES-256-GCM (hardware accelerated, standard)",
                  "chacha": "ChaCha20-Poly1305 (fast without AES-NI, mobile)"},
    "signature": {"ed25519": "Ed25519 (short keys, fast, modern)",
                  "ecdsa-p256": "ECDSA P-256 (FIPS-friendly)",
                  "rsa-3072": "RSA-3072 (legacy compatibility only)"},
    "hash": {"sha256": "SHA-256 (default)", "sha3-256": "SHA3-256 (different construction)",
             "blake3": "BLAKE3 (fastest, non-NIST)"},
    "kdf": {"argon2id": "Argon2id (password hashing first choice)",
            "scrypt": "scrypt (solid alternative)", "pbkdf2": "PBKDF2 (legacy only)"},
}


def crypto_plan(use_case: str, constraints: Any = None) -> Dict[str, Any]:
    """Pick a crypto suite from the use case and constraints (no key material)."""
    case = rb.clean(use_case, 120).lower()
    if not case:
        return {"ok": False, "error": "use_case required",
                "example": {"use_case": "encrypt api tokens at rest",
                            "constraints": {"fips": False, "mobile": True}}}
    cfg = constraints if isinstance(constraints, dict) else {}
    fips = bool(cfg.get("fips"))
    mobile = bool(cfg.get("mobile"))
    legacy = bool(cfg.get("legacy_interop"))
    symmetric = "aes-gcm" if (fips or not mobile) else "chacha"
    signature = "rsa-3072" if legacy else ("ecdsa-p256" if fips else "ed25519")
    kdf = "pbkdf2" if legacy else "argon2id"
    suite = {"symmetric": _CRYPTO_MENU["symmetric"][symmetric],
             "signature": _CRYPTO_MENU["signature"][signature],
             "hash": _CRYPTO_MENU["hash"]["sha256"],
             "kdf": _CRYPTO_MENU["kdf"][kdf]}
    return {"ok": True, "use_case": case, "suite": suite,
            "constraints": {"fips": fips, "mobile": mobile, "legacy_interop": legacy},
            "never_do": ["roll your own cipher", "reuse an IV/nonce", "log key material",
                         "encrypt without authentication (GCM/ChaCha only)"],
            "verdict": "suite chosen"}


def cert_plan(domains: Any, kind: str = "acme") -> Dict[str, Any]:
    """Certificate plan: ACME vs internal CA, SAN set, renewal window, key type."""
    hosts = [rb.clean(d, 200).lower() for d in _as_list(domains) if rb.clean(d, 200)]
    if not hosts:
        return {"ok": False, "error": "domains required",
                "example": {"domains": ["example.com", "*.example.com"], "kind": "acme"}}
    mode = rb.clean(kind, 20).lower() or "acme"
    wildcards = [h for h in hosts if h.startswith("*.")]
    internal = mode in ("internal", "step-ca", "mkcert", "self-signed")
    return {"ok": True, "domains": len(hosts), "kind": mode,
            "issuer": ("internal CA (step-ca / mkcert) — trust it explicitly on clients"
                       if internal else "ACME (Let's Encrypt / ZeroSSL) via certbot or lego"),
            "wildcards": wildcards,
            "key_type": "ECDSA P-256 (smaller, faster) or RSA-2048 for old clients",
            "renewal": "renew at 30 days left; reload the service automatically",
            "validation": ("DNS-01 (needed for wildcards)" if wildcards else "HTTP-01 or TLS-ALPN-01"),
            "http2_acme": "keep /.well-known/acme-challenge reachable before switching",
            "verdict": "plan ready"}


def provenance_plan(artifacts: Any, target_level: int = 3) -> Dict[str, Any]:
    """SLSA/in-toto/cosign: what is missing to reach the requested level."""
    rows = []
    for item in _as_list(artifacts):
        if isinstance(item, dict):
            name = rb.clean(item.get("name"), 160)
            signed = bool(item.get("signed"))
            has_sbom = bool(item.get("sbom"))
            reproducible = bool(item.get("reproducible"))
            isolated = bool(item.get("isolated_build"))
        else:
            name, signed, has_sbom = rb.clean(item, 160), False, False
            reproducible = isolated = False
        if name:
            rows.append({"name": name, "signed": signed, "sbom": has_sbom,
                         "reproducible": reproducible, "isolated_build": isolated})
    if not rows:
        return {"ok": False, "error": "artifacts required",
                "example": {"artifacts": [{"name": "app.tar.gz", "signed": True}],
                            "target_level": 3}}
    level = max(1, min(int(target_level or 3), 4))
    needs = {1: ["documented build process"],
             2: ["hosted build service", "signed provenance attestation"],
             3: ["hardened/isolated build", "non-falsifiable provenance", "SBOM"],
             4: ["two-party review", "hermetic reproducible build"]}[level]
    gaps = []
    for row in rows:
        if level >= 2 and not row["signed"]:
            gaps.append("%s: not signed (cosign)" % row["name"])
        if level >= 3 and not row["sbom"]:
            gaps.append("%s: no SBOM attached" % row["name"])
        if level >= 4 and not row["reproducible"]:
            gaps.append("%s: build not reproducible" % row["name"])
        if level >= 3 and not row["isolated_build"]:
            gaps.append("%s: build not isolated" % row["name"])
    return {"ok": True, "artifacts": len(rows), "target_level": level,
            "requirements": needs, "gaps": gaps[:40], "gap_count": len(gaps),
            "tooling": ["cosign sign/verify", "in-toto attestations", "syft SBOM"],
            "verdict": "compliant" if not gaps else "%d gap(s) to close" % len(gaps)}


# =========================================================================== #
# network ops (tcpdump, iperf, mtr, bandwhich, ntopng)
# =========================================================================== #
def capture_plan(interface: str = "any", filters: Any = (), duration_s: int = 60,
                 snaplen: int = 256) -> Dict[str, Any]:
    """Plan a packet capture: BPF filter, ring buffer, size and privacy note.

    Default snaplen is 256 bytes (headers only).  Pass a larger snaplen — or 0 for
    the full frame — only when the payload itself is the evidence, and expect the
    size estimate to grow with it.
    """
    iface = rb.clean(interface, 60) or "any"
    expr = " and ".join(rb.clean(f, 120) for f in _as_list(filters) if rb.clean(f, 120)) or "ip"
    seconds = max(1, int(duration_s or 60))
    snap = max(64, int(snaplen or 256))
    # conservative estimate: 2000 packets/s at 40% of snaplen
    est_mb = seconds * 2000 * snap * 0.4 / 1_048_576
    return {"ok": True, "interface": iface, "filter": expr, "duration_s": seconds,
            "snaplen": snap, "estimated_mb": round(est_mb, 2),
            "ring_buffer": "-C 100 -W 10 (rotate at 100 MB, keep 10 files)",
            "privacy": "captures may contain personal data — store encrypted, delete after analysis",
            "permission": "needs elevated capture rights; ask before starting",
            "verdict": "capture plan ready"}


def throughput_plan(rtt_ms: float = 40.0, window_kb: float = 256.0,
                    mtu: int = 1500, loss_pct: float = 0.0) -> Dict[str, Any]:
    """Bandwidth-delay product and the real ceiling a window can reach."""
    rtt = max(0.1, _num(rtt_ms, 40.0)) / 1000.0
    window = max(1.0, _num(window_kb, 256.0)) * 1024 * 8      # bits
    bdp_bits = window
    max_mbps = (bdp_bits / rtt) / 1_000_000
    needed_window_kb = (100_000_000 / 8 * rtt) / 1024        # for 100 Mbit/s
    loss = max(0.0, _num(loss_pct, 0.0)) / 100.0
    effective = max_mbps * (1 - loss) ** 1.5 if loss else max_mbps
    return {"ok": True, "rtt_ms": round(rtt * 1000, 2), "window_kb": round(window / 8192, 1),
            "mtu": int(mtu or 1500),
            "max_throughput_mbps": round(max_mbps, 2),
            "with_loss_mbps": round(effective, 2),
            "window_for_100mbps_kb": round(needed_window_kb, 1),
            "advice": ("enable window scaling and raise the receive buffer"
                       if window / 1024 < needed_window_kb else "window is sufficient"),
            "verdict": "ceiling %.1f Mbps" % effective}


def path_analysis(hops: Any) -> Dict[str, Any]:
    """mtr-style path summary: where loss and latency appear."""
    rows = []
    for index, hop in enumerate(_as_list(hops), 1):
        if isinstance(hop, dict):
            rows.append({"hop": index,
                         "host": rb.clean(hop.get("host") or hop.get("ip"), 80),
                         "loss_pct": _num(hop.get("loss_pct") or hop.get("loss"), 0.0),
                         "avg_ms": _num(hop.get("avg_ms") or hop.get("avg"), 0.0),
                         "jitter_ms": _num(hop.get("jitter_ms") or hop.get("jitter"), 0.0)})
        else:
            rows.append({"hop": index, "host": rb.clean(hop, 80), "loss_pct": 0.0,
                         "avg_ms": 0.0, "jitter_ms": 0.0})
    if not rows:
        return {"ok": False, "error": "hops required",
                "example": {"hops": [{"host": "gw", "avg_ms": 2}, {"host": "isp", "avg_ms": 18, "loss_pct": 8}]}}
    worst_loss = max(rows, key=lambda r: r["loss_pct"])
    slowest = max(rows, key=lambda r: r["avg_ms"])
    jittery = max(rows, key=lambda r: r["jitter_ms"])
    deltas = [rows[i]["avg_ms"] - rows[i - 1]["avg_ms"] for i in range(1, len(rows))]
    return {"ok": True, "hops": len(rows), "path": rows,
            "loss_at": worst_loss["host"] if worst_loss["loss_pct"] > 0 else None,
            "worst_loss_pct": round(worst_loss["loss_pct"], 2),
            "slowest_hop": slowest["host"], "slowest_ms": round(slowest["avg_ms"], 2),
            "jitter_hop": jittery["host"] if jittery["jitter_ms"] else None,
            "biggest_delta_ms": round(max(deltas), 2) if deltas else 0.0,
            "verdict": ("loss starts at %s" % worst_loss["host"]) if worst_loss["loss_pct"] >= 1
                       else "path is clean"}


# =========================================================================== #
# self-hosting (Coolify, Dokploy, CapRover, Dokku, Kamal, Portainer, …)
# =========================================================================== #
def deploy_plan(services: Any, target: str = "") -> Dict[str, Any]:
    """Ordered deploy plan with health gates, migrations and rollback."""
    rows = []
    for item in _as_list(services):
        if isinstance(item, dict):
            rows.append({"name": rb.clean(item.get("name"), 80),
                         "depends_on": [rb.clean(d, 80) for d in _as_list(item.get("depends_on"))],
                         "health": rb.clean(item.get("health") or "/healthz", 120),
                         "migrates": bool(item.get("migrates"))})
        else:
            rows.append({"name": rb.clean(item, 80), "depends_on": [], "health": "/healthz",
                         "migrates": False})
    rows = [r for r in rows if r["name"]]
    if not rows:
        return {"ok": False, "error": "services required",
                "example": {"services": [{"name": "api", "depends_on": ["db"],
                                          "migrates": True}]}}
    names = {r["name"] for r in rows}
    unknown = sorted({d for r in rows for d in r["depends_on"] if d not in names})
    levels: Dict[int, List[str]] = {}
    depth: Dict[str, int] = {}

    def _level(name: str, seen: Tuple[str, ...] = ()) -> int:
        if name in depth:
            return depth[name]
        if name in seen:
            return 0
        deps = [d for d in next((r["depends_on"] for r in rows if r["name"] == name), [])
                if d in names]
        value = 0 if not deps else 1 + max(_level(d, seen + (name,)) for d in deps)
        depth[name] = value
        return value

    for row in rows:
        levels.setdefault(_level(row["name"]), []).append(row["name"])
    steps = []
    for wave in sorted(levels):
        for name in sorted(levels[wave]):
            entry = next(r for r in rows if r["name"] == name)
            steps.append({"step": len(steps) + 1, "service": name,
                          "wait_for": entry["health"],
                          "migrate_first": entry["migrates"],
                          "rollback": "keep the previous image tag; revert on failed health"})
    return {"ok": True, "services": len(rows), "waves": len(levels),
            "steps": steps, "unknown_dependencies": unknown,
            "gate": "health check must pass before the next wave",
            "verdict": "plan ready" if not unknown else "fix the dependency names"}


def service_catalog(services: Any) -> Dict[str, Any]:
    """Inventory: what runs where, what backs it up, who owns it."""
    rows, gaps = [], []
    for item in _as_list(services):
        if not isinstance(item, dict):
            item = {"name": item}
        name = rb.clean(item.get("name"), 80)
        if not name:
            continue
        row = {"name": name, "ports": _as_list(item.get("ports")),
               "owner": rb.clean(item.get("owner"), 60),
               "backup": rb.clean(item.get("backup"), 60),
               "url": rb.clean(item.get("url"), 200),
               "critical": bool(item.get("critical"))}
        rows.append(row)
        if not row["owner"]:
            gaps.append("%s: no owner" % name)
        if not row["backup"]:
            gaps.append("%s: no backup policy" % name)
        if not row["url"]:
            gaps.append("%s: no documented URL" % name)
    if not rows:
        return {"ok": False, "error": "services required",
                "example": {"services": [{"name": "gitea", "ports": [3000],
                                          "owner": "hassan", "backup": "daily"}]}}
    return {"ok": True, "services": len(rows), "catalog": rows,
            "critical": [r["name"] for r in rows if r["critical"]],
            "gaps": gaps[:40], "gap_count": len(gaps),
            "verdict": "complete" if not gaps else "%d gap(s)" % len(gaps)}


def rollback_plan(release: Any) -> Dict[str, Any]:
    """Rollback runbook: what to revert, in what order, and the data risk."""
    info = release if isinstance(release, dict) else {"version": rb.clean(release, 40)}
    version = rb.clean(info.get("version"), 40) or "current"
    previous = rb.clean(info.get("previous"), 40) or "previous"
    migrated = bool(info.get("migrated"))
    steps = [{"step": 1, "action": "stop new traffic (feature flag / LB drain)"},
             {"step": 2, "action": "redeploy image %s" % previous},
             {"step": 3, "action": "verify health checks and error rate"}]
    if migrated:
        steps.append({"step": 4, "action": "restore the pre-release database snapshot",
                      "risk": "data written after the release will be lost"})
    steps.append({"step": len(steps) + 1, "action": "announce and log the rollback"})
    return {"ok": True, "from": version, "to": previous, "migrated": migrated,
            "steps": steps, "estimated_minutes": 5 if not migrated else 25,
            "verdict": "safe rollback" if not migrated else "rollback loses post-release writes"}


# =========================================================================== #
# identity + access (Authentik, Authelia, Keycloak, ZITADEL)
# =========================================================================== #
def sso_plan(apps: Any, users: Any = ()) -> Dict[str, Any]:
    """SSO rollout plan: protocol per app, group mapping, MFA policy."""
    rows = []
    for item in _as_list(apps):
        if isinstance(item, dict):
            rows.append({"app": rb.clean(item.get("app") or item.get("name"), 80),
                         "saml": bool(item.get("saml")), "oidc": bool(item.get("oidc", True)),
                         "public": bool(item.get("public"))})
        else:
            rows.append({"app": rb.clean(item, 80), "saml": False, "oidc": True,
                         "public": False})
    rows = [r for r in rows if r["app"]]
    if not rows:
        return {"ok": False, "error": "apps required",
                "example": {"apps": [{"app": "gitea", "oidc": True}]}}
    people = int(len(_as_list(users)))
    plan = []
    for row in rows:
        plan.append({"app": row["app"],
                     "protocol": "SAML" if (row["saml"] and not row["oidc"]) else "OIDC",
                     "group_claim": "groups",
                     "mfa": "required for admins, optional for users",
                     "break_glass": "keep one local admin account offline"})
    return {"ok": True, "apps": len(plan), "users": people, "plan": plan,
            "policy": ["deny by default", "admin group is separate from user group",
                       "session lifetime 8h, idle 30m"],
            "verdict": "SSO plan ready"}


def rbac_check(roles: Any, requirements: Any) -> Dict[str, Any]:
    """Evaluate an RBAC/ABAC request: allow if a role grants it and nothing denies."""
    table = roles if isinstance(roles, dict) else {}
    req = requirements if isinstance(requirements, dict) else {}
    if not table or not req:
        return {"ok": False, "error": "roles and requirements required",
                "example": {"roles": {"admin": {"allow": ["read", "write"]},
                                      "viewer": {"allow": ["read"]}},
                            "requirements": {"role": "viewer", "actions": ["read", "write"]}}}
    role = rb.clean(req.get("role"), 60)
    actions = [rb.clean(a, 60) for a in _as_list(req.get("actions"))] or \
              [rb.clean(req.get("action"), 60)]
    actions = [a for a in actions if a]
    entry = table.get(role) or {}
    allow = set(rb.clean(a, 60) for a in _as_list(entry.get("allow")))
    deny = set(rb.clean(a, 60) for a in _as_list(entry.get("deny")))
    denied = [a for a in actions if a in deny]
    missing = [a for a in actions if a not in allow and a not in deny]
    granted = [a for a in actions if a in allow and a not in deny]
    return {"ok": True, "role": role or None, "requested": actions,
            "granted": granted, "denied": denied, "missing": missing,
            "allowed": not denied and not missing,
            "rule": "explicit deny wins; anything not granted is denied",
            "verdict": "allow" if not denied and not missing else "deny"}


def token_audit(tokens: Any) -> Dict[str, Any]:
    """Audit token metadata: lifetime, scopes, algorithm — never the token itself."""
    rows = []
    for item in _as_list(tokens):
        if not isinstance(item, dict):
            continue
        rows.append({"name": rb.clean(item.get("name") or item.get("id"), 60),
                     "ttl_hours": _num(item.get("ttl_hours") or item.get("ttl"), 0.0),
                     "scopes": [rb.clean(s, 40) for s in _as_list(item.get("scopes"))],
                     "algo": rb.clean(item.get("alg") or item.get("algo"), 20).upper(),
                     "audience": rb.clean(item.get("audience"), 80)})
    rows = [r for r in rows if r["name"]]
    if not rows:
        return {"ok": False, "error": "token metadata required (never the token value)",
                "example": {"tokens": [{"name": "ci", "ttl_hours": 720,
                                        "scopes": ["repo"], "alg": "HS256"}]}}
    issues = []
    for row in rows:
        if row["ttl_hours"] > 24 * 30:
            issues.append("%s: token lives longer than 30 days" % row["name"])
        if row["algo"] in ("HS256", "HS384", "HS512"):
            issues.append("%s: symmetric JWT — prefer RS256/ES256 for multi-service use" % row["name"])
        if row["algo"] == "NONE" or not row["algo"]:
            issues.append("%s: algorithm missing/unsafe" % row["name"])
        if any(s in ("admin", "*", "write:all") for s in row["scopes"]):
            issues.append("%s: over-scoped (%s)" % (row["name"], ", ".join(row["scopes"])))
        if not row["audience"]:
            issues.append("%s: no audience claim" % row["name"])
    return {"ok": True, "tokens": len(rows), "issues": issues[:40],
            "issue_count": len(issues),
            "policy": "≤24h for user tokens, ≤90d for CI, rotate on any leak",
            "verdict": "clean" if not issues else "%d issue(s)" % len(issues)}


# =========================================================================== #
# analytics (Plausible, Umami, PostHog, Matomo)
# =========================================================================== #
def event_plan(events: Any, goals: Any = ()) -> Dict[str, Any]:
    """Analytics event schema plan with a PII check and volume estimate."""
    rows = []
    for item in _as_list(events):
        if isinstance(item, dict):
            name = rb.clean(item.get("name"), 80)
            props = [rb.clean(p, 40) for p in _as_list(item.get("props"))]
            volume = _num(item.get("daily") or item.get("volume"), 0.0)
        else:
            name, props, volume = rb.clean(item, 80), [], 0.0
        if name:
            rows.append({"event": name, "props": props, "daily": volume})
    if not rows:
        return {"ok": False, "error": "events required",
                "example": {"events": [{"name": "signup", "props": ["plan"], "daily": 40}]}}
    pii_risk = [r["event"] for r in rows
                if any(p.lower() in ("email", "phone", "name", "address", "ip", "user_id")
                       for p in r["props"])]
    goals_list = [rb.clean(g, 60) for g in _as_list(goals) if rb.clean(g, 60)]
    total = sum(r["daily"] for r in rows)
    return {"ok": True, "events": len(rows), "daily_volume": round(total, 1),
            "plan": rows[:40], "pii_risk_events": pii_risk,
            "goals": goals_list or ["signup", "purchase", "activation"],
            "policy": "no raw emails/IPs in analytics; hash or drop them",
            "verdict": "plan ready" if not pii_risk else "remove PII properties first"}


def funnel_analysis(steps: Any) -> Dict[str, Any]:
    """Funnel conversion with drop-off per step (from counts, no tracking needed)."""
    rows = []
    for index, item in enumerate(_as_list(steps), 1):
        if isinstance(item, dict):
            rows.append({"step": index, "name": rb.clean(item.get("name"), 80),
                         "count": _num(item.get("count"), 0.0)})
        else:
            rows.append({"step": index, "name": rb.clean(item, 80), "count": 0.0})
    rows = [r for r in rows if r["name"]]
    if len(rows) < 2:
        return {"ok": False, "error": "at least two funnel steps required",
                "example": {"steps": [{"name": "visit", "count": 1000},
                                      {"name": "signup", "count": 120}]}}
    start = rows[0]["count"] or 1.0
    detail = []
    previous = None
    for row in rows:
        conv_total = row["count"] / start
        conv_step = (row["count"] / previous) if previous else 1.0
        detail.append({"step": row["step"], "name": row["name"], "count": row["count"],
                       "from_start": round(conv_total, 4),
                       "from_prev": round(conv_step, 4),
                       "dropoff": round(1 - conv_step, 4) if previous else 0.0})
        previous = row["count"] or 1.0
    worst = max(detail[1:], key=lambda d: d["dropoff"]) if len(detail) > 1 else detail[0]
    return {"ok": True, "steps": len(detail), "conversion": detail[-1]["from_start"],
            "detail": detail, "biggest_drop": worst["name"],
            "biggest_drop_pct": round(worst["dropoff"] * 100, 1),
            "verdict": "fix %s first (%.0f%% loss)" % (worst["name"], worst["dropoff"] * 100)}


def attribution_plan(channels: Any, model: str = "last") -> Dict[str, Any]:
    """Marketing attribution over a channel table (first/last/linear)."""
    rows = []
    for item in _as_list(channels):
        if isinstance(item, dict):
            rows.append({"channel": rb.clean(item.get("channel") or item.get("name"), 80),
                         "touchpoints": _num(item.get("touchpoints"), 1.0),
                         "conversions": _num(item.get("conversions"), 0.0),
                         "spend": _num(item.get("spend"), 0.0)})
    rows = [r for r in rows if r["channel"]]
    if not rows:
        return {"ok": False, "error": "channels required",
                "example": {"channels": [{"channel": "search", "touchpoints": 500,
                                          "conversions": 25, "spend": 300}]}}
    mode = rb.clean(model, 20).lower() or "last"
    total_touch = sum(r["touchpoints"] for r in rows) or 1.0
    out = []
    for row in rows:
        weight = {"first": 1.0 if row is rows[0] else 0.0,
                  "last": 1.0 if row is rows[-1] else 0.0,
                  "linear": row["touchpoints"] / total_touch}.get(mode, 1.0 if row is rows[-1] else 0.0)
        credits = sum(r["conversions"] for r in rows) * weight
        cpa = (row["spend"] / row["conversions"]) if row["conversions"] else None
        out.append({"channel": row["channel"], "credited_conversions": round(credits, 2),
                    "cpa": round(cpa, 2) if cpa is not None else None,
                    "conv_rate": round(row["conversions"] / max(1.0, row["touchpoints"]), 4)})
    return {"ok": True, "model": mode, "channels": len(out), "attribution": out,
            "advice": "compare first/last/linear before reallocating budget",
            "verdict": "attribution ready"}


# =========================================================================== #
# observability (Uptime Kuma, Healthchecks, Gatus, Homepage, Dashy, HA)
# =========================================================================== #
def check_plan(endpoints: Any) -> Dict[str, Any]:
    """Uptime-check plan: interval, timeout, retries, alert routing, cost."""
    rows = []
    for item in _as_list(endpoints):
        if isinstance(item, dict):
            rows.append({"target": rb.clean(item.get("url") or item.get("target"), 300),
                         "critical": bool(item.get("critical"))})
        else:
            rows.append({"target": rb.clean(item, 300), "critical": False})
    rows = [r for r in rows if r["target"]]
    if not rows:
        return {"ok": False, "error": "endpoints required",
                "example": {"endpoints": [{"url": "https://example.com/healthz", "critical": True}]}}
    plan = []
    per_day = 0.0
    for row in rows:
        interval = 30 if row["critical"] else 300
        probes = 1440 * 60 / interval
        per_day += probes
        plan.append({"target": row["target"], "interval_s": interval,
                     "timeout_s": 10, "retries": 2 if row["critical"] else 1,
                     "expect": "HTTP 200 within timeout, body contains 'ok'",
                     "alert": "page after 2 consecutive failures" if row["critical"]
                              else "notify after 3 failures"})
    return {"ok": True, "targets": len(plan), "plan": plan,
            "probes_per_day": int(per_day),
            "escalation": ["chat notification", "then page the owner", "then status page"],
            "verdict": "plan ready"}


def slo_plan(sli_target: float = 99.9, window_days: int = 30) -> Dict[str, Any]:
    """SLO math: error budget and the downtime it actually allows."""
    target = rb.clamp(float(sli_target or 99.9), 50.0, 100.0, 99.9)
    days = max(1, int(window_days or 30))
    budget_ratio = 1 - target / 100.0
    minutes = days * 24 * 60
    allowed = minutes * budget_ratio
    return {"ok": True, "sli_target_pct": target, "window_days": days,
            "error_budget_pct": round(budget_ratio * 100, 4),
            "allowed_downtime_minutes": round(allowed, 2),
            "allowed_downtime_hours": round(allowed / 60, 3),
            "burn_rate_alerts": {"fast": "2% budget in 1h -> page",
                                 "slow": "10% budget in 6h -> ticket"},
            "verdict": "%.1f minutes of downtime allowed in %d days" % (allowed, days)}


def status_page_plan(components: Any) -> Dict[str, Any]:
    """Status-page structure plus incident templates."""
    rows = [rb.clean(c if not isinstance(c, dict) else c.get("name"), 80)
            for c in _as_list(components)]
    rows = [r for r in rows if r]
    if not rows:
        return {"ok": False, "error": "components required",
                "example": {"components": ["api", "dashboard", "database"]}}
    return {"ok": True, "components": len(rows), "groups": {"core": rows[:3],
                                                            "extras": rows[3:]},
            "states": ["operational", "degraded", "partial outage", "major outage",
                       "maintenance"],
            "incident_template": {"title": "<impact> on <component>",
                                  "first_update": "we are investigating",
                                  "cadence": "update every 30 minutes",
                                  "resolution": "root cause + follow-up action"},
            "verdict": "status page plan ready"}


# =========================================================================== #
# backup + storage (Syncthing, Restic, Borg, Kopia, rclone, MinIO, Ceph, …)
# =========================================================================== #
def backup_plan(data_sets: Any) -> Dict[str, Any]:
    """3-2-1 backup plan with RPO/RTO math per data set."""
    rows = []
    for item in _as_list(data_sets):
        if isinstance(item, dict):
            rows.append({"name": rb.clean(item.get("name"), 80),
                         "size_gb": _num(item.get("size_gb"), 0.0),
                         "rpo_hours": _num(item.get("rpo_hours"), 24.0),
                         "critical": bool(item.get("critical"))})
        else:
            rows.append({"name": rb.clean(item, 80), "size_gb": 0.0, "rpo_hours": 24.0,
                         "critical": False})
    rows = [r for r in rows if r["name"]]
    if not rows:
        return {"ok": False, "error": "data_sets required",
                "example": {"data_sets": [{"name": "db", "size_gb": 12, "rpo_hours": 1}]}}
    plan = []
    total_gb = 0.0
    for row in rows:
        copies = 3 if row["critical"] else 2
        schedule_hours = max(1.0, min(row["rpo_hours"], 24.0))
        total_gb += row["size_gb"] * copies
        plan.append({"data_set": row["name"], "copies": copies,
                     "schedule": "every %dh" % int(schedule_hours),
                     "targets": (["local disk", "second machine/NAS", "offsite/cloud"]
                                 if copies == 3 else ["local disk", "offsite"]),
                     "verify": "restore one random file every week",
                     "encryption": "client-side (restic/borg/kopia) before upload"})
    return {"ok": True, "data_sets": len(plan), "plan": plan,
            "raw_storage_gb": round(total_gb, 2),
            "rule": "3 copies, 2 media, 1 offsite — encrypted and tested",
            "verdict": "plan ready"}


def retention_policy(policy: Any, daily_gb: float = 1.0) -> Dict[str, Any]:
    """GFS retention schedule and the storage it implies."""
    cfg = policy if isinstance(policy, dict) else {}
    daily = max(0, int(cfg.get("daily") or 7))
    weekly = max(0, int(cfg.get("weekly") or 4))
    monthly = max(0, int(cfg.get("monthly") or 12))
    yearly = max(0, int(cfg.get("yearly") or 2))
    size = max(0.001, _num(daily_gb, 1.0))
    total_snapshots = daily + weekly + monthly + yearly
    # weekly/monthly/yearly snapshots still hold full data in the worst case
    worst_gb = size * (daily + weekly) + size * 4 * monthly + size * 12 * yearly
    return {"ok": True, "schedule": {"daily": daily, "weekly": weekly,
                                     "monthly": monthly, "yearly": yearly},
            "snapshots": total_snapshots,
            "worst_case_gb": round(worst_gb, 1),
            "typical_gb_with_dedupe": round(worst_gb * 0.25, 1),
            "advice": "prune with the GFS policy, then `check --read-data-subset` monthly",
            "verdict": "%d snapshots, ~%.1f GB worst case" % (total_snapshots, worst_gb)}


def integrity_check(manifest: Any, contents: Any = None) -> Dict[str, Any]:
    """Verify a checksum manifest against provided content (real hashing)."""
    rows = []
    for item in _as_list(manifest):
        if isinstance(item, dict):
            rows.append({"path": rb.clean(item.get("path") or item.get("name"), 200),
                         "sha256": rb.clean(item.get("sha256") or item.get("hash"), 80).lower()})
        else:
            text = rb.clean(item, 300)
            parts = text.split()
            if len(parts) >= 2:
                rows.append({"sha256": parts[0].lower(), "path": parts[-1]})
    rows = [r for r in rows if r["path"] and r["sha256"]]
    if not rows:
        return {"ok": False, "error": "manifest entries required (sha256 + path)",
                "example": {"manifest": [{"path": "a.bin", "sha256": "<64 hex>"}]}}
    data = contents if isinstance(contents, dict) else {}
    verified, mismatched, missing = 0, [], []
    for row in rows:
        body = data.get(row["path"])
        if body is None:
            missing.append(row["path"])
            continue
        raw = body.encode("utf-8") if isinstance(body, str) else bytes(body)
        digest = hashlib.sha256(raw).hexdigest()
        if digest == row["sha256"]:
            verified += 1
        else:
            mismatched.append({"path": row["path"], "expected": row["sha256"][:12],
                               "actual": digest[:12]})
    return {"ok": True, "entries": len(rows), "verified": verified,
            "mismatched": mismatched, "not_provided": missing[:20],
            "verdict": ("all %d file(s) match" % verified) if not mismatched and not missing
                       else "%d mismatch(es), %d not checked" % (len(mismatched), len(missing))}


# =========================================================================== #
# DNS + proxy + tunnel (Pi-hole, AdGuard, Caddy, Traefik, NPM, cloudflared, frp)
# =========================================================================== #
def proxy_plan(routes: Any, tls: bool = True) -> Dict[str, Any]:
    """Reverse-proxy plan: host/path routing, TLS, headers, rate limits."""
    rows = []
    for item in _as_list(routes):
        if isinstance(item, dict):
            rows.append({"host": rb.clean(item.get("host"), 200),
                         "upstream": rb.clean(item.get("upstream") or item.get("to"), 200),
                         "path": rb.clean(item.get("path") or "/", 120),
                         "websocket": bool(item.get("websocket"))})
        else:
            rows.append({"host": rb.clean(item, 200), "upstream": "", "path": "/",
                         "websocket": False})
    rows = [r for r in rows if r["host"]]
    if not rows:
        return {"ok": False, "error": "routes required",
                "example": {"routes": [{"host": "app.example.com",
                                        "upstream": "http://127.0.0.1:3000"}]}}
    plan = []
    for row in rows:
        plan.append({"host": row["host"], "path": row["path"],
                     "upstream": row["upstream"] or "REPLACE_ME",
                     "tls": "auto (ACME)" if tls else "off",
                     "headers": {"X-Forwarded-For": "keep",
                                 "X-Forwarded-Proto": "https",
                                 "Strict-Transport-Security": "max-age=31536000"},
                     "rate_limit": "60 r/m per IP on auth paths",
                     "websocket": row["websocket"]})
    missing = [p["host"] for p in plan if p["upstream"] == "REPLACE_ME"]
    return {"ok": True, "routes": len(plan), "plan": plan,
            "missing_upstreams": missing,
            "order": "match the most specific host/path first",
            "verdict": "plan ready" if not missing else "fill the upstreams"}


def tunnel_plan(services: Any, provider: str = "cloudflared") -> Dict[str, Any]:
    """Expose a local service through a tunnel — with the exposure risk spelled out."""
    rows = []
    for item in _as_list(services):
        if isinstance(item, dict):
            rows.append({"name": rb.clean(item.get("name"), 80),
                         "local": rb.clean(item.get("local") or item.get("port"), 120),
                         "auth": bool(item.get("auth"))})
        else:
            rows.append({"name": rb.clean(item, 80), "local": rb.clean(item, 120), "auth": False})
    rows = [r for r in rows if r["name"] or r["local"]]
    if not rows:
        return {"ok": False, "error": "services required",
                "example": {"services": [{"name": "gitea", "local": "127.0.0.1:3000",
                                          "auth": True}]}}
    prov = rb.clean(provider, 40).lower() or "cloudflared"
    mode = {"cloudflared": "outbound-only tunnel, no open port",
            "frp": "client -> frps server you operate",
            "rathole": "lightweight frp alternative",
            "bore": "minimal TCP tunnel (no auth by default)",
            "localtunnel": "quick public URL (dev only)",
            "pangolin": "self-hosted tunnel + identity"}.get(prov, "custom tunnel")
    risks = []
    for row in rows:
        if not row["auth"]:
            risks.append("%s: no authentication in front of the tunnel" % row["name"])
        if not row["local"].startswith(("127.", "10.", "192.168.", "localhost")):
            risks.append("%s: tunnel points at a public-ish address" % row["name"])
    return {"ok": True, "provider": prov, "mode": mode, "services": len(rows),
            "plan": rows, "risks": risks,
            "rule": "put identity/SSO or at least basic auth in front of every tunnel",
            "verdict": "plan ready" if not risks else "fix %d exposure risk(s)" % len(risks)}


def tls_plan(domains: Any, min_version: str = "1.2") -> Dict[str, Any]:
    """TLS hardening plan: versions, ciphers, HSTS, OCSP, chain."""
    hosts = [rb.clean(d, 200) for d in _as_list(domains) if rb.clean(d, 200)]
    if not hosts:
        return {"ok": False, "error": "domains required",
                "example": {"domains": ["example.com"], "min_version": "1.2"}}
    floor = rb.clean(min_version, 10) or "1.2"
    return {"ok": True, "domains": len(hosts), "min_version": floor,
            "cipher_suites": ["TLS_AES_256_GCM_SHA384", "TLS_CHACHA20_POLY1305_SHA256",
                              "ECDHE-ECDSA-AES256-GCM-SHA384"],
            "always": ["HSTS max-age=63072000; includeSubDomains; preload",
                       "OCSP stapling", "full certificate chain (leaf + intermediate)",
                       "disable TLS 1.0/1.1 and renegotiation", "ALPN h2 + http/1.1"],
            "checks": ["test with an external TLS scanner after deploying",
                       "watch for expiring certificates 30 days ahead"],
            "verdict": "plan ready"}


__all__ = [
    "secret_plan", "crypto_plan", "cert_plan", "provenance_plan",
    "capture_plan", "throughput_plan", "path_analysis",
    "deploy_plan", "service_catalog", "rollback_plan",
    "sso_plan", "rbac_check", "token_audit",
    "event_plan", "funnel_analysis", "attribution_plan",
    "check_plan", "slo_plan", "status_page_plan",
    "backup_plan", "retention_policy", "integrity_check",
    "proxy_plan", "tunnel_plan", "tls_plan",
]