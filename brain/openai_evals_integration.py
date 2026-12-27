"""OpenAI Evals integration for OKTIMAS.

The upstream project is https://github.com/openai/evals (OpenAI Evals 3.0.1.post1,
MIT for code). This module is an adapter; it does not copy upstream datasets.
Dataset-specific licenses remain separate and unverified datasets must not be used.

Upstream CLI (not ``evals run``) is ``oaieval COMPLETION_FN EVAL_NAME``.
The optional package can be installed with ``pip install evals==3.0.1.post1``;
this adapter remains importable without it and reports unavailable honestly.
"""

from __future__ import annotations

import importlib.metadata
import logging
import re
import shlex
import shutil
import subprocess
import sys
from typing import Any, Dict, List, Optional

_LOGGER = logging.getLogger("oktimas.openai_evals")
_UPSTREAM_VERSION = "3.0.1.post1"
_REPO = "https://github.com/openai/evals"
_LICENSE_URL = "https://github.com/openai/evals/blob/main/LICENSE.md"
_DUMMY_COMPLETIONS = {"dummy", "DummyCompletionFn"}
_SECRET_PATTERNS = (
    re.compile(r"(?i)(api[_-]?key|token|secret|password)\s*[=:]\s*\S+"),
    re.compile(r"\b(sk|gsk|xai|ghp|gho|ghu|glpat)-[A-Za-z0-9_\-]{8,}\b"),
    re.compile(r"\bAIza[A-Za-z0-9_\-]{20,}\b"),
)


def _module_available() -> bool:
    try:
        import evals  # noqa: F401
    except Exception:
        return False
    return True


_OPENAI_EVALS_AVAILABLE = _module_available()


def is_openai_evals_available() -> bool:
    """Return whether the optional upstream ``evals`` package is importable."""
    return _module_available()


def _redact(value: str) -> str:
    def replacement(match: re.Match[str]) -> str:
        if match.lastindex:
            return f"{match.group(1)}=<redacted>"
        return "<redacted>"

    for pattern in _SECRET_PATTERNS:
        value = pattern.sub(replacement, value)
    return value


def _version() -> Optional[str]:
    if not is_openai_evals_available():
        return None
    try:
        return importlib.metadata.version("evals")
    except importlib.metadata.PackageNotFoundError:
        return "unknown"


def openai_evals_get_info() -> Dict[str, Any]:
    """Return integration metadata for discovery/registry without side effects."""
    available = is_openai_evals_available()
    cli = shutil.which("oaieval")
    return {
        "name": "OpenAI Evals",
        "repo": _REPO,
        "upstream_version_pinned": _UPSTREAM_VERSION,
        "license": "MIT for upstream code; separate dataset licenses are not implied",
        "license_url": _LICENSE_URL,
        "available": available,
        "version": _version(),
        "cli": cli,
        "cli_module_fallback": f"{sys.executable} -m evals.cli.oaieval",
        "capabilities": [
            "is_openai_evals_available",
            "openai_evals_run",
            "openai_evals_get_info",
            "tool_openai_evals",
        ],
        "network": "No network for check/version; run requires allow_network=true for non-dummy completion",
        "attribution": "OpenAI Evals, MIT; preserve upstream LICENSE.md; no upstream datasets copied",
    }


def _command_prefix() -> List[str]:
    cli = shutil.which("oaieval")
    if cli:
        return [cli]
    return [sys.executable, "-m", "evals.cli.oaieval"]


def _parse_pairs(value: str) -> str:
    # Validate comma-separated key=value input without ever using a shell.
    if not value.strip():
        return ""
    pairs = value.split(",")
    for pair in pairs:
        if "=" not in pair:
            raise ValueError(f"Expected key=value, got {pair!r}")
        key, _ = pair.split("=", 1)
        if not key.strip():
            raise ValueError("Empty key in key=value pair")
    return value


def _run_upstream(
    eval_name: str,
    completion_fn: str = "dummy",
    *,
    registry_path: str = "",
    record_path: str = "",
    max_samples: Optional[int] = None,
    extra_eval_params: str = "",
    completion_args: str = "",
    dry_run: bool = False,
    allow_network: bool = False,
    timeout: int = 300,
) -> Dict[str, Any]:
    if not eval_name.strip():
        return {"ok": False, "error": "eval_name is required"}
    if not completion_fn.strip():
        return {"ok": False, "error": "completion_fn is required"}
    if not is_openai_evals_available():
        return {"ok": False, "error": "Optional upstream package 'evals' is not installed", "info": openai_evals_get_info()}
    if completion_fn not in _DUMMY_COMPLETIONS and not allow_network:
        return {"ok": False, "error": "Non-dummy completion can call external services; set allow_network=true after approval"}
    if max_samples is not None and max_samples < 0:
        return {"ok": False, "error": "max_samples must be >= 0"}

    try:
        _parse_pairs(extra_eval_params)
        _parse_pairs(completion_args)
        command = _command_prefix() + [completion_fn, eval_name]
        if registry_path.strip():
            command += ["--registry_path", registry_path]
        if record_path.strip():
            command += ["--record_path", record_path]
        if max_samples is not None:
            command += ["--max_samples", str(max_samples)]
        if extra_eval_params.strip():
            command += ["--extra_eval_params", extra_eval_params]
        if completion_args.strip():
            command += ["--completion_args", completion_args]
        if dry_run:
            command += ["--dry-run"]
        # Local-only recorder is default in upstream, but make it explicit and safe.
        command += ["--local-run"]
        if not allow_network:
            command += ["--no-cache"]
        timeout = max(1, min(int(timeout), 3600))
        result = subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False)
        return {
            "ok": result.returncode == 0,
            "returncode": result.returncode,
            "command": [_redact(shlex.quote(part)) for part in command],
            "stdout": _redact(result.stdout[-12000:]),
            "stderr": _redact(result.stderr[-12000:]),
            "eval_name": eval_name,
            "completion_fn": completion_fn,
            "network_allowed": allow_network,
        }
    except (ValueError, TypeError) as exc:
        return {"ok": False, "error": str(exc)}
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": f"OpenAI Evals timed out after {timeout}s", "eval_name": eval_name}
    except Exception as exc:  # tool boundary must never raise
        _LOGGER.error("OpenAI Evals run failed: %s", exc)
        return {"ok": False, "error": _redact(str(exc)), "eval_name": eval_name}


def openai_evals_run(
    eval_name: str,
    completion_fn: str = "dummy",
    *,
    registry_path: str = "",
    record_path: str = "",
    max_samples: Optional[int] = None,
    extra_eval_params: str = "",
    completion_args: str = "",
    dry_run: bool = False,
    allow_network: bool = False,
    timeout: int = 300,
) -> Optional[Dict[str, Any]]:
    """Run upstream OpenAI Evals safely.

    Returns ``None`` when unavailable for backwards compatibility. Prefer
    :func:`tool_openai_evals`, which returns a structured error instead.
    """
    if not is_openai_evals_available():
        return None
    return _run_upstream(
        eval_name,
        completion_fn,
        registry_path=registry_path,
        record_path=record_path,
        max_samples=max_samples,
        extra_eval_params=extra_eval_params,
        completion_args=completion_args,
        dry_run=dry_run,
        allow_network=allow_network,
        timeout=timeout,
    )


def tool_openai_evals(
    op: str = "check",
    eval_name: str = "",
    completion_fn: str = "dummy",
    registry_path: str = "",
    record_path: str = "",
    max_samples: Optional[int] = None,
    extra_eval_params: str = "",
    completion_args: str = "",
    dry_run: bool = False,
    allow_network: bool = False,
    timeout: int = 300,
) -> Dict[str, Any]:
    """OKTIMAS registry-safe OpenAI Evals bridge; never raises.

    ops: check | version | run. Non-dummy completion requires explicit
    allow_network=true. No shell is used and output secrets are redacted.
    """
    try:
        op = (op or "check").strip().lower()
        if op in {"check", "version"}:
            info = openai_evals_get_info()
            info["ok"] = True
            info["op"] = op
            return info
        if op != "run":
            return {"ok": False, "error": f"Unknown op {op!r}; use check|version|run"}
        return _run_upstream(
            eval_name,
            completion_fn,
            registry_path=registry_path,
            record_path=record_path,
            max_samples=max_samples,
            extra_eval_params=extra_eval_params,
            completion_args=completion_args,
            dry_run=dry_run,
            allow_network=allow_network,
            timeout=timeout,
        )
    except Exception as exc:  # registry boundary
        return {"ok": False, "error": _redact(str(exc))}


__all__ = [
    "is_openai_evals_available",
    "openai_evals_run",
    "openai_evals_get_info",
    "tool_openai_evals",
]
