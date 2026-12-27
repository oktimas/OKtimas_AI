"""
OKTIMAS DEPLOY ENGINE v1.0 — PythonAnywhere / Railway free tier
================================================================
Blueprint #9: "deploy engine (PythonAnywhere/Railway free tier)".

Har project ke liye READY deployment package banao (pack):
  deploy/  Procfile, railway.json, requirements.txt, .env.example (VALUES
  STRIPPED — sirf naam), README-DEPLOY.md (dono ki step-by-step), zip.

Safety:
  - koi credential nahi hota — .env values kabhi copy nahi hote (names only)
  - pack sirf banata hay; ACTUAL deploy Hassan ke apne account/CLI se
    (railway CLI installed ho to 'deploy railway' automatic step deta hai)
Commands (router):
  deploy pack <project_dir> | deploy guide railway | deploy guide pythonanywhere
"""
import os
import re
import json
import zipfile


# --- silent-failure logging (auto-added) ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.silent")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(
        os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter(
        "%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _sf_log(file, lineno, exc):
    _sf_logger.warning("silent failure at %s:%s %s: %s",
                       file, lineno, type(exc).__name__, exc)


PROCFILE = """web: python {entry}
worker: python {entry}
"""

RAILWAY_JSON = {
    "$schema": "https://railway.app/railway.schema.json",
    "build": {"builder": "NIXPACKS"},
    "deploy": {
        "startCommand": "python {entry}",
        "restartPolicyType": "ON_FAILURE",
    },
}

README = """# 🚀 DEPLOY PACK — {name}

Ye package OKTIMAS Deploy Engine ne banaya (values/credentials NAHI
andar — sirf safely structure). 

## A) Railway (free tier)
1. railway.app par account (GitHub se login easy)
2. 'New Project → Deploy from GitHub feature' — requirements.txt + railway.json
   pehle se andar hain (NIXPACKS builder auto-detect)
3. Railway dashboard → Variables → .env.example ki keys manually add karo
   (values tum apne .env se lo — pack ne values STRIP kiye hain)

## B) PythonAnywhere (free tier)
1. pythonanywhere.com → Files → upload {name}_deploy.zip → unzip
2. Web tab → Add new web app → Manual configuration → Python 3.10
3. Source: /home/<user>/{name}; WSGI entry point deploy/{entry} follow karo
4. Tasks → scheduled job (agar always-on bot hai to console)
5. .env ke values Web → Environment variables mein add karo

## C) Local chain check
python -m py_compile {entry}  ← fail ho to pehle khud theek karo
"""


def _env_keys_only(project_dir):
    """.env ke KEY names (value STRIP) — secrets kabhi deploy pack na jayein."""
    keys = []
    p = os.path.join(project_dir, ".env")
    if os.path.exists(p):
        try:
            with open(p, "r", encoding="utf-8", errors="ignore") as f:
                for ln in f.read().splitlines():
                    ln = ln.strip()
                    if ln and not ln.startswith("#") and "=" in ln:
                        k = ln.split("=", 1)[0].strip()
                        if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", k):
                            keys.append(k)
        except Exception as e:
            _sf_log(__file__, 0, e)
    return sorted(set(keys))


def _detect_entry(project_dir):
    """Main entry file: main.py > app.py > OKTIMAS_Desktop.pyw > pehla py."""
    for cand in ("main.py", "app.py", "OKTIMAS_Desktop.pyw", "run.py"):
        if os.path.exists(os.path.join(project_dir, cand)):
            return cand
    pys = [f for f in os.listdir(project_dir)
           if f.endswith((".py", ".pyw")) and not f.startswith("_")]
    return pys[0] if pys else "main.py"


def _read_requirements(project_dir):
    p = os.path.join(project_dir, "requirements.txt")
    if os.path.exists(p):
        try:
            with open(p, "r", encoding="utf-8", errors="ignore") as f:
                return [ln.strip() for ln in f if ln.strip()
                        and not ln.startswith("#")]
        except Exception as e:
            _sf_log(__file__, 0, e)
    return []


def pack(project_dir):
    """Project → deploy/ package (files + zip). Summary text return."""
    pd = str(project_dir or "").strip().strip('"') or "."
    if not os.path.isabs(pd):
        pd = os.path.abspath(pd)
    if not os.path.isdir(pd):
        return f"❌ Project dir nahi mila: {pd}"
    name = os.path.basename(pd)
    entry = _detect_entry(pd)
    reqs = _read_requirements(pd)
    env_keys = _env_keys_only(pd)
    out = os.path.join(pd, "deploy")
    try:
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, "Procfile"), "w",
                  encoding="utf-8") as f:
            f.write(PROCFILE.format(entry=entry))
        with open(os.path.join(out, "railway.json"), "w",
                  encoding="utf-8") as f:
            f.write(json.dumps(RAILWAY_JSON, indent=1).replace(
                "python {entry}", f"python {entry}"))
        with open(os.path.join(out, ".env.example"), "w",
                  encoding="utf-8") as f:
            f.write("# sirf KEY NAMES — values khud .env se bharna\n" +
                    "\n".join(f"{k}=" for k in env_keys) + "\n")
        with open(os.path.join(out, "README-DEPLOY.md"), "w",
                  encoding="utf-8") as f:
            f.write(README.format(name=name, entry=entry))
        req_txt = "\n".join(reqs) + "\n" if reqs else ""
        with open(os.path.join(out, "requirements.txt"), "w",
                  encoding="utf-8") as f:
            f.write(req_txt or "# requirements nahi mile — manually bharо\n")
        zpath = os.path.join(pd, f"{name}_deploy.zip")
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            for fn in os.listdir(out):
                z.write(os.path.join(out, fn), fn)
        return (f"📦 DEPLOY PACK READY — deploy/\n"
                f"   entry      : {entry}\n"
                f"   requirements: {len(reqs)} pkgs\n"
                f"   .env keys  : {', '.join(env_keys[:8])}"
                f"{' …' if len(env_keys) > 8 else ''} (values STRIPPED ✅)\n"
                f"   zip        : {zpath}\n"
                f"   agla       : 'deploy guide railway' ya "
                f"'deploy guide pythonanywhere'")
    except Exception as e:
        _sf_log(__file__, 0, e)
        return f"❌ pack fail: {str(e)[:120]}"


GUIDES = {
    "railway": "🛤 RAILWAY (free tier) steps:\n  1. railway.app → GitHub login\n  2. New Project → Deploy from feature\n  3. Variables: .env keys\n  4. Deploy auto (NIXPACKS) — logs Live tab mein",
    "pythonanywhere": "🐍 PYTHONANYWHERE (free tier) steps:\n  1. Files → upload + unzip deploy zip\n  2. Web → Add web app → Manual → Py3.10\n  3. Source + WSGI set\n  4. Env vars add\n  5. Reload",
    "vercel": "▲ VERCEL steps: vercel CLI → 'vercel' project root me — Python NIXPACKS-ish; serverless ke liye api/ directory chahiye",
}


def deploy_info(target):
    t = str(target or "").strip().lower()
    if t in GUIDES:
        return GUIDES[t]
    return ("🚀 Deploy targets: " + ", ".join(sorted(GUIDES)) +
            "\n   'deploy guide railway' jaisa likho; pack pehle banو: "
            "'deploy pack <project_dir>'")


def deploy_service_info():
    return ("🚀 OKTIMAS DEPLOY ENGINE v1.0\n"
            "   deploy pack <dir>      — ready package + zip\n"
            "   deploy guide <target>  — railway/pythonanywhere/vercel steps\n"
            "   Safety: koi credential transfer nahi (values stripped)")


def deploy_command(text=""):
    t = str(text or "").strip()
    low = t.lower()
    if low.startswith("pack"):
        rest = t[4:].strip().strip('"')
        return pack(rest or ".")
    if low.startswith(("guide", "how")):
        rest = t.split(None, 1)[1] if len(t.split(None, 1)) > 1 else ""
        return deploy_info(rest)
    return deploy_service_info()


if __name__ == "__main__":
    print(deploy_service_info())
