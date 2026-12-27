"""
OKTIMAS CLOUD SANDBOX v1.0 — Backend par har kaam
Insan apne laptop par click karta hai (200ms+). Oktimas cloud me
parallel sandboxes me code chalata hai — E2B pehle, Daytona fallback.
"""
import os
import time


# --- silent-failure logging (auto-added) ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.silent")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _sf_log(file, lineno, exc):
    _sf_logger.warning("silent failure at %s:%s %s: %s", file, lineno, type(exc).__name__, exc)


try:
    from dotenv import load_dotenv
    load_dotenv(override=True)
except ImportError:
    pass

_CACHE = {"e2b": None, "daytona": None}


def _env(name):
    return os.getenv(name, "").strip()


# ---------------- E2B ----------------
def _e2b_sandbox():
    if _CACHE["e2b"] is not None:
        return _CACHE["e2b"]
    key = _env("E2B_API_KEY")
    if not key:
        return None
    try:
        from e2b_code_interpreter import Sandbox
        # e2b SDK 2.x: constructor sirf attach ke liye — naya sandbox .create() se banta hai
        sbx = Sandbox.create(api_key=key, timeout=300)
        _CACHE["e2b"] = sbx
        return sbx
    except Exception as e:
        print(f"[Cloud] E2B sandbox fail: {str(e)[:80]}")
        _CACHE["e2b"] = False
        return None


def _run_e2b(code):
    sbx = _e2b_sandbox()
    if not sbx:
        return None
    try:
        t0 = time.time()
        exe = sbx.run_code(code, timeout=120)
        ms = int((time.time() - t0) * 1000)
        out = ""
        if exe.results:
            for r in exe.results:
                if getattr(r, "text", None):
                    out += r.text
                if getattr(r, "html", None):
                    out += f"\n[html output {len(r.html)} chars]"
        if exe.logs and exe.logs.stdout:
            out += "\n".join(exe.logs.stdout)
        err = ""
        if exe.logs and exe.logs.stderr:
            err = "\n".join(exe.logs.stderr)
        if exe.error:
            err += f"\n{exe.error.name}: {exe.error.value}"
        return {"engine": "E2B (cloud)", "ms": ms, "output": out.strip()[:4000],
                "error": err.strip()[:1500], "ok": not exe.error}
    except Exception as e:
        print(f"[Cloud] E2B exec fail: {str(e)[:80]}")
        _CACHE["e2b"] = False
        return None


# ---------------- Daytona ----------------
def _run_daytona(code):
    key = _env("DAYTONA_API_KEY")
    if not key:
        return None
    try:
        from daytona import Daytona, DaytonaConfig, CreateSandboxBaseParams
        daytona = Daytona(DaytonaConfig(api_key=key))
        t0 = time.time()
        sbx = daytona.create(CreateSandboxBaseParams(language="python"))
        try:
            resp = sbx.process.code_run(code, timeout=120)
            ms = int((time.time() - t0) * 1000)
            out = str(getattr(resp, "result", "") or "")[:4000]
            err = str(getattr(resp, "error", "") or "")[:1500]
            return {"engine": "Daytona (cloud)", "ms": ms, "output": out,
                    "error": err, "ok": not err}
        finally:
            try:
                daytona.delete(sbx)
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    except ImportError:
        print("[Cloud] daytona-api package nahi hai (pip install daytona-api)")
    except Exception as e:
        print(f"[Cloud] Daytona fail: {str(e)[:80]}")
    return None


# ---------------- Public API ----------------
def run_python(code, prefer_local_fallback=True):
    """Cloud sandbox me Python chalao — E2B, phir Daytona."""
    if not code or not code.strip():
        return "❌ Code khali hai"
    result = _run_e2b(code) or _run_daytona(code)
    if result:
        flag = "✅" if result["ok"] else "⚠️"
        return (f"{flag} {result['engine']} | {result['ms']}ms "
                f"(insan click ~250ms se kai guna parallel)\n"
                f"--- OUTPUT ---\n{result['output'] or '(khali)'}"
                + (f"\n--- ERROR ---\n{result['error']}" if result["error"] else ""))
    if prefer_local_fallback:
        try:
            t0 = time.time()
            namespace = {}
            import contextlib as _contextlib
            import io as _io

            _stdout = _io.StringIO()
            _stderr = _io.StringIO()
            with _contextlib.redirect_stdout(_stdout), _contextlib.redirect_stderr(_stderr):
                exec(code, namespace)  # noqa: S102 — sirf local fallback, Hassan ka apna PC
            ms = int((time.time() - t0) * 1000)
            out = _stdout.getvalue().strip()[:4000]
            err = _stderr.getvalue().strip()[:1500]
            # print() ka output caller ko wapas do — warna "✅" ke saath khali
            # jawab jata tha (2026-12-05 fix).
            return (f"✅ LOCAL fallback | {ms}ms\n"
                    f"(code cloud na chal saka, local exec ho gaya)\n"
                    f"--- OUTPUT ---\n{out or '(khali)'}"
                    + (f"\n--- STDERR ---\n{err}" if err else ""))
        except Exception as e:
            return f"❌ Cloud + local dono fail: {type(e).__name__}: {e}"
    return "❌ Koi cloud sandbox available nahi (E2B/Daytona keys check karo)"


def cloud_status():
    e2b = bool(_env("E2B_API_KEY"))
    day = bool(_env("DAYTONA_API_KEY"))
    sbx = _e2b_sandbox()
    lines = ["☁️ CLOUD SANDBOX STATUS:",
             f"  E2B: {'🟢 key hai' if e2b else '🔴 key nahi'}"
             + (" — sandbox LIVE" if sbx else (" — sandbox idle" if e2b else "")),
             f"  Daytona: {'🟢 key hai' if day else '🔴 key nahi'}",
             "  Speed: insan click ~250ms; cloud parallel tasks = kai guna tez"]
    return "\n".join(lines)


if __name__ == "__main__":
    print(cloud_status())
    print(run_python("print(2 + 2)\nprint('Oktimas cloud me!')"))
