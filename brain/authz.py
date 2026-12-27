"""Authorization policy for OKTIMAS tools (security skill).

Local-first: the desktop agent already runs under the OS user, so this module
adds *authorization* (who may do what) rather than a second login.  It is also
the piece a hosted deployment needs: principals, roles, workspace isolation,
and hashed API keys that are never stored in clear text.

    policy = Policy()
    policy.authorize(Principal("u1", ("editor",), "ws1"), "kb.write", "ws1")
        -> {"allowed": True, ...}
    key = issue_key("u1")            # shows the key ONCE
    verify_key(key["api_key"])       # no clear-text comparison

RBAC defaults (least privilege):
    viewer : read
    editor : read, write
    admin  : read, write, admin
Tiers 2/3 actions still require the approval flow in `brain.typed_tools`.
"""
from __future__ import annotations

import hashlib
import hmac
import os
import secrets
import time
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, Tuple

__all__ = ["Principal", "Policy", "authorize", "hash_key", "issue_key",
           "verify_key", "ROLE_ACTIONS", "tool_authz"]

ROLE_ACTIONS: Dict[str, Tuple[str, ...]] = {
    "viewer": ("read",),
    "editor": ("read", "write"),
    "admin": ("read", "write", "admin"),
}

# API keys are stored as PBKDF2 digests with a per-key salt (never clear text).
_KEY_STORE: Dict[str, Dict[str, Any]] = {}


@dataclass(frozen=True)
class Principal:
    user_id: str
    roles: Tuple[str, ...] = ("viewer",)
    workspace_id: str = "default"


@dataclass
class Policy:
    role_actions: Dict[str, Tuple[str, ...]] = field(
        default_factory=lambda: dict(ROLE_ACTIONS))

    def permissions(self, principal: Principal) -> Tuple[str, ...]:
        out = set()
        for role in principal.roles:
            out.update(self.role_actions.get(role, ()))
        return tuple(sorted(out))

    def authorize(self, principal: Principal, action: str, workspace_id: str,
                  resource_owner: str = "") -> Dict[str, Any]:
        action = str(action or "").strip().lower()
        if not principal.user_id:
            return {"allowed": False, "reason": "missing principal"}
        if workspace_id and principal.workspace_id != workspace_id:
            return {"allowed": False,
                    "reason": "workspace mismatch (%s != %s)"
                              % (principal.workspace_id, workspace_id)}
        if action.startswith("admin") and "admin" not in self.permissions(principal):
            return {"allowed": False, "reason": "admin role required"}
        base = action.split(".")[0]
        if base not in self.permissions(principal):
            return {"allowed": False,
                    "reason": "role lacks permission '%s'" % base,
                    "permissions": list(self.permissions(principal))}
        if resource_owner and resource_owner != principal.user_id and \
                "admin" not in self.permissions(principal):
            return {"allowed": False, "reason": "not the resource owner"}
        return {"allowed": True, "action": action,
                "permissions": list(self.permissions(principal))}


_POLICY = Policy()


def authorize(principal: Principal, action: str, workspace_id: str,
              resource_owner: str = "") -> Dict[str, Any]:
    return _POLICY.authorize(principal, action, workspace_id, resource_owner)


def hash_key(api_key: str, salt: str | None = None, iterations: int = 120_000) -> Dict[str, str]:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", api_key.encode("utf-8"),
                                 salt.encode("utf-8"), iterations)
    return {"salt": salt, "hash": digest.hex(), "iterations": str(iterations)}


def issue_key(user_id: str, roles: Iterable[str] = ("viewer",),
              workspace_id: str = "default") -> Dict[str, Any]:
    """Create an API key; the clear-text key is returned exactly once."""
    api_key = "okt_" + secrets.token_urlsafe(24)
    hashed = hash_key(api_key)
    _KEY_STORE[hashed["hash"]] = {
        "user_id": user_id, "roles": tuple(roles), "workspace_id": workspace_id,
        "salt": hashed["salt"], "iterations": hashed["iterations"],
        "created_at": int(time.time()), "revoked": False,
    }
    return {"ok": True, "user_id": user_id, "api_key": api_key,
            "note": "store this key in the OS vault; it is not shown again"}


def verify_key(api_key: str) -> Dict[str, Any]:
    if not api_key:
        return {"ok": False, "reason": "empty key"}
    for _stored_hash, record in list(_KEY_STORE.items()):
        if record.get("revoked"):
            continue
        candidate = hash_key(api_key, record["salt"], int(record["iterations"]))
        if hmac.compare_digest(candidate["hash"], _stored_hash):
            principal = Principal(record["user_id"], tuple(record["roles"]),
                                  record["workspace_id"])
            return {"ok": True, "principal": principal}
    return {"ok": False, "reason": "invalid or revoked key"}


def tool_authz(action: str = "check", user_id: str = "local", roles: str = "viewer",
               workspace_id: str = "default", op: str = "read",
               resource_owner: str = "", api_key: str = "") -> Dict[str, Any]:
    """Registry entry: check | issue | verify | roles."""
    act = str(action or "check").strip().lower()
    if act == "roles":
        return {"ok": True, "roles": {k: list(v) for k, v in ROLE_ACTIONS.items()}}
    if act == "check":
        principal = Principal(user_id or "local",
                              tuple(r.strip() for r in str(roles).split(",") if r.strip())
                              or ("viewer",), workspace_id or "default")
        return {"ok": True, **authorize(principal, op or "read",
                                        workspace_id or principal.workspace_id,
                                        resource_owner)}
    if act == "issue":
        return issue_key(user_id or "local",
                         tuple(r.strip() for r in str(roles).split(",") if r.strip())
                         or ("viewer",), workspace_id or "default")
    if act == "verify":
        result = verify_key(api_key)
        if not result.get("ok"):
            return {"ok": False, **result}
        p = result["principal"]
        return {"ok": True, "user_id": p.user_id, "roles": list(p.roles),
                "workspace_id": p.workspace_id}
    return {"ok": False, "error": "action: check | issue | verify | roles"}
