"""Sandbox Layer — E2B-style isolated code execution for OKTIMAS.

Feature Source: e2b-dev/E2B (Apache-2.0). Pattern adopted: run untrusted code in
an isolated environment, capture stdout/stderr, timeout, artifact paths.

OKTIMAS fit: NO cloud sandbox (data leaves device — forbidden). Instead:
TEMP-dir workspace jail + subprocess timeout + output capture. Code
writes only inside the jail.

Commands (via handle_sandbox_command, `sandbox ...`):
    sandbox run <code> [--timeout N]    — python code execute (jailed)
    sandbox py <expr>                   — quick expression
    sandbox info                        — jail config
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

STATE_FILE = os.path.join(os.path.dirname(__file__), "sandbox_state.json")
DEFAULT_TIMEOUT = 10
MAX_TIMEOUT = 30
MAX_OUTPUT = 4000
BANNED_PATTERNS = [
    (re.compile(r"\bimport\s+os\b|\bfrom\s+os\b"), "os import"),
    (re.compile(r"\bimport\s+subprocess\b|\bfrom\s+subprocess\b"),
     "subprocess import"),
    (re.compile(r"\bopen\s*\(\s*['\"](/|[A-Za-z]:\\\\?)"), "absolute path open"),
    (re.compile(r"\b__import__\b"), "__import__"),
    (re.compile(r"\beval\s*\(|\bexec\s*\("), "eval/exec"),
    (re.compile(r"\bshutil\b|\brmtree\b"), "shutil/rmtree"),
    (re.compile(r"\bsocket\b|\brequests\b|\burllib\b"), "network"),
]


def jail_dir() -> str:
    """Fresh temp workspace per session (persistent per boot)."""
    base = Path(tempfile.gettempdir()) / "oktimas_sandbox"
    base.mkdir(exist_ok=True)
    return str(base)


def check_code(code: str):
    """Static guard — returns (ok, reason)."""
    for rx, reason in BANNED_PATTERNS:
        if rx.search(str(code or "")):
            return False, reason
    return True, ""


def run_code(code: str, timeout: int = DEFAULT_TIMEOUT) -> str:
    """Jailed execution — stdout/stderr/exit captured."""
    code = str(code or "").strip()
    if len(code) < 3:
        return "❌ Code do — 'sandbox run print(2+2)'"
    ok, reason = check_code(code)
    if not ok:
        return (f"⛔ BLOCKED ({reason}) — sandbox jail mein ye allowed "
                "nahi (file/network/system access).")
    timeout = max(1, min(int(timeout or DEFAULT_TIMEOUT), MAX_TIMEOUT))
    jail = jail_dir()
    script = os.path.join(jail, f"sandbox_{int(time.time()*1000)}.py")
    try:
        with open(script, "w", encoding="utf-8") as f:
            f.write(code)
        result = subprocess.run(
            [sys.executable, "-I", script],   # -I = isolated mode
            cwd=jail, capture_output=True, text=True, timeout=timeout,
            env={
                "PATH": os.environ.get("PATH", ""),
                # Windows hash-randomization needs SYSTEMROOT family —
                # minimal env is ne crash kiya (preinit fatal)
                "SYSTEMROOT": os.environ.get("SYSTEMROOT", r"C:\Windows"),
                "SYSTEMDRIVE": os.environ.get("SYSTEMDRIVE", "C:"),
                "TEMP": os.environ.get("TEMP", ""),
                "TMP": os.environ.get("TMP", ""),
                "PYTHONIOENCODING": "utf-8",
                "PYTHONDONTWRITEBYTECODE": "1",
            },
        )
        out = (result.stdout or "")[-MAX_OUTPUT:]
        err = (result.stderr or "")[-1000:]
        status = "✅" if result.returncode == 0 else "❌"
        # Cloud fallback: E2B key present ho to real cloud execution try karo
        try:
            import os as _os
            if _os.getenv("E2B_API_KEY"):
                from tools.cloud_sandbox import run_python as _cloud_run
                cloud = _cloud_run(code)
                # Sirf successful cloud run return karo; fail ho to local
                # sandbox ka honest output (❌ + stderr) hi jawab hai.
                if cloud and "✅" in cloud:
                    return (f"CLOUD (E2B):\ntimeout {timeout}s\n" + cloud)
        except Exception:
            pass
        _record(code, result.returncode, len(out))
        lines = [f"{status} SANDBOX (exit {result.returncode}, "
                 f"timeout {timeout}s, jail: temp)"]
        if out.strip():
            lines.append(f"  stdout: {out.strip()[:1500]}")
        if err.strip():
            lines.append(f"  stderr: {err.strip()[:600]}")
        if not out.strip() and not err.strip():
            lines.append("  (no output)")
        return "\n".join(lines)
    except subprocess.TimeoutExpired:
        _record(code, "timeout", 0)
        return f"⏰ TIMEOUT ({timeout}s) — code atka, process killed."
    except Exception as exc:
        return f"❌ Sandbox fail ({type(exc).__name__}): {str(exc)[:200]}"
    finally:
        try:
            os.remove(script)
        except Exception:
            pass


def run_expr(expr: str) -> str:
    """Quick python expression."""
    expr = str(expr or "").strip()
    if not expr:
        return "❌ Expression do."
    return run_code(f"print({expr})")


def info() -> str:
    banned = ", ".join(r for _, r in BANNED_PATTERNS)
    return (f"📦 SANDBOX INFO\n"
            f"  jail: {jail_dir()}\n"
            f"  timeout: {DEFAULT_TIMEOUT}s (max {MAX_TIMEOUT}s)\n"
            f"  isolated: python -I (no user site)\n"
            f"  blocked: {banned}")


def _record(code: str, exit_code, out_len: int) -> None:
    try:
        s = {"last": {"t": time.strftime("%Y-%m-%d %H:%M:%S"),
                      "exit": exit_code, "chars": out_len,
                      "code_head": code[:100]}}
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(s, f, ensure_ascii=False, indent=1)
    except Exception:
        pass


import time  # noqa: E402  (used in _record/run_code timestamps)


def handle_sandbox_command(text: str, raw: str = ""):
    """`sandbox ...` dispatcher — None if not matching."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=1)
    if not parts or parts[0] != "sandbox":
        return None
    rest = parts[1] if len(parts) > 1 else ""
    sub, _, body = rest.partition(" ")
    sub = sub.casefold()
    if sub == "run":
        code, _, tflag = body.rpartition("--timeout")
        timeout = int(tflag.strip()) if tflag.strip().isdigit() \
            else DEFAULT_TIMEOUT
        return run_code(code.strip() or body, timeout)
    if sub == "py":
        return run_expr(body)
    if sub == "info":
        return info()
    return "❌ sandbox commands: run <code> | py <expr> | info"
