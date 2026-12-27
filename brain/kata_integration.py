# -*- coding: utf-8 -*-
"""Kata — native issue-tracker integration for OKTIMAS.

Upstream : https://github.com/kenn-io/kata  (MIT, (c) 2026 Wes McKinney)
Version  : v0.28.0 (Windows amd64 binary from the official `kenn-kata` wheel)
License  : MIT — full notice in ``external/kata/LICENSE`` and
           ``docs/KATA_INTEGRATION.md``.

What OKTIMAS gets
-----------------
Kata is a local-first issue ledger for coding agents.  OKTIMAS binds this
repository to the kata project ``oktimas-tasks`` (``.kata.toml`` at repo root)
and drives the real ``kata`` CLI over its JSON envelope.  The ledger database
and daemon runtime live under ``data/kata_home`` (project-local, gitignored),
so the agent can create, list, claim, comment on and close real issues without
any hosted tracker or network access.

Ops (``kata_run(op=...)``)
--------------------------
Read  : ``version`` ``info`` ``list`` ``show`` ``search`` ``ready`` ``next``
Write : ``init`` ``create`` ``claim`` ``comment`` ``close`` (require
        ``approved=True`` — Tier 2 gate, same pattern as other OKTIMAS
        adapters; nothing is written without an explicit approval).

The public tool is ``kata`` (see ``tool_spec()``), registered in
``brain/tool_registry.py`` so the agent discovers and calls it automatically.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = "https://github.com/kenn-io/kata"
LICENSE = "MIT"
DEFAULT_PROJECT = "oktimas-tasks"

READ_OPS = ("version", "info", "list", "show", "search", "ready", "next")
WRITE_OPS = ("init", "create", "claim", "comment", "close")
OPS = READ_OPS + WRITE_OPS


# --------------------------------------------------------------------------
# environment / discovery
# --------------------------------------------------------------------------
def _bin() -> str:
    """Resolve the kata executable: env override -> vendored -> PATH."""
    env = os.environ.get("OKTIMAS_KATA_BIN", "").strip()
    candidates: List[str] = []
    if env:
        candidates.append(env)
    candidates.extend([
        str(ROOT / "external" / "kata" / "kata.exe"),
        str(ROOT / "external" / "kata" / "kata"),
    ])
    on_path = shutil.which("kata")
    if on_path:
        candidates.append(on_path)
    for cand in candidates:
        if cand and os.path.isfile(cand):
            return cand
    return ""


def _home() -> Path:
    return Path(os.environ.get("OKTIMAS_KATA_HOME") or (ROOT / "data" / "kata_home"))


def _runtime() -> Path:
    return Path(os.environ.get("OKTIMAS_KATA_RUNTIME") or (_home() / "run"))


def _workspace() -> Path:
    return Path(os.environ.get("OKTIMAS_KATA_WORKSPACE") or ROOT)


def _project() -> str:
    return os.environ.get("OKTIMAS_KATA_PROJECT") or DEFAULT_PROJECT


def is_available() -> bool:
    """True when the kata binary exists on disk."""
    return bool(_bin())


def _env() -> Dict[str, str]:
    env = os.environ.copy()
    env["KATA_HOME"] = str(_home())
    # The kata daemon puts its socket under $XDG_RUNTIME_DIR.  Keeping that
    # inside the project avoids sandboxed Temp dirs (measured 2026-12-25:
    # the daemon could not create C:\\...\\Temp\\kata-Ibm under the runner).
    env["XDG_RUNTIME_DIR"] = str(_runtime())
    env.setdefault("KATA_AUTHOR", "OKTIMAS Agent")
    return env


def _ensure_dirs() -> None:
    _home().mkdir(parents=True, exist_ok=True)
    _runtime().mkdir(parents=True, exist_ok=True)


def _run(args: List[str], *, project: bool = True, timeout: int = 90) -> Dict[str, Any]:
    """Run one kata CLI command and return its parsed JSON envelope."""
    binary = _bin()
    if not binary:
        return {
            "ok": False,
            "error": (
                "kata binary not found — expected external/kata/kata.exe "
                "(MIT, kenn-io/kata) or OKTIMAS_KATA_BIN / `kata` on PATH"
            ),
            "remediation": (
                "python -m pip download kenn-kata==0.28.0 --only-binary=:all: "
                "&& extract kata.exe into external/kata/"
            ),
        }
    try:
        _ensure_dirs()
        cmd = [binary]
        if project:
            cmd += ["--project", _project()]
        cmd += list(args) + ["--json"]
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            env=_env(),
            cwd=str(_workspace()),
        )
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "kata command timed out after %ss" % timeout}
    except OSError as exc:
        return {"ok": False, "error": "kata launch failed: %s" % exc}

    stdout = (proc.stdout or "").strip()
    stderr = (proc.stderr or "").strip()
    data: Any = None
    if stdout:
        try:
            data = json.loads(stdout)
        except ValueError:
            data = None
    err_data: Any = None
    if stderr.startswith("{"):
        try:
            err_data = json.loads(stderr)
        except ValueError:
            err_data = None
    ok = proc.returncode == 0
    result: Dict[str, Any] = {"ok": ok, "returncode": proc.returncode}
    if data is not None:
        result["data"] = data
    if not ok:
        error_msg = ""
        for payload in (data, err_data):
            if isinstance(payload, dict):
                err = payload.get("error")
                if isinstance(err, dict):
                    error_msg = str(err.get("message") or err)
                elif err:
                    error_msg = str(err)
            if error_msg:
                break
        result["error"] = error_msg or stderr or stdout or ("kata exit %s" % proc.returncode)
        if err_data is not None:
            result["error_data"] = err_data
    elif stderr:
        result["stderr"] = stderr
    return result


def _require_approval(op: str, approved: bool) -> Optional[Dict[str, Any]]:
    if not approved:
        return {
            "ok": False,
            "op": op,
            "error": (
                "explicit approved=true required for kata op '%s' (Tier 2 gate — "
                "local ledger write)"
            ) % op,
        }
    return None


# --------------------------------------------------------------------------
# ops
# --------------------------------------------------------------------------
def _version() -> Dict[str, Any]:
    res = _run(["version"], project=False)
    if not res.get("ok"):
        return res
    return {"ok": True, "version": res.get("data")}


def _init() -> Dict[str, Any]:
    binding = _workspace() / ".kata.toml"
    if binding.is_file():
        probe = _run(["list"])
        if probe.get("ok"):
            return {"ok": True, "already_initialized": True,
                    "binding": str(binding), "project": _project()}
    res = _run(["init", "--project", _project()], project=False)
    if res.get("ok"):
        res["already_initialized"] = False
        res["binding"] = str(binding)
    return res


def _list() -> Dict[str, Any]:
    res = _run(["list"])
    if not res.get("ok"):
        return res
    data = res.get("data") or {}
    return {
        "ok": True,
        "project": _project(),
        "count": len(data.get("issues") or []),
        "issues": data.get("issues") or [],
    }


def _show(ref: str) -> Dict[str, Any]:
    if not ref:
        return {"ok": False, "error": "ref is required (short id like 22k0 or project#22k0)"}
    return _run(["show", ref])


def _search(query: str) -> Dict[str, Any]:
    if not query:
        return {"ok": False, "error": "query is required"}
    return _run(["search", query])


def _create(title: str, body: str = "") -> Dict[str, Any]:
    if not title:
        return {"ok": False, "error": "title is required"}
    args = ["create", title]
    if body:
        args += ["--body", body]
    res = _run(args)
    if not res.get("ok"):
        return res
    issue = (res.get("data") or {}).get("issue") or {}
    return {
        "ok": True,
        "issue": {
            "short_id": issue.get("short_id"),
            "qualified_id": issue.get("qualified_id"),
            "title": issue.get("title"),
            "status": issue.get("status"),
            "created_at": issue.get("created_at"),
            "web_url": issue.get("web_url"),
        },
    }


def _claim(ref: str, ttl: str = "2h") -> Dict[str, Any]:
    if not ref:
        return {"ok": False, "error": "ref is required"}
    return _run(["claim", ref, "--ttl", ttl or "2h"])


def _comment(ref: str, body: str = "") -> Dict[str, Any]:
    if not ref:
        return {"ok": False, "error": "ref is required"}
    if not body:
        return {"ok": False, "error": "body is required"}
    return _run(["comment", ref, "--body", body])


def _close(ref: str, message: str = "", evidence: str = "") -> Dict[str, Any]:
    if not ref:
        return {"ok": False, "error": "ref is required"}
    if not message:
        return {"ok": False, "error": "message is required (what changed + how verified)"}
    args = ["close", ref, "--done", "--message", message]
    ev = (evidence or "").strip()
    if ev:
        # Accept a typed evidence value (test:<cmd>, commit:<sha>, ...) or a
        # bare test command, which kata wraps as test:<cmd>.
        if ":" not in ev.split(" ", 1)[0]:
            ev = "test:" + ev
        args += ["--evidence", ev]
    else:
        return {"ok": False, "error": (
            "evidence is required for kata close (e.g. 'test:<cmd>' or "
            "'commit:<sha>') — pass evidence='test:python -m unittest ...'"
        )}
    return _run(args)


def kata_run(
    op: str = "info",
    *,
    ref: str = "",
    title: str = "",
    body: str = "",
    query: str = "",
    message: str = "",
    evidence: str = "",
    ttl: str = "2h",
    approved: bool = False,
) -> Dict[str, Any]:
    """Dispatch one kata op.  Writes require ``approved=True``."""
    op = (op or "info").strip().lower()
    if op == "info":
        return {
            "ok": is_available(),
            "op": "info",
            "upstream": UPSTREAM,
            "license": LICENSE,
            "binary": _bin(),
            "project": _project(),
            "workspace": str(_workspace()),
            "home": str(_home()),
            "ops": list(OPS),
            "read_ops": list(READ_OPS),
            "write_ops": list(WRITE_OPS),
            "approval_required_for": list(WRITE_OPS),
        }
    if op in WRITE_OPS:
        gate = _require_approval(op, approved)
        if gate:
            return gate
    if op == "version":
        return _version()
    if op == "init":
        return _init()
    if op == "list":
        return _list()
    if op == "show":
        return _show(ref)
    if op == "search":
        return _search(query)
    if op == "ready":
        return _run(["ready"])
    if op == "next":
        return _run(["next"])
    if op == "create":
        return _create(title, body)
    if op == "claim":
        return _claim(ref, ttl)
    if op == "comment":
        return _comment(ref, body)
    if op == "close":
        return _close(ref, message, evidence)
    return {"ok": False, "error": "unknown kata op '%s' (allowed: %s)" % (op, ", ".join(OPS))}


# --------------------------------------------------------------------------
# registry tool
# --------------------------------------------------------------------------
def tool_kata(
    op: str = "info",
    ref: str = "",
    title: str = "",
    body: str = "",
    query: str = "",
    message: str = "",
    evidence: str = "",
    ttl: str = "2h",
    approved: bool = False,
) -> str:
    """Agent-facing tool: JSON string result."""
    try:
        return json.dumps(
            kata_run(op, ref=ref, title=title, body=body, query=query,
                     message=message, evidence=evidence, ttl=ttl,
                     approved=approved),
            ensure_ascii=False,
        )
    except Exception as exc:  # noqa: BLE001 — tool must never crash the agent
        return json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False)


def tool_spec() -> Dict[str, Any]:
    """Registry entry consumed by brain/tool_registry.py."""
    return {
        "func": tool_kata,
        "desc": (
            "Kata (MIT, kenn-io/kata) — local-first issue tracker for coding "
            "agents. Real kata v0.28.0 CLI over the project ledger "
            "'oktimas-tasks' (data/kata_home, no network). op: info | version | "
            "list | show (ref) | search (query) | ready | next | init (approved) | "
            "create (approved, title[, body]) | claim (approved, ref[, ttl]) | "
            "comment (approved, ref, body) | close (approved, ref, message, "
            "evidence like 'test:<cmd>'). "
            "Writes require approved=true (Tier 2)."
        ),
        "params": ["op", "ref", "title", "body", "query", "message", "evidence",
                   "ttl", "approved"],
    }


__all__ = [
    "ROOT", "UPSTREAM", "LICENSE", "OPS", "READ_OPS", "WRITE_OPS",
    "is_available", "kata_run", "tool_kata", "tool_spec",
]
