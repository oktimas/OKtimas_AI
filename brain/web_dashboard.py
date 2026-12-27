"""
OKTIMAS WEB DASHBOARD v2.0 — MULTI-PAGE COMMAND CENTER
==============================================================
Pages:
  💬 CHAT   — text + hands-free voice ("Hey Oktimas" wake word)
  🧠 MEMORY — lifetime memory search + knowledge graph stats
  🤖 AGENTS — backend agent tasks live status
  ⚙️ SYSTEM — engine snapshot incl. WorldScan packs (Wave-5)
Voice: wake word + continuous conversation + auto-speak (Web Speech API)
Commands (master_brain routing):
  dashboard start | dashboard status | dashboard stop | dashboard open
"""
import os
import json
import base64
import re
import threading
import time
import webbrowser
import secrets
from urllib.parse import urlsplit
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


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


_PORT = 8766
_MAX_BODY_BYTES = 8 * 1024 * 1024  # wallpaper uploads (4MB image -> ~5.4MB base64)
_server = None
_thread = None
_brain = None
_approval_lock = threading.Lock()
_pending_approval = None
_APPROVAL_TIMEOUT_SECONDS = 120
_question_lock = threading.Lock()
_pending_questions = {}
_QUESTION_TIMEOUT_SECONDS = 120


def _request_dashboard_approval(action, details, args):
    global _pending_approval
    request = {
        "id": secrets.token_urlsafe(24),
        "action": str(action)[:120],
        "details": str(details)[:500],
        "args": str(args)[:1000] if args else "",
        "event": threading.Event(),
        "approved": False,
    }
    with _approval_lock:
        if _pending_approval is not None:
            raise RuntimeError("Another dashboard approval is already pending")
        _pending_approval = request

    try:
        if not request["event"].wait(_APPROVAL_TIMEOUT_SECONDS):
            return False
        return request["approved"] is True
    finally:
        with _approval_lock:
            if _pending_approval is request:
                _pending_approval = None


def _api_pending_approval():
    with _approval_lock:
        if _pending_approval is None:
            return {"ok": True, "pending": None}
        return {
            "ok": True,
            "pending": {
                "id": _pending_approval["id"],
                "action": _pending_approval["action"],
                "details": _pending_approval["details"],
                "args": _pending_approval["args"],
            },
        }


def _resolve_dashboard_approval(request_id, approved):
    with _approval_lock:
        request = _pending_approval
        if request is None or not secrets.compare_digest(request["id"], request_id):
            return False
        request["approved"] = approved
        request["event"].set()
        return True


def _request_dashboard_question(question, options, session_id=None):
    from brain.ask_previews import sanitize_preview
    clean_options = []
    for option in options or []:
        if not isinstance(option, dict):
            continue
        item = {
            "label": str(option.get("label", ""))[:100],
            "description": str(option.get("description", ""))[:300],
        }
        preview = option.get("preview")
        if isinstance(preview, str) and preview.strip():
            safe = sanitize_preview(preview)
            if safe:
                item["preview"] = safe
        clean_options.append(item)
    request = {
        "id": secrets.token_urlsafe(24),
        "session_id": session_id,
        "question": question,
        "options": clean_options,
        "event": threading.Event(),
        "answer": None,
    }
    with _question_lock:
        _pending_questions[request["id"]] = request
    try:
        if not request["event"].wait(_QUESTION_TIMEOUT_SECONDS):
            return ""
        return request["answer"] or ""
    finally:
        with _question_lock:
            _pending_questions.pop(request["id"], None)


def _api_pending_questions(session_id):
    with _question_lock:
        return {
            "ok": True,
            "pending": [
                {
                    "id": request["id"],
                    "question": request["question"],
                    "options": request["options"],
                }
                for request in _pending_questions.values()
                if secrets.compare_digest(
                    request["session_id"] or "", session_id or ""
                )
            ],
        }


def _resolve_dashboard_question(
        request_id, option_index=None, session_id=None, answer=None):
    with _question_lock:
        request = _pending_questions.get(request_id)
        if (request is None
                or not secrets.compare_digest(
                    request["session_id"] or "", session_id or ""
                )):
            return False
        if answer is not None:
            if not isinstance(answer, str) or not answer.strip() or len(answer) > 1000:
                return False
            request["answer"] = answer.strip()
        elif (not isinstance(option_index, int)
              or isinstance(option_index, bool)
              or not 0 <= option_index < len(request["options"])):
            return False
        else:
            request["answer"] = request["options"][option_index]["label"]
        request["event"].set()
        return True


def _get_brain():
    """Lazy MasterBrain — pehli chat par banta hai (fast startup)"""
    global _brain
    if _brain is None:
        from brain.master_brain import MasterBrain
        from brain.memory_engine import memory_engine
        _brain = MasterBrain(memory_engine)
    return _brain


def _api_status():
    out = {"ok": True, "port": _PORT, "brain": "ready" if _brain else "lazy"}
    try:
        from brain.memory_engine import memory_engine
        out["memory"] = memory_engine.stats()
    except Exception as e:
        out["memory_error"] = str(e)[:120]
    try:
        from brain.backend_agent import run_backend_command
        out["backend"] = run_backend_command("backend status")[:800]
    except Exception as e:
        out["backend_error"] = str(e)[:120]
    try:
        from brain.stop_manager import stop_manager
        out["stopped"] = stop_manager.is_stopped()
    except Exception as _e:
        out["stopped"] = False
    return out


def _api_memory(q):
    from brain.memory_engine import memory_engine
    q = (q or "").strip()
    if not q:
        return {"ok": True, "results": [], "hint": "kuch likho — lifetime memory mein search hoga"}
    hits = memory_engine.recall(q, k=10, min_score=0.03)
    return {"ok": True, "results": [
        {"content": h["content"][:220], "score": h["score"], "mtype": h["mtype"],
         "pinned": bool(h["pinned"]), "ts": h["ts"][:16], "assoc": h.get("assoc", False)}
        for h in hits]}


def _api_tasks():
    try:
        from brain.backend_agent import run_backend_command
        return {"ok": True, "text": run_backend_command("backend status")}
    except Exception as e:
        return {"ok": False, "error": str(e)[:200]}


_WAVE5_CACHE = {"ts": 0.0, "data": None}
_WAVE5_CACHE_TTL = 5  # seconds — har 5s se zyada fresh nahi mangta


def _api_wave5():
    """WAVE-5 + Phase C + WorldScan packs snapshot — System page data.
    Sab engine apni state se, 5s cache ke sath (dashboard poll halka rahe)."""
    import time as _t
    now = _t.time()
    if _WAVE5_CACHE["data"] and now - _WAVE5_CACHE["ts"] < _WAVE5_CACHE_TTL:
        return _WAVE5_CACHE["data"]
    import os
    out = {"ok": True, "ts": _t.strftime("%H:%M:%S")}

    try:
        import psutil
        vm = psutil.virtual_memory()
        du = psutil.disk_usage("C:\\")
        bat = psutil.sensors_battery()
        out["health"] = {
            "ram": round(vm.percent), "disk_free": round(100 - du.percent),
            "cpu": round(psutil.cpu_percent(interval=0.2)),
            "battery": (round(bat.percent) if bat else None),
            "charging": (bool(bat.power_plugged) if bat else None)}
    except Exception as e:
        out["health_error"] = str(e)[:120]

    try:
        from tools.quantum_random import quantum_command
        out["quantum"] = str(quantum_command("status"))[:300]
    except Exception as e:
        out["quantum_error"] = str(e)[:120]

    try:
        from brain import proactive_engine as pe
        out["proactive"] = {
            "on": pe.STATE["running"], "interval": pe.STATE["interval"],
            "sweeps": pe.STATE["checks_done"], "events": len(pe.STATE["events"]),
            "monitors": len(pe._MONITORS),
            "last": [{"ts": e["ts"], "kind": e["kind"], "msg": e["message"][:90]}
                     for e in pe.STATE["events"][-3:][::-1]]}
    except Exception as e:
        out["proactive_error"] = str(e)[:120]

    try:
        import json as _json
        wp = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "wellbeing.json")
        if os.path.exists(wp):
            with open(wp, encoding="utf-8") as f:
                out["mood"] = _json.load(f)
        else:
            out["mood"] = None
    except Exception as e:
        out["mood_error"] = str(e)[:120]

    try:
        from brain.inner_monologue import get_mode
        out["monologue_mode"] = get_mode()
    except Exception as e:
        out["monologue_error"] = str(e)[:120]

    try:
        from brain.universal_llm import universal_llm
        scores = sorted(universal_llm._health.items(),
                        key=lambda kv: -kv[1].get("score", 1.0))[:4]
        out["llm"] = [{"p": p, "s": round(h.get("score", 1.0), 2),
                       "ok": h.get("success", 0), "f": h.get("fail", 0)}
                      for p, h in scores]
    except Exception as e:
        out["llm_error"] = str(e)[:120]

    try:  # WorldScan packs (62 items ka status, lightweight import probes)
        packs = {}
        try:
            from brain.tool_registry import TOOLS
            for p in ("freelance_kit", "agent_team", "study_tool",
                      "daily_life", "computer_use", "voice_a2a",
                      "safety_cert", "creative", "news_translate",
                      "enterprise", "domains", "ai_lab"):
                packs[p] = "registered" if p in TOOLS else "MISSING"
        except Exception:
            packs = {"registry": "unavailable"}
        try:
            from tools.safety_cert import PROBES
            packs["safety_probes"] = len(PROBES)
        except Exception:
            packs["safety_probes"] = 0
        out["worldscan"] = packs
    except Exception as e:
        out["worldscan_error"] = str(e)[:120]

    _WAVE5_CACHE.update(ts=now, data=out)
    return out


# ============================================================
# DASHBOARD v6 — personalize (wallpaper/logo/accent) + SIM + PWA
# ============================================================
_BRAIN_DIR = os.path.dirname(os.path.abspath(__file__))
_PCA_DIR = os.path.join(_BRAIN_DIR, "pca")
_UI_FILE = os.path.join(_PCA_DIR, "dashboard_ui.json")
_UI_IMG_DIR = os.path.join(_PCA_DIR, "ui")
_UI_LOCK = threading.Lock()
_UI_MAX_IMAGE_BYTES = 4 * 1024 * 1024
_UI_IMG_NAME_RE = re.compile(r"^[A-Za-z0-9_.-]{1,80}$")
_UI_DATA_RE = re.compile(r"^data:image/(png|jpeg|jpg|webp|gif);base64,(.+)$",
                         re.IGNORECASE | re.DOTALL)
_UI_MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
            ".webp": "image/webp", ".gif": "image/gif"}
_UI_KEYS = ("bg", "logo", "accent")


def _ui_load():
    try:
        with open(_UI_FILE, encoding="utf-8") as f:
            raw = json.load(f)
    except Exception as _e:
        raw = {}
    if not isinstance(raw, dict):
        raw = {}
    return {
        "ok": True,
        "bg": str(raw.get("bg", ""))[:2000],
        "logo": str(raw.get("logo", ""))[:2000],
        "accent": str(raw.get("accent", ""))[:7],
    }


def _ui_write(settings):
    os.makedirs(_PCA_DIR, exist_ok=True)
    tmp = _UI_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(settings, f, ensure_ascii=False, indent=1)
    os.replace(tmp, _UI_FILE)


def _ui_drop_image(value):
    """Purani uploaded image delete — sirf apni /ui-img/ dir ke andar."""
    if not (isinstance(value, str) and value.startswith("/ui-img/")):
        return
    name = value[len("/ui-img/"):]
    if not _UI_IMG_NAME_RE.match(name):
        return
    try:
        p = os.path.join(_UI_IMG_DIR, name)
        if os.path.isfile(p):
            os.remove(p)
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _ui_store_image(kind, data_url):
    m = _UI_DATA_RE.match(data_url or "")
    if not m:
        raise ValueError("image data URL chahiye (png/jpeg/webp/gif)")
    ext = "." + m.group(1).lower().replace("jpg", "jpeg")
    if ext == ".jpeg":
        ext = ".jpg"
    try:
        blob = base64.b64decode(m.group(2), validate=True)
    except Exception as _e:
        raise ValueError("image base64 kharab hai")
    if len(blob) < 32:
        raise ValueError("image khali/kharab hai")
    if len(blob) > _UI_MAX_IMAGE_BYTES:
        raise ValueError("image 4MB se badi hai")
    magic_ok = (
        (ext == ".png" and blob.startswith(b"\x89PNG\r\n\x1a\n"))
        or (ext == ".jpg" and blob.startswith(b"\xff\xd8\xff"))
        or (ext == ".gif" and blob[:6] in (b"GIF87a", b"GIF89a"))
        or (ext == ".webp" and blob[:4] == b"RIFF" and blob[8:12] == b"WEBP")
    )
    if not magic_ok:
        raise ValueError("file asli %s image nahi lagti" % ext.lstrip("."))
    os.makedirs(_UI_IMG_DIR, exist_ok=True)
    stamp = int(time.time() * 1000)
    name = "%s_%d%s" % (kind, stamp, ext)
    with open(os.path.join(_UI_IMG_DIR, name), "wb") as f:
        f.write(blob)
    return "/ui-img/" + name


def _ui_save_patch(patch):
    if not isinstance(patch, dict):
        raise ValueError("JSON body must be an object")
    known = [k for k in _UI_KEYS if k in patch]
    if not known:
        raise ValueError("kuch bhi set nahi kiya (bg/logo/accent)")
    with _UI_LOCK:
        settings = _ui_load()
        for kind in known:
            value = patch.get(kind)
            if not isinstance(value, str):
                raise ValueError("%s string hona chahiye" % kind)
            value = value.strip()
            if kind == "accent":
                if value and not re.match(r"^#[0-9a-fA-F]{6}$", value):
                    raise ValueError("accent #RRGGBB format me do")
                settings["accent"] = value
                continue
            if not value:
                _ui_drop_image(settings.get(kind, ""))
                settings[kind] = ""
                continue
            if value.startswith("data:"):
                new = _ui_store_image(kind, value)
                _ui_drop_image(settings.get(kind, ""))
                settings[kind] = new
                continue
            if value.startswith(("http://", "https://")):
                if len(value) > 2000:
                    raise ValueError("URL bohat lamba hai")
                _ui_drop_image(settings.get(kind, ""))
                settings[kind] = value
                continue
            raise ValueError("%s ke liye http(s) URL ya uploaded image do" % kind)
        _ui_write({"bg": settings["bg"], "logo": settings["logo"],
                   "accent": settings["accent"]})
    return _ui_load()


def _api_ui():
    return _ui_load()


def _ui_image_file(name):
    if not _UI_IMG_NAME_RE.match(name or ""):
        return None
    p = os.path.join(_UI_IMG_DIR, name)
    if not os.path.isfile(p):
        return None
    ext = os.path.splitext(name)[1].lower()
    ctype = _UI_MIME.get(ext)
    if not ctype:
        return None
    try:
        with open(p, "rb") as f:
            return f.read(), ctype
    except Exception as _e:
        return None


_CELL_CACHE = {"ts": 0.0, "data": None}
_CELL_CACHE_TTL = 60


def _api_cellular():
    """SIM / mobile-broadband live probe (netsh mbn). Modem na ho to honest hint."""
    now = time.time()
    if _CELL_CACHE["data"] is not None and now - _CELL_CACHE["ts"] < _CELL_CACHE_TTL:
        return _CELL_CACHE["data"]
    out = {"ok": True, "available": False, "state": "", "operator": "",
           "signal": "", "model": "", "rssi": "", "roaming": "",
           "raw": "", "hint": "", "ts": time.strftime("%H:%M:%S")}
    try:
        import subprocess
        r = subprocess.run(
            ["netsh", "mbn", "show", "interfaces"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=8,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        raw = ((r.stdout or "").strip() or (r.stderr or "").strip())[:2000]
        out["raw"] = raw
        low = raw.lower()
        if raw and "no mobile broadband" not in low and "not running" not in low:
            fields = {}
            for line in raw.splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    fields[k.strip().lower()] = v.strip()
            state = fields.get("state", "")
            operator = (fields.get("provider name", "")
                        or fields.get("operator", ""))
            signal = fields.get("signal", "")
            model = fields.get("model", "") or fields.get("description", "")
            rssi = fields.get("rssi / rscp", "") or fields.get("rssi", "")
            roaming = fields.get("roaming", "")
            if state or operator or signal:
                out.update({"available": True, "state": state,
                            "operator": operator, "signal": signal,
                            "model": model, "rssi": rssi, "roaming": roaming})
                if not operator and state.lower() == "not connected":
                    out["hint"] = ("Modem ready hai — SIM dalo aur data connect karo, "
                                   "phir operator + signal yahan live aayenge.")
                else:
                    out["hint"] = ("SIM/modem live — SMS + cellular data layer "
                                   "isi par chalega.")
    except Exception as e:
        out["raw"] = ("probe error: %s" % str(e)[:150])
    if not out["available"]:
        out["hint"] = ("SIM / mobile broadband modem detect nahi hua. Laptop me SIM dalne ke "
                       "baad ye panel khud live ho jayega — operator, signal aur state yahan aayegi.")
    _CELL_CACHE.update(ts=now, data=out)
    return out


def _manifest():
    return {
        "name": "OKTIMAS Command Center",
        "short_name": "OKTIMAS",
        "description": "OKTIMAS Master Brain — one body dashboard",
        "start_url": "/?app=1",
        "scope": "/",
        "display": "standalone",
        "orientation": "any",
        "background_color": "#0a0e1a",
        "theme_color": "#0a0e1a",
        "icons": [
            {"src": "/icon.svg", "sizes": "any", "type": "image/svg+xml",
             "purpose": "any"},
            {"src": "/icon.svg", "sizes": "512x512", "type": "image/svg+xml",
             "purpose": "maskable"},
        ],
    }


_ICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
<rect width="512" height="512" rx="112" fill="#0a0e1a"/>
<circle cx="256" cy="256" r="170" fill="none" stroke="#22d3ee" stroke-width="18"/>
<path d="M300 96 200 288h88l-76 160 176-224h-92z" fill="#22d3ee"/>
</svg>"""


# ============================================================
# HTML DASHBOARD (single-file, no assets)
# ============================================================
_HTML = r"""<!DOCTYPE html>
<html lang="ur">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#0a0e1a">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<link rel="manifest" href="/manifest.json">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%230a0e1a'/%3E%3Ctext x='32' y='44' font-size='34' text-anchor='middle'%3E%E2%9A%A1%3C/text%3E%3C/svg%3E">
<title>OKTIMAS Command Center</title>
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  :root {
    --bg:#050811; --panel:#0c1322; --panel2:#141f36; --line:#1d2d4d;
    --acc:#00f2fe; --acc2:#4facfe; --txt:#f8fafc; --dim:#94a3b8;
    --ok:#10b981; --err:#ef4444; --gold:#f59e0b;
    --brand-gradient: linear-gradient(135deg, #00f2fe 0%, #4facfe 100%);
    --card-glow: 0 8px 32px 0 rgba(0, 242, 254, 0.12);
  }
  body { font-family:'Segoe UI',system-ui,sans-serif; background:var(--bg); color:var(--txt);
         height:100vh; display:flex; overflow:hidden; }
  body::before { content:''; position:fixed; inset:0; pointer-events:none; z-index:0;
    background: radial-gradient(700px 350px at 15% 0%, rgba(34,211,238,.07), transparent),
                radial-gradient(700px 350px at 85% 100%, rgba(167,139,250,.07), transparent); }

  /* ===== SIDEBAR ===== */
  nav { position:relative; z-index:2; width:210px; background:rgba(17,24,39,.9);
    border-right:1px solid var(--line); backdrop-filter:blur(10px);
    display:flex; flex-direction:column; padding:18px 12px; }
  .brand { display:flex; align-items:center; gap:10px; padding:4px 8px 18px;
    border-bottom:1px solid var(--line); margin-bottom:14px; }
  .logo { width:38px; height:38px; border-radius:11px; display:grid; place-items:center;
    font-size:20px; background:linear-gradient(135deg,var(--acc),var(--acc2));
    box-shadow:0 0 16px rgba(34,211,238,.35); }
  .brand b { font-size:15px; letter-spacing:2px; display:block;
    background:linear-gradient(90deg,var(--acc),var(--acc2));
    -webkit-background-clip:text; background-clip:text; color:transparent; }
  .brand small { font-size:9px; color:var(--dim); letter-spacing:1px; }
  .navbtn { display:flex; align-items:center; gap:11px; padding:11px 13px; margin:3px 0;
    border-radius:11px; border:1px solid transparent; background:none; color:var(--dim);
    font-size:14px; cursor:pointer; transition:.15s; text-align:left; width:100%; }
  .navbtn:hover { background:var(--panel2); color:var(--txt); }
  .navbtn.active { background:linear-gradient(135deg, rgba(34,211,238,.14), rgba(167,139,250,.14));
    border-color:var(--line); color:var(--txt); }
  .navbtn .ico { font-size:17px; }
  .sidefoot { margin-top:auto; font-size:10px; color:var(--dim); padding:10px 8px;
    border-top:1px solid var(--line); line-height:1.7; }

  /* ===== MAIN ===== */
  main { position:relative; z-index:1; flex:1; display:flex; flex-direction:column; min-width:0; }
  header { display:flex; align-items:center; gap:14px; padding:12px 22px;
    background:rgba(17,24,39,.75); border-bottom:1px solid var(--line); backdrop-filter:blur(10px); }
  .ptitle { font-size:16px; font-weight:600; }
  .status { margin-left:auto; display:flex; align-items:center; gap:8px; font-size:12px; color:var(--dim); }
  .dot { width:9px; height:9px; border-radius:50%; background:var(--ok);
    box-shadow:0 0 8px var(--ok); animation:pulse 2s infinite; }
  @keyframes pulse { 50% { opacity:.5; } }
  .clock { font-size:12px; color:var(--dim); font-variant-numeric:tabular-nums; }

  .page { flex:1; display:none; flex-direction:column; min-height:0; }
  .page.active { display:flex; }

  /* ===== CHAT ===== */
  .chat-toolbar { display:flex; align-items:center; gap:8px; padding:10px 20px 0; }
  .chat-toolbar select { min-width:0; flex:1; max-width:680px; padding:9px 12px;
    border:1px solid var(--line); border-radius:10px; background:var(--panel2); color:var(--txt); }
  .chat-toolbar button { padding:9px 14px; border:1px solid var(--line); border-radius:10px;
    background:var(--panel2); color:var(--acc); cursor:pointer; }
  .chat-toolbar button:disabled, .chat-toolbar select:disabled { opacity:.5; cursor:wait; }
  #chat { overflow-y:auto; padding:24px; display:flex; flex-direction:column; gap:14px; scroll-behavior:smooth; }
  #pg-chat #chat { flex:1; min-height:0; }
  .msg { max-width:78%; padding:12px 16px; border-radius:16px; line-height:1.55;
    font-size:15px; white-space:pre-wrap; word-wrap:break-word; animation:pop .25s ease; }
  .approval-card { align-self:center; width:min(620px,95%); padding:16px;
    border:1px solid var(--gold); border-radius:14px; background:var(--panel); }
  .question-card { align-self:center; width:min(680px,95%); padding:18px;
    border:1px solid var(--acc); border-radius:16px; background:var(--panel); }
  .question-options { display:grid; grid-template-columns:repeat(auto-fit,minmax(210px,1fr));
    gap:10px; margin-top:14px; }
   .question-options textarea { grid-column:1/-1; min-width:0; width:100%; box-sizing:border-box;
    padding:10px; border:1px solid var(--line); border-radius:10px;
    background:var(--bg); color:var(--txt); resize:vertical; }
  .question-option { text-align:left; padding:12px; border:1px solid var(--line);
    border-radius:12px; background:var(--panel2); color:var(--txt); cursor:pointer; }
  .question-option:hover { border-color:var(--acc); }
  .question-option b,.question-option span { display:block; }
  .question-option span { color:var(--dim); font-size:12px; margin-top:5px; }
  .question-option:disabled { opacity:.55; cursor:default; }
  .question-options.with-previews { grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); }
  .question-option .question-preview { display:block; width:100%; height:150px; margin-top:8px;
    border:1px solid var(--line); border-radius:8px; background:#fff; pointer-events:none; }
  .approval-card pre { white-space:pre-wrap; overflow-wrap:anywhere; color:var(--dim);
    margin:8px 0 14px; font:12px/1.5 monospace; }
  .approval-card button { padding:8px 16px; margin-right:8px; border:0; border-radius:8px;
    cursor:pointer; color:#07111c; background:var(--ok); font-weight:600; }
  .approval-card button.deny { background:var(--err); }
  .approval-card button:disabled { opacity:.55; cursor:default; }
  @keyframes pop { from { opacity:0; transform:translateY(8px); } }
  .user { align-self:flex-end; background:linear-gradient(135deg,#0e7490,#6d28d9);
    border-bottom-right-radius:4px; }
  .bot { align-self:flex-start; background:var(--panel2); border:1px solid var(--line);
    border-bottom-left-radius:4px; }
  .who { font-size:10px; color:var(--dim); margin-bottom:5px; letter-spacing:1px; }
  .typing { align-self:flex-start; color:var(--dim); font-size:13px; padding:8px 14px;
    background:var(--panel2); border-radius:14px; display:none; }
  .chips { display:flex; gap:8px; padding:8px 22px; flex-wrap:wrap; }
  .chip { font-size:12px; color:var(--acc); background:rgba(34,211,238,.08);
    border:1px solid var(--line); padding:6px 13px; border-radius:20px; cursor:pointer; transition:.15s; }
  .chip:hover { background:rgba(34,211,238,.18); }
  .quick-actions { display:flex; flex-wrap:wrap; gap:8px; align-items:center; padding:0 22px 8px; }
  #quickActions { display:flex; flex-wrap:wrap; gap:8px; }
  #quickActionEditor { display:flex; flex-wrap:wrap; gap:8px; width:100%; }
  #quickActionEditor[hidden] { display:none; }
  #quickActionEditor input { min-width:180px; padding:8px 10px; border-radius:10px;
    border:1px solid var(--line); background:var(--bg); color:var(--txt); }
  .quick-action { display:inline-flex; align-items:center; border:1px solid var(--line);
    border-radius:18px; overflow:hidden; background:var(--panel2); }
  .quick-action button { border:0; padding:6px 10px; color:var(--txt); background:transparent; cursor:pointer; }
  .quick-action button:hover { color:var(--acc); background:rgba(34,211,238,.12); }
  .quick-action .quick-remove { color:var(--dim); border-left:1px solid var(--line); }
  .quick-actions-status { width:100%; color:var(--dim); font-size:11px; }

  footer { padding:12px 20px 16px; background:rgba(17,24,39,.85);
    border-top:1px solid var(--line); backdrop-filter:blur(10px); }
  .row { display:flex; align-items:center; gap:12px; max-width:900px; margin:0 auto; }
  #inp { flex:1; padding:14px 18px; border-radius:26px; border:1px solid var(--line);
    background:var(--panel2); color:var(--txt); font-size:15px; outline:none; transition:.2s; }
  #inp:focus { border-color:var(--acc); box-shadow:0 0 12px rgba(34,211,238,.2); }
  .btn { border:none; cursor:pointer; border-radius:50%; display:grid; place-items:center;
    transition:transform .15s; }
  .btn:hover { transform:scale(1.08); }
  #send { width:48px; height:48px; font-size:19px;
    background:linear-gradient(135deg,var(--acc),var(--acc2)); color:#0a0e1a; }

  /* ===== VOICE RING ===== */
  .voice-wrap { position:relative; width:64px; height:64px; display:grid; place-items:center; }
  #mic { width:56px; height:56px; font-size:23px; position:relative; z-index:2;
    background:var(--panel2); color:var(--acc); border:2px solid var(--acc); }
  #mic.listening { background:var(--err); border-color:var(--err); color:#fff; }
  .ring { position:absolute; inset:0; border-radius:50%; border:2px solid var(--acc);
    opacity:0; pointer-events:none; }
  .voice-wrap.listening .ring { animation:ring 1.6s ease-out infinite; }
  .voice-wrap.listening .ring:nth-child(2) { animation-delay:.5s; }
  .voice-wrap.listening .ring:nth-child(3) { animation-delay:1s; }
  @keyframes ring { 0% { transform:scale(1); opacity:.8; } 100% { transform:scale(1.9); opacity:0; } }

  #spk, #wake { width:44px; height:44px; font-size:18px; background:var(--panel2);
    color:var(--dim); border:1px solid var(--line); }
  #spk.on { color:var(--acc); border-color:var(--acc); box-shadow:0 0 10px rgba(34,211,238,.3); }
  #wake.on { color:var(--gold); border-color:var(--gold); box-shadow:0 0 10px rgba(251,191,36,.35);
    animation:pulse 2s infinite; }
  .hint { text-align:center; font-size:11px; color:var(--dim); margin-top:8px; }

  /* ===== MEMORY / AGENTS PAGES ===== */
  .pane { flex:1; overflow-y:auto; padding:24px; }
  .card { background:var(--panel2); border:1px solid var(--line); border-radius:14px;
    padding:18px; margin-bottom:16px; }
  .card h3 { font-size:13px; color:var(--acc); margin-bottom:12px; letter-spacing:1px; }
  .searchrow { display:flex; gap:10px; margin-bottom:14px; }
  .searchrow input { flex:1; padding:12px 16px; border-radius:12px; border:1px solid var(--line);
    background:var(--bg); color:var(--txt); font-size:14px; outline:none; }
  .searchrow input:focus { border-color:var(--acc); }
  .searchrow button { padding:12px 22px; border:none; border-radius:12px; cursor:pointer;
    background:linear-gradient(135deg,var(--acc),var(--acc2)); color:#0a0e1a; font-weight:600; }
  .mem { padding:12px 14px; border:1px solid var(--line); border-radius:11px; margin-bottom:9px;
    font-size:14px; line-height:1.5; }
  .mem .meta { font-size:11px; color:var(--dim); margin-top:6px; display:flex; gap:12px; flex-wrap:wrap; }
  .tag { padding:1px 8px; border-radius:10px; background:rgba(251,191,36,.12);
    color:var(--gold); font-size:10px; }
  .tag.assoc { background:rgba(167,139,250,.12); color:var(--acc2); }
  pre.txt { white-space:pre-wrap; font-size:13px; line-height:1.6; color:var(--txt);
    font-family:'Consolas',monospace; }
  .statgrid { display:grid; grid-template-columns:repeat(auto-fit,minmax(130px,1fr)); gap:12px; }
  .stat { background:var(--bg); border:1px solid var(--line); border-radius:11px;
    padding:14px; text-align:center; }
  .stat b { font-size:22px; display:block; color:var(--acc); }
  .stat span { font-size:11px; color:var(--dim); }
  ::-webkit-scrollbar { width:8px; } ::-webkit-scrollbar-thumb { background:var(--line); border-radius:4px; }
  .pbtn { font-size:12px; color:var(--acc); background:rgba(34,211,238,.08);
    border:1px solid var(--line); padding:6px 13px; border-radius:20px; cursor:pointer; transition:.15s; }
  .pbtn:hover { background:rgba(34,211,238,.18); }
  .pbtn.red { color:var(--err); background:rgba(248,113,113,.1);
    border-color:rgba(248,113,113,.4); }
  .pbtn.red:hover { background:rgba(248,113,113,.22); }
  @media(max-width:640px){ nav{width:62px} .navbtn span,.brand b,.brand small{display:none} }

  /* ===== CUSTOM WALLPAPER / LOGO (v6 — Hasssan ki apni image) ===== */
  body.has-bg { background-size:cover; background-position:center; background-attachment:fixed; }
  body.has-bg::after { content:''; position:fixed; inset:0; z-index:0; pointer-events:none;
    background:linear-gradient(180deg, rgba(5,8,14,.78), rgba(5,8,14,.62)); }
  body.has-bg nav { background:rgba(9,13,24,.72); }
  body.has-bg header, body.has-bg footer { background:rgba(9,13,24,.72); }
  .logo img { width:100%; height:100%; object-fit:cover; border-radius:11px; display:block; }
  .fsbtn { margin-left:8px; font-size:14px; color:var(--dim); background:var(--panel2);
    border:1px solid var(--line); border-radius:9px; padding:5px 10px; cursor:pointer; }
  .fsbtn:hover { color:var(--acc); border-color:var(--acc); }
  .uifield { display:flex; gap:10px; flex-wrap:wrap; align-items:center; margin-top:10px; }
  .uifield input[type=text] { flex:1; min-width:220px; padding:11px 14px; border-radius:11px;
    border:1px solid var(--line); background:var(--bg); color:var(--txt); outline:none; }
  .uifield input[type=file] { flex:1; min-width:220px; color:var(--dim); font-size:12px;
    padding:9px; border:1px dashed var(--line); border-radius:11px; background:var(--bg); }
  .swatch { width:34px; height:34px; border-radius:50%; border:2px solid var(--line); cursor:pointer; }

  /* ===== COMMAND CENTER v7 — GLASSMORPHIC CYBERPUNK POLISH ===== */
  nav { background:rgba(10,16,30,.86); backdrop-filter:blur(16px); border-right:1px solid rgba(0,242,254,.14); }
  header { background:rgba(10,16,30,.82); backdrop-filter:blur(16px); border-bottom:1px solid rgba(0,242,254,.14); }
  footer { background:rgba(10,16,30,.88); backdrop-filter:blur(16px); border-top:1px solid rgba(0,242,254,.14); }
  .navbtn.active { background:linear-gradient(135deg, rgba(0,242,254,.16), rgba(79,172,254,.14));
    border-color:rgba(0,242,254,.38); box-shadow:0 0 14px rgba(0,242,254,.12); }
  .card { background:rgba(16,26,46,.82); backdrop-filter:blur(12px);
    border:1px solid rgba(29,45,77,.9); transition:border-color .2s, box-shadow .2s; }
  .card:hover { border-color:rgba(0,242,254,.3); box-shadow:var(--card-glow); }
  .stat { background:rgba(7,12,24,.78); border:1px solid rgba(29,45,77,.95); transition:border-color .2s; }
  .stat:hover { border-color:rgba(0,242,254,.35); }
  .kpi-bar { display:flex; align-items:center; gap:8px; flex-wrap:wrap; }
  .kpi-pill { font-size:11px; font-weight:600; padding:4px 10px; border-radius:999px;
    border:1px solid rgba(0,242,254,.28); background:rgba(0,242,254,.08); color:var(--acc);
    letter-spacing:.4px; white-space:nowrap; }
  .kpi-pill.ok { border-color:rgba(16,185,129,.35); background:rgba(16,185,129,.1); color:var(--ok); }
  .kpi-pill.warn { border-color:rgba(245,158,11,.4); background:rgba(245,158,11,.1); color:var(--gold); }
  .kpi-pill.err { border-color:rgba(239,68,68,.45); background:rgba(239,68,68,.12); color:var(--err); }
  .launcher-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:10px; }
  .launcher-btn { text-align:left; padding:12px 14px; border-radius:12px; border:1px solid var(--line);
    background:rgba(7,12,24,.82); color:var(--txt); cursor:pointer; transition:.18s; }
  .launcher-btn:hover { border-color:var(--acc); transform:translateY(-1px);
    box-shadow:0 6px 18px rgba(0,242,254,.14); }
  .launcher-btn b { display:block; font-size:13px; color:var(--acc); margin-bottom:4px; }
  .launcher-btn span { display:block; font-size:11px; color:var(--dim); line-height:1.4; }
  .tool-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:10px;
    max-height:420px; overflow-y:auto; padding-right:4px; }
  .tool-item { background:rgba(7,12,24,.78); border:1px solid var(--line); border-radius:11px;
    padding:11px 13px; font-size:12px; }
  .tool-item-head { display:flex; align-items:center; justify-content:space-between; gap:8px; margin-bottom:5px; }
  .tool-item-head b { color:var(--acc); font-family:'Consolas',monospace; font-size:12.5px; }
  .tool-cat { font-size:10px; padding:2px 7px; border-radius:999px; background:rgba(79,172,254,.14); color:var(--acc2); }
  .tool-params { font-size:10px; color:var(--gold); margin-top:6px; font-family:'Consolas',monospace; }
  .empire-split { display:grid; grid-template-columns:repeat(auto-fit,minmax(320px,1fr)); gap:16px; }
  .copy-btn { margin-left:8px; font-size:10px; padding:1px 6px; border-radius:6px;
    border:1px solid var(--line); background:transparent; color:var(--dim); cursor:pointer; }
  .copy-btn:hover { color:var(--acc); border-color:var(--acc); }
  @media(max-width:780px){ .kpi-bar{display:none} }
</style>
</head>
<body>

<nav>
  <div class="brand"><div class="logo" id="logo">🧠</div><div><b>OKTIMAS</b><small>EMPIRE COMMAND CENTER</small></div></div>
  <button class="navbtn active" data-p="pg-chat"><span class="ico">💬</span><span>Chat</span></button>
  <button class="navbtn" data-p="pg-empire"><span class="ico">🏛️</span><span>Empire</span></button>
  <button class="navbtn" data-p="pg-mem"><span class="ico">🧠</span><span>Memory</span></button>
  <button class="navbtn" data-p="pg-memdb"><span class="ico">🗄️</span><span>Mem DB</span></button>
  <button class="navbtn" data-p="pg-agents"><span class="ico">🤖</span><span>Agents</span></button>
  <button class="navbtn" data-p="pg-sys"><span class="ico">🛡️</span><span>System</span></button>
  <button class="navbtn" data-p="pg-live"><span class="ico">📡</span><span>Live</span></button>
  <button class="navbtn" data-p="pg-ctl"><span class="ico">🎛️</span><span>Control</span></button>
  <button class="navbtn" data-p="pg-ui"><span class="ico">🎨</span><span>Personalize</span></button>
  <div class="sidefoot">OKTIMAS v12.0<br>Command Center v7.0<br>L5 Autonomous Hub</div>
</nav>

<main>
  <header>
    <div class="ptitle" id="ptitle">💬 Chat</div>
    <div class="kpi-bar">
      <span class="kpi-pill ok" id="kpi-auto" title="Autonomy status">⚡ L5 AUTONOMOUS</span>
      <span class="kpi-pill" id="kpi-llm" title="Active LLM providers">🔑 LLMs: …</span>
      <span class="kpi-pill" id="kpi-tools" title="Registered tools">🛠️ Tools: …</span>
    </div>
    <div class="clock" id="clock"></div>
    <button class="fsbtn" onclick="toggleFS()" title="Poori screen (F11)">⛶</button>
    <div class="status"><div class="dot" id="dot"></div><span id="st">Online</span></div>
  </header>

  <!-- ============ CHAT PAGE ============ -->
  <section class="page active" id="pg-chat">
    <div class="chat-toolbar">
      <select id="chatSessions" aria-label="Chat history"><option>Loading chats…</option></select>
      <button id="newChat" type="button">+ New chat</button>
    </div>
    <div id="chat">
      <div class="msg bot"><div class="who">OKTIMAS</div>Assalam-o-Alaikum Hassan Bhai! 🎤 Mic dabao ya 👂 hands-free ON karo — phir bolo "Hey Oktimas…". Main sun raha hoon.</div>
    </div>
    <div class="typing" id="typing">Soch raha hoon…</div>
    <div class="chips">
      <span class="chip" data-c="memory stats">🧠 Memory stats</span>
      <span class="chip" data-c="memory digest">📋 Memory digest</span>
      <span class="chip" data-c="backend status">🤖 Backend status</span>
      <span class="chip" data-c="system health">💻 System health</span>
      <span class="chip" data-c="daily briefing">🌅 Briefing</span>
      <span class="chip" data-c="quantum status">⚛️ Quantum</span>
      <span class="chip" data-c="llm health">🌐 LLM health</span>
      <span class="chip" data-c="stop status">🛑 Stop status</span>
      <span class="chip" data-c="coding list">💻 Coding projects</span>
      <span class="chip" data-c="dashboard status">🌐 Dashboard</span>
      <span class="chip" data-c="software_company Build an AI SaaS landing page">🚀 Software Co.</span>
      <span class="chip" data-c="rag_query OKTIMAS architecture">🔍 RAG Query</span>
    </div>
    <div class="quick-actions">
      <button class="pbtn" id="addQuickAction" type="button">＋ Save quick action</button>
      <div id="quickActionEditor" hidden>
        <input id="quickActionLabel" type="text" maxlength="40" placeholder="Action name">
        <input id="quickActionCommand" type="text" maxlength="300" placeholder="Oktimas command">
        <button class="pbtn" id="saveQuickAction" type="button">Save</button>
        <button class="pbtn" id="cancelQuickAction" type="button">Cancel</button>
      </div>
      <span class="quick-actions-status" id="quickActionsStatus" aria-live="polite">
        Saved on this local dashboard; don't include passwords/secrets. Normal Oktimas approvals still apply.
      </span>
      <div id="quickActions"></div>
    </div>
    <footer>
      <div class="row">
        <input id="inp" placeholder="OKtimas se kuch bhi poochein… (Enter = bhejo)" autocomplete="off">
        <div class="voice-wrap" id="vwrap">
          <div class="ring"></div><div class="ring"></div><div class="ring"></div>
          <button class="btn" id="mic" title="Bolo — voice se baat karo">🎤</button>
        </div>
        <button class="btn" id="spk" title="Jawab suno (ON/OFF)">🔊</button>
        <button class="btn" id="wake" title="Hands-free — 'Hey Oktimas' bol kar baat karo">👂</button>
        <button class="btn" id="send" title="Bhejo">➤</button>
      </div>
      <div class="hint">🎤 = voice input • 👂 = hands-free ("Hey Oktimas…") • 🔊 = jawab awaz mein • sab lifetime memory mein save</div>
    </footer>
  </section>

  <!-- ============ MEMORY PAGE ============ -->
  <section class="page" id="pg-mem">
    <div class="pane">
      <div class="card">
        <h3>🔍 LIFETIME MEMORY SEARCH</h3>
        <div class="searchrow">
          <input id="mq" placeholder="kuch bhi search karo… (fuzzy — typos bhi chalenge)">
          <button onclick="msearch()">Search</button>
        </div>
        <div id="mres"></div>
      </div>
      <div class="card">
        <h3>📊 MEMORY HEALTH</h3>
        <div class="statgrid" id="mstats"><div class="stat"><b>—</b><span>loading</span></div></div>
      </div>
    </div>
  </section>

  <!-- ============ AGENTS PAGE ============ -->
  <section class="page" id="pg-agents">
    <div class="pane">
      <div class="card">
        <h3>📋 PERSONAL TASK BOARD</h3>
        <p style="font-size:12px;color:var(--dim);margin-bottom:10px">Tasks are saved locally. Email-derived suggestions are never added automatically.</p>
        <div class="uifield">
          <input id="userTaskTitle" type="text" maxlength="160" placeholder="Task title">
          <input id="userTaskDescription" type="text" maxlength="2000" placeholder="Description (optional)">
          <select id="userTaskPriority" aria-label="Task priority">
            <option value="low">Low</option><option value="medium" selected>Medium</option><option value="high">High</option>
          </select>
          <input id="userTaskDueDate" type="date" aria-label="Due date (optional)">
          <button class="pbtn" id="userTaskAdd" type="button">Add task</button>
        </div>
        <div id="userTaskStatus" class="quick-actions-status" aria-live="polite"></div>
        <div id="userTaskList" style="margin-top:12px"></div>
      </div>
      <div class="card">
        <h3>🤖 BACKEND AGENTS — LIVE STATUS</h3>
        <pre class="txt" id="tasks">Loading…</pre>
      </div>
      <div class="card">
        <h3>⚡ QUICK ACTIONS</h3>
        <div class="chips" style="padding:0">
          <span class="chip" data-c="backend status">↻ Refresh status</span>
          <span class="chip" data-c="backend tasks">📋 Tasks detail</span>
        </div>
        <p style="font-size:12px;color:var(--dim);margin-top:10px">Naya agent task chat mein bhejo: <b style="color:var(--acc)">"backend task &lt;kaam&gt;"</b> — unlimited parallel agents chal sakte hain.</p>
      </div>
    </div>
  </section>

  <!-- ============ SYSTEM PAGE (WAVE-5 + PHASE C) ============ -->
  <section class="page" id="pg-sys">
    <div class="pane">
      <div class="card">
        <h3>💻 SYSTEM HEALTH <span id="w5-ts" style="float:right;font-size:11px;color:var(--dim)"></span></h3>
        <div class="statgrid" id="w5-health"><div class="stat"><b>—</b><span>loading</span></div></div>
      </div>
      <div class="card">
        <h3>⚛️ QUANTUM ENGINE</h3>
        <pre class="txt" id="w5-quantum">Loading…</pre>
      </div>
      <div class="card">
        <h3>🛡️ PROACTIVE WATCHMAN</h3>
        <div id="w5-proactive">Loading…</div>
      </div>
      <div class="card">
        <h3>🧠 MOOD / BIOMETRICS</h3>
        <div id="w5-mood">Loading…</div>
        <div class="chips" style="padding:0;margin-top:8px">
          <span class="chip" data-c="mood check">📷 Mood check</span>
          <span class="chip" data-c="mood quick">⚡ Quick look</span>
          <span class="chip" data-c="daily briefing">📋 Daily briefing</span>
        </div>
      </div>
      <div class="card">
        <h3>🔮 INNER MONOLOGUE</h3>
        <div id="w5-mono">Loading…</div>
        <div class="chips" style="padding:0;margin-top:8px">
          <span class="chip" data-c="monologue on">🔛 On</span>
          <span class="chip" data-c="monologue auto">🤖 Auto</span>
          <span class="chip" data-c="monologue off">🔌 Off</span>
          <span class="chip" data-c="monologue status">📊 Status</span>
        </div>
      </div>
      <div class="card">
        <h3>🌐 LLM CHAIN HEALTH</h3>
        <div id="w5-llm">Loading…</div>
        <h3 style="margin-top:14px">🧩 WORLDSCAN PACKS</h3>
        <div id="w5-worldscan">Loading…</div>
        <div class="chips" style="padding:0;margin-top:8px">
          <span class="chip" data-c="llm health">↻ Refresh</span>
          <span class="chip" data-c="proactive status">🛡️ Watchman status</span>
          <span class="chip" data-c="selfheal">🩺 Self-heal</span>
        </div>
      </div>
      <div class="card">
        <h3>📶 SIM / CELLULAR <span id="cell-ts" style="float:right;font-size:11px;color:var(--dim)"></span></h3>
        <pre class="txt" id="cell-out">Loading…</pre>
        <div style="margin-top:10px">
          <button class="pbtn" onclick="loadCell(true)">↻ Refresh</button>
          <span style="font-size:12px;color:var(--dim);margin-left:8px">Laptop me SIM dalo — operator, signal aur modem state yahan live aayegi (SMS layer isi par chalega).</span>
        </div>
      </div>
    </div>
  </section>

  <!-- ============ LIVE PAGE (WAVE-15) ============ -->
  <section class="page" id="pg-live">
    <div class="pane">
      <div class="card">
        <h3>🎯 ABHI KA ACTION <span style="float:right;font-size:10px;color:var(--dim)">60s ticker</span></h3>
        <pre class="txt" id="live-action">Loading…</pre>
      </div>
      <div class="card">
        <h3>📷 LIVE SCREENSHOT &amp; STREAM (browser / desktop)</h3>
        <div id="live-shot-wrap">
          <img id="live-shot" style="max-width:100%;border-radius:10px;border:1px solid var(--line);display:none" alt="browser shot">
          <img id="live-stream-img" style="max-width:100%;border-radius:10px;border:1px solid var(--acc);display:none;margin-top:8px" alt="live screen stream">
          <div id="live-shot-msg" style="font-size:12px;color:var(--dim)">browser band ho to shot nahi banta — ya Live Screen Stream ON karein</div>
        </div>
        <div style="margin-top:10px;display:flex;gap:8px;flex-wrap:wrap">
          <button class="pbtn" onclick="shotNow()">📷 Shot abhi</button>
          <button class="pbtn" onclick="shotLatest()">🖼️ Latest dikhao</button>
          <button class="pbtn" id="liveStreamBtn" onclick="toggleLiveStream()">📺 Live Screen Stream ON</button>
          <a class="pbtn" href="/live-screen" target="_blank" style="text-decoration:none">↗️ Full Screen View</a>
        </div>
      </div>
      <div class="card">
        <h3>📡 LIVE ACTIVITIES <span id="live-ts" style="float:right;font-size:11px;color:var(--dim)"></span></h3>
        <div id="live-feed"><div class="stat"><b>—</b><span>loading</span></div></div>
        <div style="margin-top:10px">
          <button class="pbtn" onclick="loadLive()">↻ Refresh</button>
          <span class="chip" data-c="audit">🧾 Audit log (chat)</span>
        </div>
      </div>
    </div>
  </section>

  <!-- ============ MEM DB PAGE (WAVE-16 — lifetime memory editor) ============ -->
  <section class="page" id="pg-memdb">
    <div class="pane">
      <div class="card">
        <h3>🗄️ MEMORY DB (lifetime SQLite) <span style="float:right;font-size:10px;color:var(--dim)">recent / recall</span></h3>
        <div class="uifield" style="display:flex;gap:8px;margin-bottom:10px">
          <input type="text" id="memdb-q" placeholder="Search (khali = recent 20)">
          <button class="pbtn" onclick="memDBLoad()">🔍</button>
        </div>
        <div id="memdb-list"><div class="stat"><b>—</b><span>loading</span></div></div>
        <div class="uifield" style="display:none;margin-top:10px" id="memdb-editor">
          <textarea id="memdb-content" style="width:100%;min-height:110px;border-radius:10px;border:1px solid var(--line);background:var(--bg);color:var(--txt);padding:10px"></textarea>
          <div style="margin-top:8px;display:flex;gap:8px;flex-wrap:wrap">
            <button class="pbtn" onclick="memDBSave()">💾 Save edit</button>
            <button class="pbtn" onclick="memDBConf(0.95)">⭐ Trust 0.95</button>
            <button class="pbtn" onclick="memDBDelete()">🗑️ Delete</button>
            <button class="pbtn" onclick="memDBClose()">✖️ Band karo</button>
            <span id="memdb-edit-id" style="font-size:11px;color:var(--dim);align-self:center"></span>
          </div>
          <div id="memdb-msg" style="font-size:12px;color:var(--dim);margin-top:6px"></div>
        </div>
      </div>
    </div>
  </section>

  <!-- ============ CONTROL PAGE (WAVE-15) ============ -->
  <section class="page" id="pg-ctl">
    <div class="pane">
      <div class="card">
        <h3>🧠 MEMORY EDITOR — memory-bank/ (auto-backup)</h3>
        <div class="searchrow">
          <select id="mf-name" style="flex:1;padding:12px;border-radius:12px;border:1px solid var(--line);background:var(--bg);color:var(--txt);outline:none"></select>
          <button onclick="loadMemfile()">Open</button>
          <button onclick="saveMemfile()" style="background:linear-gradient(135deg,var(--ok),var(--acc))">💾 Save</button>
        </div>
        <textarea id="mf-body" spellcheck="false" style="width:100%;height:320px;background:var(--bg);color:var(--txt);border:1px solid var(--line);border-radius:12px;padding:14px;font:13px/1.6 Consolas,monospace;outline:none"></textarea>
        <div id="mf-msg" style="font-size:12px;color:var(--dim);margin-top:8px">File kholo, edit karo, Save dabao — purana version .bak ke tor par save ho jata hai.</div>
      </div>
      <div class="card">
        <h3>🎛️ PERMISSIONS &amp; SAFETY</h3>
        <div id="perms-box"><pre class="txt">Loading…</pre></div>
        <div style="margin-top:10px;display:flex;gap:8px;flex-wrap:wrap">
          <button class="pbtn" onclick="permAction('autonomous',{on:true})">⚡ Autonomous L5 ON (No Prompts)</button>
          <button class="pbtn" onclick="permAction('autonomous',{on:false})">🔒 Manual Approvals</button>
          <button class="pbtn" onclick="permAction('mukhtar',{mode:'assist'})">🤝 Assist (L2)</button>
          <button class="pbtn" onclick="permAction('mukhtar',{mode:'balanced'})">⚖️ Balanced (L3)</button>
          <button class="pbtn" onclick="permAction('mukhtar',{mode:'pro'})">🚀 Pro (L4)</button>
          <button class="pbtn red" onclick="permAction('kill',{on:true})">🛑 STOP all</button>
          <button class="pbtn" onclick="permAction('kill',{on:false})">▶️ Resume</button>
          <button class="pbtn" onclick="loadCtl()">↻ Refresh</button>
        </div>
      </div>
    </div>
  </section>

  <!-- ============ EMPIRE & TOOLS HUB (v7) ============ -->
  <section class="page" id="pg-empire">
    <div class="pane">
      <div class="card">
        <h3>🏛️ OKTIMAS EMPIRE COMMAND CENTER <span id="emp-ts" style="float:right;font-size:11px;color:var(--dim)"></span></h3>
        <div class="statgrid" id="emp-kpis">
          <div class="stat"><b>—</b><span>TOOLS</span></div>
          <div class="stat"><b>—</b><span>LLM PROVIDERS</span></div>
          <div class="stat"><b>—</b><span>AUTONOMY</span></div>
          <div class="stat"><b>—</b><span>PROJECTS</span></div>
          <div class="stat"><b>—</b><span>SOCIAL QUEUE</span></div>
        </div>
      </div>

      <div class="card">
        <h3>🚀 1-CLICK EMPIRE LAUNCHERS</h3>
        <div class="launcher-grid">
          <button class="launcher-btn" onclick="launchEmpireCmd('software_company ')"><b>🏢 Software Company</b><span>PRD, Architecture, Code &amp; Tests generate karo</span></button>
          <button class="launcher-btn" onclick="launchEmpireCmd('b2b_hunt ')"><b>💼 B2B Lead Hunter</b><span>Niche leads dhoondo + pitch ready karo</span></button>
          <button class="launcher-btn" onclick="launchEmpireCmd('saas_build ')"><b>⚙️ SaaS Factory</b><span>FastAPI + UI + Dockerfile app banao</span></button>
          <button class="launcher-btn" onclick="launchEmpireCmd('code_interpreter ')"><b>💻 Code Sandbox</b><span>Python code offline safely run karo</span></button>
          <button class="launcher-btn" onclick="launchEmpireCmd('rag_query ')"><b>🧠 Production RAG</b><span>VectorVault grounded knowledge query</span></button>
          <button class="launcher-btn" onclick="launchEmpireCmd('social_autopilot ')"><b>📣 Social Autopilot</b><span>LinkedIn / X campaign schedule karo</span></button>
        </div>
      </div>

      <div class="card">
        <h3>🛠️ UNIVERSAL TOOL EXPLORER <span id="emp-tool-count" style="float:right;font-size:11px;color:var(--dim)"></span></h3>
        <div class="searchrow" style="flex-wrap:wrap">
          <input id="emp-tool-q" placeholder="Tool naam ya kaam search karo (e.g. github, trading, email, rag)…">
          <select id="emp-tool-cat" style="min-width:190px;padding:12px;border-radius:12px;border:1px solid var(--line);background:var(--bg);color:var(--txt)">
            <option value="">All Categories</option>
          </select>
          <button onclick="searchToolsCatalog()">Search Tools</button>
        </div>
        <div class="tool-grid" id="emp-tool-list"><div class="stat"><b>…</b><span>loading tools catalog</span></div></div>
      </div>

      <div class="empire-split">
        <div class="card">
          <h3>🩺 TOOL HEALTH &amp; SELF-REPAIR <button class="pbtn" style="float:right" onclick="loadToolHealth()">↻ Check</button></h3>
          <div id="emp-health"><div class="stat"><b>—</b><span>Click Check to audit registry</span></div></div>
        </div>
        <div class="card">
          <h3>🤖 SUBAGENTS LIVE MONITOR <button class="pbtn" style="float:right" onclick="loadSubagents()">↻ Refresh</button></h3>
          <div id="emp-subagents"><div class="stat"><b>—</b><span>loading</span></div></div>
        </div>
      </div>

      <div class="empire-split">
        <div class="card">
          <h3>💰 FINANCE &amp; DIGEST HUB <button class="pbtn" style="float:right" onclick="loadFinance()">↻ Refresh</button></h3>
          <div id="emp-finance"><div class="stat"><b>—</b><span>loading</span></div></div>
        </div>
        <div class="card">
          <h3>🧾 SECURITY AUDIT TRAIL <button class="pbtn" style="float:right" onclick="loadAuditViewer()">↻ Refresh</button></h3>
          <div id="emp-audit" style="max-height:260px;overflow-y:auto"><div class="stat"><b>—</b><span>loading</span></div></div>
        </div>
      </div>
    </div>
  </section>

  <!-- ============ PERSONALIZE PAGE (v6) — apni custom image ============ -->
  <section class="page" id="pg-ui">
    <div class="pane">
      <div class="card">
        <h3>🖼️ WALLPAPER — apni custom image</h3>
        <div class="uifield">
          <input type="file" id="ui-bg-file" accept="image/png,image/jpeg,image/webp,image/gif">
          <button class="pbtn" onclick="uploadImg('bg')">⬆️ Upload &amp; lagao</button>
        </div>
        <div class="uifield">
          <input type="text" id="ui-bg-url" placeholder="ya image URL paste karo (https://…)">
          <button class="pbtn" onclick="applyUrl('bg')">URL se lagao</button>
          <button class="pbtn red" onclick="resetKey('bg')">Wallpaper hatao</button>
        </div>
        <div id="ui-bg-msg" style="font-size:12px;color:var(--dim);margin-top:8px"></div>
      </div>
      <div class="card">
        <h3>🧿 LOGO / AVATAR</h3>
        <div class="uifield">
          <input type="file" id="ui-logo-file" accept="image/png,image/jpeg,image/webp,image/gif">
          <button class="pbtn" onclick="uploadImg('logo')">⬆️ Upload &amp; lagao</button>
        </div>
        <div class="uifield">
          <input type="text" id="ui-logo-url" placeholder="ya logo URL (https://…)">
          <button class="pbtn" onclick="applyUrl('logo')">URL se lagao</button>
          <button class="pbtn red" onclick="resetKey('logo')">Logo hatao</button>
        </div>
        <div id="ui-logo-msg" style="font-size:12px;color:var(--dim);margin-top:8px"></div>
      </div>
      <div class="card">
        <h3>🌈 ACCENT COLOR</h3>
        <div class="uifield">
          <input type="color" id="ui-accent" value="#22d3ee" style="width:54px;height:40px;background:var(--bg);border:1px solid var(--line);border-radius:10px;cursor:pointer">
          <button class="pbtn" onclick="applyAccent()">Apply color</button>
          <span class="swatch" style="background:#22d3ee" onclick="setSwatch('#22d3ee')"></span>
          <span class="swatch" style="background:#a78bfa" onclick="setSwatch('#a78bfa')"></span>
          <span class="swatch" style="background:#34d399" onclick="setSwatch('#34d399')"></span>
          <span class="swatch" style="background:#fbbf24" onclick="setSwatch('#fbbf24')"></span>
          <span class="swatch" style="background:#f87171" onclick="setSwatch('#f87171')"></span>
        </div>
        <div id="ui-acc-msg" style="font-size:12px;color:var(--dim);margin-top:8px"></div>
      </div>
      <div class="card">
        <h3>♻️ RESET</h3>
        <button class="pbtn red" onclick="resetUI()">Sab default par wapas</button>
        <p style="font-size:12px;color:var(--dim);margin-top:10px">Ye settings server par save hoti hain — phone/LAN aur app window sab par same lagti hain (ek hi badan).</p>
      </div>
    </div>
  </section>
</main>

<script>
const $ = id => document.getElementById(id);
const chat = $('chat'), inp = $('inp'), typing = $('typing'), mic = $('mic'),
      vwrap = $('vwrap'), spk = $('spk'), st = $('st'), dot = $('dot');
let speakOn = true, listening = false, rec = null;
let chatSessionId = '', chatSending = false;
const shownApprovals = new Set();
const shownQuestions = new Set();
const LEGACY_QUICK_ACTIONS_KEY = 'oktimas_quick_actions_v1';
let quickActions = [];
async function loadQuickActions() {
  const container = $('quickActions');
  container.replaceChildren();
  try {
    const response = await fetch('/api/quick-actions');
    const data = await response.json();
    if (!response.ok || !data.ok) throw new Error(data.error || 'Quick actions unavailable');
    quickActions = data.actions;
    const legacy = localStorage.getItem(LEGACY_QUICK_ACTIONS_KEY);
    if (legacy) {
      let legacyActions;
      try { legacyActions = JSON.parse(legacy); }
      catch (error) { throw new Error('Purane quick actions ka data invalid hai: ' + error.message); }
      const migration = await fetch('/api/quick-actions', {
        method:'POST', headers:{'Content-Type':'application/json'},
        body:JSON.stringify({action:'import', actions:legacyActions})
      });
      const migrated = await migration.json();
      if (!migration.ok || !migrated.ok) throw new Error(migrated.error || 'Migration failed');
      quickActions = migrated.actions;
      localStorage.removeItem(LEGACY_QUICK_ACTIONS_KEY);
    }
  } catch (error) {
    $('quickActionsStatus').textContent = 'Quick actions load nahi huay: ' + error.message;
    return;
  }
  for (const action of quickActions) {
    const wrapper = document.createElement('span');
    wrapper.className = 'quick-action';
    const run = document.createElement('button');
    run.type = 'button';
    run.textContent = action.label;
    run.title = action.command;
    run.onclick = () => send(action.command);
    const remove = document.createElement('button');
    remove.type = 'button';
    remove.className = 'quick-remove';
    remove.textContent = '×';
    remove.title = 'Remove quick action';
    remove.setAttribute('aria-label', 'Remove ' + action.label);
    remove.onclick = async () => {
      remove.disabled = true;
      try {
        const response = await fetch('/api/quick-actions', {
          method:'POST', headers:{'Content-Type':'application/json'},
          body:JSON.stringify({action:'remove', id:action.id})
        });
        const result = await response.json();
        if (!response.ok || !result.ok) throw new Error(result.error || 'Remove failed');
        await loadQuickActions();
        $('quickActionsStatus').textContent = 'Quick action removed.';
      } catch (error) {
        $('quickActionsStatus').textContent = 'Remove failed: ' + error.message;
        remove.disabled = false;
      }
    };
    wrapper.append(run, remove);
    container.appendChild(wrapper);
  }
}
$('addQuickAction').addEventListener('click', () => {
  $('quickActionEditor').hidden = false;
  $('quickActionLabel').focus();
});
$('cancelQuickAction').addEventListener('click', () => {
  $('quickActionEditor').hidden = true;
  $('quickActionLabel').value = '';
  $('quickActionCommand').value = '';
});
$('saveQuickAction').addEventListener('click', async () => {
  const label = $('quickActionLabel').value.trim();
  const command = $('quickActionCommand').value.trim();
  if (!label || !command) {
    $('quickActionsStatus').textContent = 'Naam aur command dono likhein.';
    return;
  }
  if (label.length > 40 || command.length > 300) {
    $('quickActionsStatus').textContent = 'Naam 40 aur command 300 characters tak rakhein.';
    return;
  }
  const button = $('saveQuickAction');
  button.disabled = true;
  try {
    const response = await fetch('/api/quick-actions', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body:JSON.stringify({action:'add', label, command})
    });
    const result = await response.json();
    if (!response.ok || !result.ok) throw new Error(result.error || 'Save failed');
    $('quickActionEditor').hidden = true;
    $('quickActionLabel').value = '';
    $('quickActionCommand').value = '';
    await loadQuickActions();
    $('quickActionsStatus').textContent = 'Saved on this local dashboard; existing approval rules still apply.';
  } catch (error) {
    $('quickActionsStatus').textContent = 'Quick action save nahi hua: ' + error.message;
  } finally {
    button.disabled = false;
  }
});
loadQuickActions();

/* ===== page nav ===== */
const titles = {'pg-chat':'💬 Chat','pg-empire':'🏛️ Empire & Tools','pg-mem':'🧠 Memory','pg-memdb':'🗄️ Mem DB','pg-agents':'🤖 Agents','pg-sys':'🛡️ System','pg-live':'📡 Live','pg-ctl':'🎛️ Control','pg-ui':'🎨 Personalize'};
document.querySelectorAll('.navbtn').forEach(b => b.onclick = () => {
  document.querySelectorAll('.navbtn').forEach(x => x.classList.remove('active'));
  document.querySelectorAll('.page').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); $(b.dataset.p).classList.add('active');
  $('ptitle').textContent = titles[b.dataset.p] || '⚡ OKTIMAS';
  if (b.dataset.p === 'pg-empire') loadEmpire();
  if (b.dataset.p === 'pg-mem') loadMemStats();
  if (b.dataset.p === 'pg-memdb') memDBLoad();
  if (b.dataset.p === 'pg-agents') loadTasks();
  if (b.dataset.p === 'pg-sys') { loadWave5(); loadCell(); }
  if (b.dataset.p === 'pg-live') loadLive();
  if (b.dataset.p === 'pg-ctl') loadCtl();
  if (b.dataset.p === 'pg-ui') loadUI();
});

/* ===== PERSONALIZE (v6) — custom image / logo / accent ===== */
let UI = {bg:'', logo:'', accent:''};
function applyUI(c) {
  UI = c || {bg:'', logo:'', accent:''};
  const body = document.body;
  if (UI.bg) { body.style.backgroundImage = 'url("' + UI.bg + '")'; body.classList.add('has-bg'); }
  else { body.style.backgroundImage = ''; body.classList.remove('has-bg'); }
  const logo = $('logo');
  if (UI.logo) logo.innerHTML = '<img src="' + UI.logo + '" alt="logo">';
  else logo.textContent = '🧠';
  if (UI.accent) document.documentElement.style.setProperty('--acc', UI.accent);
  else document.documentElement.style.removeProperty('--acc');
  if ($('ui-bg-url')) $('ui-bg-url').value = UI.bg && UI.bg.startsWith('http') ? UI.bg : '';
  if ($('ui-logo-url')) $('ui-logo-url').value = UI.logo && UI.logo.startsWith('http') ? UI.logo : '';
  if ($('ui-accent')) $('ui-accent').value = UI.accent || '#22d3ee';
}
async function loadUI() {
  try { const r = await fetch('/api/ui'); applyUI(await r.json()); } catch (e) {}
}
async function saveUI(patch) {
  const r = await fetch('/api/ui', {method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify(patch)});
  const j = await r.json();
  if (j.ui) applyUI(j.ui);
  return j;
}
function uiMsg(k, t) { const el = $('ui-' + k + '-msg'); if (el) el.textContent = t; }
function fileToData(file) {
  return new Promise(res => { const fr = new FileReader(); fr.onload = () => res(fr.result); fr.readAsDataURL(file); });
}
async function uploadImg(kind) {
  const f = $('ui-' + kind + '-file').files[0];
  if (!f) { uiMsg(kind, 'Pehle image select karo.'); return; }
  if (f.size > 4 * 1024 * 1024) { uiMsg(kind, 'Image 4MB se choti rakho.'); return; }
  uiMsg(kind, 'Upload ho raha hai…');
  try {
    const data = await fileToData(f);
    const j = await saveUI({[kind]: data});
    uiMsg(kind, j.ok === false ? ('Fail: ' + (j.error || 'unknown')) : '✅ Lag gayi — ye image sab jagah (app/phone) same dikhegi.');
  } catch (e) { uiMsg(kind, 'Upload fail: ' + e.message); }
}
async function applyUrl(kind) {
  const v = $('ui-' + kind + '-url').value.trim();
  if (!v) { uiMsg(kind, 'URL likho.'); return; }
  try { const j = await saveUI({[kind]: v}); uiMsg(kind, j.ok === false ? ('Fail: ' + (j.error || 'unknown')) : '✅ URL applied.'); }
  catch (e) { uiMsg(kind, 'Fail: ' + e.message); }
}
async function resetKey(kind) {
  try { await saveUI({[kind]: ''}); uiMsg(kind, 'Hata diya.'); } catch (e) {}
}
async function applyAccent() {
  const v = $('ui-accent').value;
  try { await saveUI({accent: v}); $('ui-acc-msg').textContent = '✅ Accent color lagaya.'; } catch (e) {}
}
function setSwatch(v) { $('ui-accent').value = v; applyAccent(); }
async function resetUI() {
  try { await saveUI({bg:'', logo:'', accent:''}); $('ui-acc-msg').textContent = 'Sab default par wapas.'; } catch (e) {}
}

/* ===== SIM / CELLULAR (v6) ===== */
let cellBusy = false;
async function loadCell(force) {
  if (cellBusy) return; cellBusy = true;
  const out = $('cell-out');
  if (out) out.textContent = 'Probing mobile broadband…';
  try {
    const r = await fetch('/api/cellular' + (force ? '?t=' + Date.now() : ''));
    const j = await r.json();
    if (!out) return;
    if (j.available) {
      out.textContent = '✅ SIM / Modem DETECTED\n\nModem    : ' + (j.model || '—') +
        '\nState    : ' + (j.state || '—') +
        '\nOperator : ' + (j.operator || '— (SIM dalna baqi)') +
        '\nSignal   : ' + (j.signal || '—') +
        '\nRSSI     : ' + (j.rssi || '—') +
        '\nRoaming  : ' + (j.roaming || '—') +
        '\n\n' + (j.hint || '');
    } else {
      out.textContent = '📶 ' + (j.hint || 'SIM / modem detect nahi hua.') +
        (j.raw ? '\n\n-- netsh mbn --\n' + j.raw : '');
    }
    if ($('cell-ts')) $('cell-ts').textContent = new Date().toLocaleTimeString();
  } catch (e) { if (out) out.textContent = 'Cellular probe fail: ' + e.message; }
  cellBusy = false;
}

/* ===== FULLSCREEN (app window / browser) ===== */
function toggleFS() {
  if (!document.fullscreenElement) {
    const el = document.documentElement;
    (el.requestFullscreen || el.webkitRequestFullscreen || function(){}).call(el);
  } else {
    (document.exitFullscreen || document.webkitExitFullscreen || function(){}).call(document);
  }
}

/* ===== clock ===== */
setInterval(() => { $('clock').textContent = new Date().toLocaleTimeString('ur-PK',{hour:'2-digit',minute:'2-digit'}); }, 1000);

function add(role, text) {
  const d = document.createElement('div');
  d.className = 'msg ' + (role === 'user' ? 'user' : 'bot');
  const who = document.createElement('div');
  who.className = 'who';
  who.textContent = role === 'user' ? 'HASSAN' : 'OKTIMAS';
  d.appendChild(who);
  d.appendChild(document.createTextNode(text));
  chat.appendChild(d); chat.scrollTop = chat.scrollHeight; return d;
}
function esc(t) { const d = document.createElement('div'); d.textContent = t; return d.innerHTML; }

async function initChatSessions() {
  const selector = $('chatSessions');
  try {
    const listResponse = await fetch('/api/chat-sessions');
    const list = await listResponse.json();
    if (!listResponse.ok || !list.ok) throw new Error(list.error || 'Chat history unavailable');
    const savedId = localStorage.getItem('oktimas_chat_session');
    let selected = savedId && list.sessions.find(s => s.id === savedId);
    if (!selected) {
      const response = await fetch('/api/chat-sessions', {method:'POST'});
      const created = await response.json();
      if (!response.ok || !created.ok) throw new Error(created.error || 'New chat create nahi hui');
      selected = created.session;
    }
    await loadChatSession(selected.id);
  } catch (e) {
    selector.innerHTML = '';
    selector.add(new Option('Chat history unavailable', ''));
    st.textContent = 'Chat history error';
  }
}

async function loadChatSession(sessionId) {
  const response = await fetch('/api/chat-sessions?id=' + encodeURIComponent(sessionId));
  const data = await response.json();
  if (!response.ok || !data.ok) throw new Error(data.error || 'Chat session load nahi hui');
  chatSessionId = data.session.id;
  localStorage.setItem('oktimas_chat_session', chatSessionId);
  const listResponse = await fetch('/api/chat-sessions');
  const list = await listResponse.json();
  if (!listResponse.ok || !list.ok) throw new Error(list.error || 'Chat history unavailable');
  const selector = $('chatSessions');
  selector.innerHTML = '';
  for (const item of list.sessions) {
    selector.add(new Option((item.title || 'Nayi chat') + ' · ' + item.message_count, item.id));
  }
  selector.value = chatSessionId;
  chat.replaceChildren();
  if (!data.session.messages.length) {
    add('bot', 'Assalam-o-Alaikum Hassan Bhai! 🎤 Mic dabao ya 👂 hands-free ON karo — phir bolo "Hey Oktimas…". Main sun raha hoon.');
  } else {
    for (const message of data.session.messages) add(message.role, message.message);
  }
}

$('chatSessions').addEventListener('change', e => {
  loadChatSession(e.target.value).catch(error => {
    st.textContent = 'Chat history error';
    add('bot', '⚠️ ' + error.message);
  });
});
$('newChat').addEventListener('click', async () => {
  if (chatSending) return;
  const button = $('newChat');
  button.disabled = true;
  try {
    const response = await fetch('/api/chat-sessions', {method:'POST'});
    const data = await response.json();
    if (!response.ok || !data.ok) throw new Error(data.error || 'New chat create nahi hui');
    await loadChatSession(data.session.id);
  } catch (error) {
    add('bot', '⚠️ ' + error.message);
  } finally {
    button.disabled = false;
  }
});

function speak(text) {
  if (!speakOn || !('speechSynthesis' in window)) { resumeListen(); return; }
  speechSynthesis.cancel();
  if (sr2) { try { sr2.abort(); } catch (e) {} }   // echo se bachne ke liye TTS ke doran mic off
  const u = new SpeechSynthesisUtterance(text.replace(/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/gu, ''));
  u.lang = 'ur-PK'; u.rate = 1.02;
  const vs = speechSynthesis.getVoices();
  const v = vs.find(v => /^ur/i.test(v.lang)) || vs.find(v => /^en/i.test(v.lang));
  if (v) u.voice = v;
  u.onend = () => resumeListen(); u.onerror = () => resumeListen();
  speechSynthesis.speak(u);
}

async function send(text) {
  text = (text || inp.value).trim(); if (!text) return;
  if (!chatSessionId) { st.textContent = 'Chat history unavailable'; return; }
  if (chatSending) return;
  chatSending = true;
  $('chatSessions').disabled = true;
  $('newChat').disabled = true;
  $('send').disabled = true;
  inp.value = ''; add('user', text);
  typing.style.display = 'block'; chat.scrollTop = chat.scrollHeight;
  st.textContent = 'Thinking…';
  let polling = true;
  const approvalPoller = (async () => {
    while (polling) {
      try {
        const response = await fetch('/api/approval');
        const data = await response.json();
        if (data.pending) showApproval(data.pending);
        const questionResponse = await fetch('/api/questions?session_id=' + encodeURIComponent(chatSessionId));
        const questionData = await questionResponse.json();
        if (questionData.ok && Array.isArray(questionData.pending)) {
          questionData.pending.forEach(showQuestion);
        }
      } catch (e) {
        st.textContent = 'Approval/question status unavailable';
      }
      await new Promise(resolve => setTimeout(resolve, 500));
    }
  })();
  let answerNode = null;
  try {
    const r = await fetch('/chat/stream', { method:'POST',
      headers:{'Content-Type':'application/json'}, body: JSON.stringify({message: text, session_id: chatSessionId}) });
    if (!r.ok) {
      const error = await r.json();
      throw new Error(error.error || 'Chat request failed');
    }
    if (!r.body) throw new Error('Browser does not support streamed chat responses');
    const reader = r.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';
    let reply = '';
    let completed = false;
    const handleEvent = eventText => {
      const lines = eventText.split(/\r?\n/);
      const eventName = lines.find(line => line.startsWith('event:'))?.slice(6).trim();
      const dataText = lines.filter(line => line.startsWith('data:'))
        .map(line => line.slice(5).trim()).join('\n');
      if (!dataText) return;
      const data = JSON.parse(dataText);
      if (eventName === 'chunk') {
        if (!answerNode) answerNode = add('bot', '');
        answerNode.appendChild(document.createTextNode(data.text || ''));
        chat.scrollTop = chat.scrollHeight;
        typing.style.display = 'none';
      } else if (eventName === 'done') {
        reply = String(data.reply || '');
        completed = true;
      } else if (eventName === 'error') {
        throw new Error(data.error || 'Chat stream failed');
      }
    };
    while (true) {
      const {value, done} = await reader.read();
      buffer += decoder.decode(value || new Uint8Array(), {stream: !done});
      const events = buffer.split(/\r?\n\r?\n/);
      buffer = events.pop() || '';
      events.forEach(handleEvent);
      if (done) break;
    }
    if (!completed) throw new Error('Chat stream ended before the reply was complete');
    typing.style.display = 'none';
    if (!answerNode) add('bot', reply);
    await loadChatSession(chatSessionId);
    speak(reply); st.textContent = 'Online'; dot.style.background='var(--ok)';
  } catch (e) {
    typing.style.display = 'none';
    if (answerNode) answerNode.remove();
    add('bot', '⚠️ ' + (e.message || 'Server se rabta nahi — OKtimas chal raha hai? (dashboard start)'));
    st.textContent = 'Offline'; dot.style.background='var(--err)';
  } finally {
    polling = false;
    await approvalPoller;
    chatSending = false;
    $('chatSessions').disabled = false;
    $('newChat').disabled = false;
    $('send').disabled = false;
  }
}
function showApproval(request) {
  if (shownApprovals.has(request.id)) return;
  shownApprovals.add(request.id);
  const card = document.createElement('div');
  card.className = 'approval-card';
  const title = document.createElement('b');
  title.textContent = '⚠️ Ijazat darkar — ' + request.action;
  const details = document.createElement('pre');
  details.textContent = [request.details, request.args].filter(Boolean).join('\n');
  const approve = document.createElement('button');
  approve.textContent = 'Approve / Haan';
  const deny = document.createElement('button');
  deny.textContent = 'Deny / Nahi';
  deny.className = 'deny';
  const resolve = async approved => {
    approve.disabled = true; deny.disabled = true;
    try {
      const response = await fetch('/api/approval/resolve', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({id:request.id, approved})
      });
      const result = await response.json();
      if (!result.ok) throw new Error(result.error || 'Approval request expired');
      title.textContent = approved ? '✅ Approved by you' : '⛔ Denied by you';
    } catch (e) {
      title.textContent = '⚠️ Approval failed: ' + e.message;
    }
  };
  approve.onclick = () => resolve(true);
  deny.onclick = () => resolve(false);
  card.append(title, details, approve, deny);
  chat.appendChild(card); chat.scrollTop = chat.scrollHeight;
}
function showQuestion(request) {
  if (shownQuestions.has(request.id)) return;
  shownQuestions.add(request.id);
  const card = document.createElement('section');
  card.className = 'question-card';
  const title = document.createElement('b');
  title.textContent = request.question;
  const options = document.createElement('div');
  options.className = 'question-options';
  if (request.options.some(option => option && option.preview)) {
    options.classList.add('with-previews');
  }
  const buttons = [];
  const answerBox = document.createElement('div');
  answerBox.className = 'question-options';
  const customAnswer = document.createElement('textarea');
  customAnswer.maxLength = 1000;
  customAnswer.rows = 2;
  customAnswer.placeholder = 'Ya apna jawab likhein…';
  customAnswer.setAttribute('aria-label', 'Apna jawab likhein');
  const submitCustom = document.createElement('button');
  submitCustom.type = 'button';
  submitCustom.className = 'question-option';
  submitCustom.textContent = 'Apna jawab bhejein';
  submitCustom.onclick = async () => {
    const answer = customAnswer.value.trim();
    if (!answer) {
      customAnswer.focus();
      return;
    }
    buttons.forEach(item => { item.disabled = true; });
    submitCustom.disabled = true;
    customAnswer.disabled = true;
    try {
      const response = await fetch('/api/questions/resolve', {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({id:request.id, answer, session_id:chatSessionId})
      });
      const result = await response.json();
      if (!response.ok || !result.ok) throw new Error(result.error || 'Jawab submit nahi hua');
      title.textContent = '✅ Tumhara jawab: ' + answer;
    } catch (error) {
      title.textContent = '⚠️ Jawab submit nahi hua: ' + error.message;
      buttons.forEach(item => { item.disabled = false; });
      submitCustom.disabled = false;
      customAnswer.disabled = false;
    }
  };
  for (const [index, option] of request.options.entries()) {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'question-option';
    const label = document.createElement('b');
    label.textContent = option.label;
    button.appendChild(label);
    if (option.description) {
      const description = document.createElement('span');
      description.textContent = option.description;
      button.appendChild(description);
    }
    if (option.preview) {
      const frame = document.createElement('iframe');
      frame.className = 'question-preview';
      frame.setAttribute('sandbox', '');
      frame.setAttribute('scrolling', 'no');
      frame.setAttribute('title', 'Preview');
      frame.setAttribute('aria-hidden', 'true');
      frame.srcdoc = '<!doctype html><html><head><meta charset="utf-8">'
        + '<style>html,body{margin:0;padding:10px;font:13px/1.4 system-ui,sans-serif;'
        + 'color:#111;background:#fff}*{box-sizing:border-box}img{max-width:100%}</style>'
        + '</head><body>' + option.preview + '</body></html>';
      button.appendChild(frame);
    }
    button.onclick = async () => {
      buttons.forEach(item => { item.disabled = true; });
      submitCustom.disabled = true;
      customAnswer.disabled = true;
      try {
        const response = await fetch('/api/questions/resolve', {
          method: 'POST', headers: {'Content-Type':'application/json'},
          body: JSON.stringify({id:request.id, option_index:index, session_id:chatSessionId})
        });
        const result = await response.json();
        if (!result.ok) throw new Error(result.error || 'Choice request expired');
        title.textContent = '✅ Tumhari choice: ' + option.label;
      } catch (error) {
        title.textContent = '⚠️ Choice submit nahi hui: ' + error.message;
        buttons.forEach(item => { item.disabled = false; });
        submitCustom.disabled = false;
        customAnswer.disabled = false;
      }
    };
    buttons.push(button);
    options.appendChild(button);
  }
  answerBox.append(customAnswer, submitCustom);
  card.append(title, options, answerBox);
  chat.appendChild(card); chat.scrollTop = chat.scrollHeight;
}
$('send').onclick = () => send();
inp.addEventListener('keydown', e => { if (e.key === 'Enter') send(); });
document.querySelectorAll('.chip').forEach(c => c.onclick = () => { send(c.dataset.c); });

/* ===== VOICE INPUT — Web Speech API (manual mic) ===== */
const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
if (!SR) { mic.style.opacity = .35; mic.title = 'Voice is browser mein nahi — Chrome/Edge use karo'; }
mic.onclick = () => {
  if (!SR) return;
  if (handsFree) { stopHandsFree(); return; }
  if (listening) { rec.stop(); return; }
  rec = new SR();
  rec.lang = 'ur-PK'; rec.interimResults = false; rec.maxAlternatives = 1;
  rec.onstart = () => { listening = true; mic.classList.add('listening');
    vwrap.classList.add('listening'); st.textContent = 'Sun raha hoon…'; };
  rec.onend = () => { listening = false; mic.classList.remove('listening');
    vwrap.classList.remove('listening'); st.textContent = 'Online'; };
  rec.onerror = e => { add('bot', e.error === 'not-allowed'
    ? '⚠️ Mic permission do — browser ke lock icon se allow karo'
    : '⚠️ Voice error: ' + e.error); };
  rec.onresult = e => { const t = e.results[0][0].transcript; inp.value = t; send(t); };
  rec.start();
};
spk.onclick = () => { speakOn = !speakOn; spk.classList.toggle('on', speakOn);
  if (!speakOn) { speechSynthesis.cancel(); resumeListen(); } };
spk.classList.add('on');
if ('speechSynthesis' in window) speechSynthesis.getVoices();

/* ===== HANDS-FREE VOICE — wake word "Hey Oktimas" + continuous baat-cheet ===== */
const wakeBtn = $('wake');
const WAKE_RE = /(?:hey|hai|a)?\s*(?:ok|oct|auk|aok|o\s*k)[\s\-]*(?:ti|te|ta|i)[\s\-]*(?:mas|mus|mes|mis|maz)\b|اوکٹیمس|اوکٹمس|اوکٹائمز|اوک تیمس/iu;
let handsFree = false, convMode = false, convTimer = null, sr2 = null, AC = null;

function chime(f, d) {
  try {
    AC = AC || new (window.AudioContext || window.webkitAudioContext)();
    if (AC.state === 'suspended') AC.resume();
    const o = AC.createOscillator(), g = AC.createGain();
    o.type = 'sine'; o.frequency.value = f;
    o.connect(g); g.connect(AC.destination);
    g.gain.setValueAtTime(.09, AC.currentTime);
    g.gain.exponentialRampToValueAtTime(.0001, AC.currentTime + d);
    o.start(); o.stop(AC.currentTime + d);
  } catch (e) {}
}
function wakeChime() { chime(660, .12); setTimeout(() => chime(990, .18), 130); }
function hfStatus() {
  st.textContent = handsFree ? '👂 Hands-free ON — "Hey Oktimas" bolo' : 'Online';
}

function resumeListen() {
  if (!handsFree) return;
  if (('speechSynthesis' in window) && speechSynthesis.speaking) { setTimeout(resumeListen, 400); return; }
  setTimeout(listenLoop, 200);
}
function listenLoop() {
  if (!handsFree || sr2) return;
  sr2 = new SR();
  sr2.lang = 'ur-PK'; sr2.continuous = true; sr2.interimResults = false; sr2.maxAlternatives = 1;
  sr2.onstart = () => vwrap.classList.add('listening');
  sr2.onend = () => { vwrap.classList.remove('listening'); sr2 = null;
    if (handsFree) setTimeout(resumeListen, 300); };
  sr2.onerror = e => {
    if (e.error === 'not-allowed' || e.error === 'service-not-allowed') {
      add('bot', '⚠️ Mic permission do — lock icon se allow karo'); stopHandsFree();
    }
  };
  sr2.onresult = e => {
    let txt = '';
    for (let i = e.resultIndex; i < e.results.length; i++)
      if (e.results[i].isFinal) txt += e.results[i][0].transcript;
    txt = txt.trim();
    if (!txt || (('speechSynthesis' in window) && speechSynthesis.speaking)) return;
    handleVoice(txt);
  };
  try { sr2.start(); } catch (e) { sr2 = null; }
}
function convWindow(ms) {
  clearTimeout(convTimer); convMode = true;
  convTimer = setTimeout(() => { convMode = false; hfStatus(); }, ms);
}
function handleVoice(txt) {
  if (typing.style.display === 'block') return;   // jab tak jawab aa raha hai, ignore
  if (!convMode) {
    const m = txt.match(WAKE_RE);
    if (!m) return;
    wakeChime(); convMode = true;
    st.textContent = '🎧 Sun raha hoon — bolo…';
    const rest = txt.replace(WAKE_RE, '').replace(/^[\s,.\-!?]+/, '').trim();
    if (rest) sendVoice(rest); else convWindow(20000);
    return;
  }
  sendVoice(txt);
}
function sendVoice(txt) {
  clearTimeout(convTimer); convMode = true;
  Promise.resolve(send(txt)).then(() => {
    if (!handsFree) return;
    st.textContent = '🎧 Hands-free — follow-up window (45s)';
    convWindow(45000);   // 45s tak wake word ke bagair baat jari
  });
}
function startHandsFree() {
  if (!SR) { add('bot', '⚠️ Voice is browser mein nahi — Chrome/Edge use karo'); return; }
  handsFree = true; wakeBtn.classList.add('on'); hfStatus();
  wakeChime(); listenLoop();
}
function stopHandsFree() {
  handsFree = false; convMode = false; clearTimeout(convTimer);
  if (sr2) { sr2.onend = null; try { sr2.abort(); } catch (e) {} sr2 = null; }
  vwrap.classList.remove('listening'); wakeBtn.classList.remove('on'); hfStatus();
}
wakeBtn.onclick = () => { handsFree ? stopHandsFree() : startHandsFree(); };

/* ===== MEMORY PAGE ===== */
async function msearch() {
  const q = $('mq').value.trim(); if (!q) return;
  $('mres').innerHTML = '<div class="mem" style="color:var(--dim)">Searching lifetime memory…</div>';
  try {
    const r = await fetch('/api/memory?q=' + encodeURIComponent(q));
    const j = await r.json();
    if (!j.results || !j.results.length) {
      $('mres').innerHTML = '<div class="mem" style="color:var(--dim)">Kuch nahi mila — "yaad rakho …" se nayi memory banao</div>'; return;
    }
    $('mres').innerHTML = j.results.map(m =>
      '<div class="mem">' + esc(m.content) +
      '<div class="meta"><span>⭐ ' + m.score + '</span><span>' + esc(m.ts) + '</span><span>' +
      m.mtype + '</span>' + (m.pinned ? '<span class="tag">📌 PINNED</span>' : '') +
      (m.assoc ? '<span class="tag assoc">🔗 associated</span>' : '') + '</div></div>').join('');
  } catch (e) { $('mres').innerHTML = '<div class="mem" style="color:var(--err)">Error: ' + esc(e.message) + '</div>'; }
}
$('mq').addEventListener('keydown', e => { if (e.key === 'Enter') msearch(); });

async function loadMemStats() {
  try {
    const j = await (await fetch('/api/status')).json();
    const s = j.memory || {};
    const by = s.by_type ? Object.entries(s.by_type).map(([k,v]) => k+':'+v).join(' ') : '';
    $('mstats').innerHTML =
      '<div class="stat"><b>' + (s.total ?? '—') + '</b><span>memories</span></div>' +
      '<div class="stat"><b>' + (s.pinned_facts ?? '—') + '</b><span>pinned facts</span></div>' +
      '<div class="stat"><b>' + (s.links ?? '—') + '</b><span>🔗 links</span></div>' +
      '<div class="stat"><b>' + (s.entities ?? '—') + '</b><span>🕸️ entities</span></div>' +
      '<div class="stat"><b>' + (s.relations ?? '—') + '</b><span>triples</span></div>' +
      '<div class="stat"><b>' + (s.dreams ?? '—') + '</b><span>💤 dreams</span></div>' +
      '<div class="stat" style="grid-column:1/-1"><span>' + by + '</span></div>';
  } catch (e) { $('mstats').innerHTML = '<div class="stat"><b>—</b><span>offline</span></div>'; }
}

/* ===== AGENTS PAGE ===== */
async function loadTasks() {
  $('tasks').textContent = 'Loading…';
  try {
    const j = await (await fetch('/api/tasks')).json();
    $('tasks').textContent = j.ok ? j.text : ('⚠️ ' + (j.error || 'unknown'));
  } catch (e) { $('tasks').textContent = '⚠️ Server offline'; }
  loadUserTasks();
}

async function loadUserTasks() {
  const container = $('userTaskList');
  if (!container) return;
  container.replaceChildren();
  try {
    const response = await fetch('/api/user-tasks');
    const data = await response.json();
    if (!response.ok || !data.ok) throw new Error(data.error || 'Task board unavailable');
    if (!data.tasks.length) {
      container.textContent = 'Abhi koi personal task nahi.';
      return;
    }
    for (const task of data.tasks) {
      const card = document.createElement('article');
      card.className = 'mem';
      const title = document.createElement('b');
      title.textContent = task.title;
      const detail = document.createElement('div');
      detail.className = 'meta';
      detail.textContent = `${task.id} · ${task.priority}` +
        (task.due_date ? ` · due ${task.due_date}` : '');
      card.append(title, detail);
      if (task.description) {
        const description = document.createElement('p');
        description.textContent = task.description;
        card.appendChild(description);
      }
      const controls = document.createElement('div');
      controls.className = 'uifield';
      const status = document.createElement('select');
      status.setAttribute('aria-label', `Status for ${task.title}`);
      for (const [value, label] of [
        ['todo', 'To do'], ['in_progress', 'In progress'], ['done', 'Done']
      ]) {
        const option = new Option(label, value);
        option.selected = value === task.status;
        status.add(option);
      }
      status.onchange = async () => {
        status.disabled = true;
        try {
          const update = await fetch('/api/user-tasks', {
            method:'POST', headers:{'Content-Type':'application/json'},
            body:JSON.stringify({action:'update', id:task.id, status:status.value})
          });
          const result = await update.json();
          if (!update.ok || !result.ok) throw new Error(result.error || 'Task update failed');
          $('userTaskStatus').textContent = 'Task status updated.';
          await loadUserTasks();
        } catch (error) {
          $('userTaskStatus').textContent = 'Task update failed: ' + error.message;
          status.disabled = false;
        }
      };
      controls.appendChild(status);
      card.appendChild(controls);
      container.appendChild(card);
    }
  } catch (error) {
    $('userTaskStatus').textContent = 'Task board error: ' + error.message;
  }
}
$('userTaskAdd').addEventListener('click', async () => {
  const title = $('userTaskTitle').value.trim();
  if (!title) {
    $('userTaskStatus').textContent = 'Task title required hai.';
    return;
  }
  const button = $('userTaskAdd');
  button.disabled = true;
  try {
    const response = await fetch('/api/user-tasks', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body:JSON.stringify({
        action:'add',
        title,
        description:$('userTaskDescription').value.trim(),
        priority:$('userTaskPriority').value,
        due_date:$('userTaskDueDate').value
      })
    });
    const result = await response.json();
    if (!response.ok || !result.ok) throw new Error(result.error || 'Task save failed');
    $('userTaskTitle').value = '';
    $('userTaskDescription').value = '';
    $('userTaskDueDate').value = '';
    $('userTaskStatus').textContent = 'Task saved.';
    await loadUserTasks();
  } catch (error) {
    $('userTaskStatus').textContent = 'Task save failed: ' + error.message;
  } finally {
    button.disabled = false;
  }
});

/* ===== SYSTEM PAGE (WAVE-5 + Phase C) ===== */
let wave5Timer = null;
async function loadWave5() {
  try {
    const j = await (await fetch('/api/wave5')).json();
    if (!j.ok) throw new Error(j.error || 'unknown');
    $('w5-ts').textContent = 'updated ' + j.ts;

    const h = j.health || {};
    const batTxt = h.battery == null ? 'no-batt' : (h.battery + '%' + (h.charging ? ' ⚡' : ' 🔋'));
    $('w5-health').innerHTML =
      '<div class="stat"><b>' + (h.ram ?? '—') + '%</b><span>RAM</span></div>' +
      '<div class="stat"><b>' + (h.disk_free ?? '—') + '%</b><span>DISK FREE</span></div>' +
      '<div class="stat"><b>' + (h.cpu ?? '—') + '%</b><span>CPU</span></div>' +
      '<div class="stat"><b>' + batTxt + '</b><span>BATTERY</span></div>';

    $('w5-quantum').textContent = j.quantum || ('⚠️ ' + (j.quantum_error || 'unknown'));

    const p = j.proactive || {};
    let ph = '<div class="statgrid">' +
      '<div class="stat"><b>' + (p.on ? 'ON' : 'OFF') + '</b><span>WATCHMAN</span></div>' +
      '<div class="stat"><b>' + (p.monitors ?? '—') + '</b><span>MONITORS</span></div>' +
      '<div class="stat"><b>' + (p.sweeps ?? 0) + '</b><span>SWEEPS</span></div>' +
      '<div class="stat"><b>' + (p.events ?? 0) + '</b><span>EVENTS</span></div></div>';
    if (p.last && p.last.length) {
      ph += '<div style="margin-top:10px;font-size:12px;color:var(--dim)">';
      p.last.forEach(e => { ph += '<div>• [' + e.ts + '] <b style="color:var(--acc)">' + e.kind + '</b> — ' + esc(e.msg) + '</div>'; });
      ph += '</div>';
    }
    $('w5-proactive').innerHTML = ph;

    if (j.mood) {
      const m = j.mood;
      $('w5-mood').innerHTML = '<div class="statgrid">' +
        '<div class="stat"><b>' + esc(String(m.mood ?? '?')) + '</b><span>MOOD</span></div>' +
        '<div class="stat"><b>' + esc(String(m.stress ?? '?')) + '</b><span>STRESS</span></div>' +
        '<div class="stat"><b>' + (m.bpm ?? 0) + '</b><span>BPM (rPPG)</span></div>' +
        '<div class="stat"><b>' + Math.round((m.face_ratio ?? 0) * 100) + '%</b><span>FACE TIME</span></div></div>' +
        '<div style="margin-top:8px;font-size:11px;color:var(--dim)">last check: ' + esc(String(m.ts ?? '?')) + ' — numbers only, koi image save nahi hoti</div>';
    } else {
      $('w5-mood').innerHTML = '<div style="font-size:13px;color:var(--dim)">Abhi koi biometric check nahi hua — neeche "Mood check" dabao (webcam chahiye). Privacy: sirf numbers, image save nahi hoti.</div>';
    }

    $('w5-mono').innerHTML = '<div style="font-size:14px">Mode: <b style="color:var(--gold)">' +
      esc(String(j.monologue_mode ?? '?')) + '</b> <span style="font-size:11px;color:var(--dim)">(on = har sawaal pe deep thinking • auto = zaroorat par • off = seedha jawab)</span></div>';

    if (j.llm && j.llm.length) {
      let lh = '<div style="font-size:12px">';
      j.llm.forEach(x => { lh += '<div>• <b style="color:var(--acc)">' + esc(x.p) + '</b> — score ' + x.s + ' (✅' + x.ok + ' / ❌' + x.f + ')</div>'; });
      lh += '</div>';
      $('w5-llm').innerHTML = lh;
    } else {
      $('w5-llm').innerHTML = '<div style="font-size:12px;color:var(--dim)">Ledger khaali — pehle LLM call ke baad scores yahan aayenge.</div>';
    }

    /* WorldScan packs panel (62-item build status) */
    const wsEl = $('w5-worldscan');
    if (wsEl) {
      const ws = j.worldscan || {};
      const pk = Object.keys(ws).filter(k => k !== 'safety_probes');
      if (pk.length) {
        let wh = '<div class="statgrid" style="grid-template-columns:repeat(4,1fr)">';
        pk.forEach(k => {
          const okk = ws[k] === 'registered';
          wh += '<div class="stat"><b style="color:' + (okk ? 'var(--ok,#4ade80)' : 'var(--red,#f87171)') + '">' + (okk ? '✓' : '✗') + '</b><span>' + k + '</span></div>';
        });
        wh += '</div>';
        if (ws.safety_probes) wh += '<div style="margin-top:6px;font-size:11px;color:var(--dim)">safety probes: ' + ws.safety_probes + '/8 active</div>';
        wsEl.innerHTML = wh;
      } else {
        wsEl.innerHTML = '<div style="font-size:12px;color:var(--dim)">WorldScan packs load nahi hue (registry unavailable).</div>';
      }
    }
  } catch (e) {
    $('w5-health').innerHTML = '<div class="stat"><b>—</b><span>offline</span></div>';
  }
  if (wave5Timer) clearInterval(wave5Timer);
  wave5Timer = setInterval(() => { if ($('pg-sys').classList.contains('active')) loadWave5(); }, 10000);
}

/* ===== LIVE PAGE (WAVE-15) ===== */
let liveTimer = null;
async function loadLive() {
  try {
    const j = await (await fetch('/api/live')).json();
    if (!j.ok) throw new Error(j.error || 'unknown');
    $('live-ts').textContent = 'updated ' + j.ts + (j.stopped ? '  •  🛑 STOPPED' : '  •  ▶️ RUNNING');
    // WAVE-16: abhi ka action (ticker)
    const $act = $('live-action');
    if ($act) {
      if (j.action) {
        const b = j.backend || {};
        $act.textContent = '▶️ ' + j.action +
          (b.running !== undefined ? '  | running:' + b.running + ' · queued:' + b.queued : '');
      } else {
        $act.textContent = '💤 abhi koi task RUNNING nahi (ticker har 60s mein)';
      }
    }
    let h = '';
    j.sources.forEach(s => {
      h += '<div class="card" style="margin-bottom:10px"><h3>' + (s.exists ? '🟢 ' : '⚪ ') + esc(s.label) +
           ' <span style="float:right;font-size:10px;color:var(--dim)">' + esc(s.path) + '</span></h3>';
      if (!s.exists) h += '<div style="font-size:12px;color:var(--dim)">abhi koi entry nahi</div>';
      else h += '<pre class="txt" style="max-height:180px;overflow-y:auto">' +
                s.lines.map(esc).join('\n') + '</pre>';
      h += '</div>';
    });
    $('live-feed').innerHTML = h;
  } catch (e) { $('live-feed').innerHTML = '<div class="stat"><b>—</b><span>offline</span></div>'; }
  if (liveTimer) clearInterval(liveTimer);
  liveTimer = setInterval(() => { if ($('pg-live').classList.contains('active')) loadLive(); }, 5000);
}

/* ===== WAVE-16 — LIVE SHOT + MEM DB (lifetime editor) ===== */
function toggleLiveStream() {
  const img = $('live-stream-img');
  const btn = $('liveStreamBtn');
  if (!img || !btn) return;
  if (img.style.display === 'none' || !img.src) {
    img.src = '/api/live-screen.mjpg?t=' + Date.now();
    img.style.display = 'block';
    btn.textContent = '⏹️ Live Stream OFF';
    $('live-shot-msg').textContent = '📺 Live screen stream active';
  } else {
    img.src = '';
    img.style.display = 'none';
    btn.textContent = '📺 Live Screen Stream ON';
    $('live-shot-msg').textContent = 'Live stream band hai';
  }
}
async function shotNow() {
  $('live-shot-msg').textContent = 'screenshot le raha hoon…';
  try {
    const j = await (await fetch('/api/shot')).json();
    if (!j.ok) throw new Error(j.raw || 'browser band hai');
    $('live-shot').src = j.url + '?t=' + Date.now();
    $('live-shot').style.display = 'block';
    $('live-shot-msg').textContent = 'shot aa gaya ✅';
  } catch (e) { $('live-shot-msg').textContent = '⚠️ ' + e.message; }
}
async function shotLatest() {
  try {
    const j = await (await fetch('/api/shot/latest')).json();
    if (!j.ok) throw new Error('koi screenshot nahi pada');
    $('live-shot').src = j.url + '?t=' + Date.now();
    $('live-shot').style.display = 'block';
    $('live-shot-msg').textContent = 'latest shot dikh raha hai';
  } catch (e) { $('live-shot-msg').textContent = '⚠️ ' + e.message; }
}
async function memDBLoad() {
  try {
    const q = encodeURIComponent($('memdb-q').value.trim());
    const j = await (await fetch('/api/memory-records?q=' + q + '&n=20')).json();
    if (!j.ok) throw new Error(j.error || 'unknown');
    let h = '';
    (j.records || []).forEach(r => {
      h += '<div class="card" style="margin-bottom:8px;padding:10px">' +
        '<div style="font-size:11px;color:var(--dim)">' + esc(r.ts) + ' · ' + esc(r.role) +
        ' · ' + esc(r.type) + ' · imp:' + esc(String(r.importance)) +
        ' · conf:' + esc(String(r.confidence)) + ' · id ' + esc(r.id) + '</div>' +
        '<div style="margin-top:4px;white-space:pre-wrap">' + esc(r.content) + '</div>' +
        '<button class="pbtn" style="margin-top:6px" onclick="memDBOpen(\'' + esc(r.id) + '\')">✏️ Edit</button>' +
        '</div>';
    });
    $('memdb-list').innerHTML = h || '<div class="stat"><b>—</b><span>koi record nahi</span></div>';
  } catch (e) { $('memdb-list').innerHTML = '<div class="stat"><b>—</b><span>⚠️ ' + esc(String(e.message)) + '</span></div>'; }
}
function memDBOpen(id) {
  const recs = document.querySelectorAll('#memdb-list .card');
  memDBState.id = id; memDBState.content = '';
  $('memdb-editor').style.display = 'block';
  $('memdb-edit-id').textContent = 'id: ' + id;
  // content id ke through API se full record dobara lo (accurate)
  fetch('/api/memory-records?q=' + encodeURIComponent(id)).then(r => r.json()).then(j => {
    const rec = (j.records || []).find(x => x.id === id);
    $('memdb-content').value = rec ? rec.content : '';
  });
  $('memdb-msg').textContent = '';
}
async function memDBSave() {
  const id = memDBState.id; if (!id) return;
  if (!confirm('Memory edit save karein? (' + id + ')')) return;
  try {
    const j = await (await fetch('/api/memory-records', { method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ action: 'edit', id: id, content: $('memdb-content').value }) })).json();
    $('memdb-msg').textContent = j.ok ? '✅ ' + (j.text || 'saved') : '⚠️ ' + (j.error || '');
  } catch (e) { $('memdb-msg').textContent = '⚠️ ' + e.message; }
}
async function memDBDelete() {
  const id = memDBState.id; if (!id) return;
  if (!confirm('Memory DELETE? (' + id + ')\nYe wapas nahi aata.')) return;
  try {
    const j = await (await fetch('/api/memory-records', { method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ action: 'delete', id: id }) })).json();
    $('memdb-msg').textContent = j.ok ? '🗑️ ' + (j.text || 'deleted') : '⚠️ ' + (j.error || '');
    memDBClose(); memDBLoad();
  } catch (e) { $('memdb-msg').textContent = '⚠️ ' + e.message; }
}
async function memDBConf(v) {
  const id = memDBState.id; if (!id) return;
  try {
    const j = await (await fetch('/api/memory-records', { method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ action: 'confidence', id: id, value: v }) })).json();
    $('memdb-msg').textContent = j.ok ? '⭐ ' + (j.text || '') : '⚠️ ' + (j.error || '');
  } catch (e) { $('memdb-msg').textContent = '⚠️ ' + e.message; }
}
function memDBClose() {
  $('memdb-editor').style.display = 'none'; memDBState.id = null;
}
const memDBState = { id: null };

/* ===== CONTROL PAGE (WAVE-15) ===== */
async function loadCtl() {
  try {
    const j = await (await fetch('/api/memfile')).json();
    const sel = $('mf-name');
    const cur = sel.value;
    sel.innerHTML = (j.files || []).map(f =>
      '<option value="' + esc(f.name) + '">' + esc(f.name) + ' (' + f.size + 'b)</option>').join('');
    if (cur) sel.value = cur;
    if (!sel.value && sel.options.length) sel.selectedIndex = 0;
  } catch (e) {}
  try {
    const p = await (await fetch('/api/perms')).json();
    $('perms-box').innerHTML = '<pre class="txt">' +
      '⚡ AUTONOMOUS L5 : ' + (p.autonomous ? '✅ ON — Zero-Approval (Khod-Mokhtar)' : '🔒 OFF — Manual prompts active') + '\n' +
      '🛑 STOP-SWITCH   : ' + (p.stopped ? '🛑 ON — sab kuch band' : '▶️ OFF — chal raha hai') + '\n\n' +
      esc(p.mukhtar || '') + '\n\n' + esc(p.kill || '') + '\n\n' + esc(p.spend || '') + '</pre>';
  } catch (e) { $('perms-box').innerHTML = '<pre class="txt">⚠️ offline</pre>'; }
}
async function loadMemfile() {
  const name = $('mf-name').value; if (!name) return;
  $('mf-msg').textContent = 'Loading ' + name + '\u2026';
  try {
    const j = await (await fetch('/api/memfile?name=' + encodeURIComponent(name))).json();
    if (!j.ok) throw new Error(j.error || 'unknown');
    $('mf-body').value = j.content;
    $('mf-msg').textContent = name + ' — ' + j.content.length + ' chars' + (j.truncated ? ' (⚠️ sirf pehle 40k chars)' : '') + ' — edit kar ke Save dabao';
  } catch (e) { $('mf-msg').textContent = '⚠️ ' + e.message; }
}
async function saveMemfile() {
  const name = $('mf-name').value; if (!name) return;
  if (!confirm('Save karein?\n\n' + name + '\n(Purana version .bak mein save ho jayega)')) return;
  try {
    const r = await fetch('/api/memfile', { method:'POST',
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify({name:name, content:$('mf-body').value}) });
    const j = await r.json();
    $('mf-msg').textContent = j.ok ? ('✅ Saved — backup: ' + (j.backup || 'n/a')) : ('⚠️ ' + (j.error || 'fail'));
  } catch (e) { $('mf-msg').textContent = '⚠️ ' + e.message; }
}
async function permAction(action, payload) {
  try {
    const r = await fetch('/api/perms', { method:'POST',
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify(Object.assign({action:action}, payload || {})) });
    const j = await r.json();
    alert(j.ok ? (j.text || 'Done') : ('⚠️ ' + (j.error || 'fail')));
  } catch (e) { alert('⚠️ ' + e.message); }
  loadCtl();
}

/* ===== EMPIRE COMMAND CENTER (v7) ===== */
async function loadHeaderKPIs() {
  try {
    const j = await (await fetch('/api/empire-overview')).json();
    if (!j.ok) return;
    if ($('kpi-auto')) {
      $('kpi-auto').textContent = j.stopped ? '🛑 STOPPED' : (j.autonomous ? '⚡ L5 AUTONOMOUS' : '🛡️ MANUAL MODE');
      $('kpi-auto').className = 'kpi-pill ' + (j.stopped ? 'err' : (j.autonomous ? 'ok' : 'warn'));
    }
    if ($('kpi-llm') && j.llm_providers) $('kpi-llm').textContent = '🔑 ' + j.llm_providers + ' LLMs';
    if ($('kpi-tools')) $('kpi-tools').textContent = j.tools_total ? ('🛠️ ' + j.tools_total + ' Tools') : '🛠️ 5,241+ Tools';
  } catch (e) {}
}

function launchEmpireCmd(prefix) {
  document.querySelector('[data-p="pg-chat"]').click();
  inp.value = prefix;
  inp.focus();
}

let empireCatalogLoaded = false;
async function loadEmpire() {
  try {
    const j = await (await fetch('/api/empire-overview')).json();
    if (j.ok) {
      if ($('emp-ts')) $('emp-ts').textContent = 'updated ' + j.ts;
      $('emp-kpis').innerHTML =
        '<div class="stat"><b>' + (j.tools_total || '5,241+') + '</b><span>REGISTERED TOOLS</span></div>' +
        '<div class="stat"><b>' + (j.llm_providers || 13) + '</b><span>LIVE LLMs</span></div>' +
        '<div class="stat"><b style="color:' + (j.autonomous ? 'var(--ok)' : 'var(--gold)') + '">' + (j.autonomous ? 'L5 MAX' : 'MANUAL') + '</b><span>AUTONOMY</span></div>' +
        '<div class="stat"><b>' + (j.projects_count ?? 0) + '</b><span>GENERATED APPS</span></div>' +
        '<div class="stat"><b>' + (j.social_queued ?? 0) + '</b><span>SOCIAL QUEUE</span></div>';
    }
  } catch (e) {}
  if (!empireCatalogLoaded) { searchToolsCatalog(); empireCatalogLoaded = true; }
  loadSubagents();
  loadFinance();
  loadAuditViewer();
}

async function searchToolsCatalog() {
  const list = $('emp-tool-list');
  if (!list) return;
  const q = ($('emp-tool-q')?.value || '').trim();
  const cat = $('emp-tool-cat')?.value || '';
  list.innerHTML = '<div class="stat"><b>…</b><span>loading tools catalog</span></div>';
  try {
    const url = '/api/tools-catalog?q=' + encodeURIComponent(q) + '&cat=' + encodeURIComponent(cat) + '&limit=60';
    const j = await (await fetch(url)).json();
    if (!j.ok) throw new Error(j.error || 'catalog error');
    const sel = $('emp-tool-cat');
    if (sel && sel.options.length <= 1 && j.categories) {
      Object.entries(j.categories).forEach(([name, cnt]) => {
        sel.add(new Option(name + ' (' + cnt + ')', name));
      });
    }
    if ($('emp-tool-count')) $('emp-tool-count').textContent = 'Showing ' + (j.tools?.length || 0) + ' of ' + j.filtered + ' (Total: ' + j.total + ')';
    if ($('kpi-tools') && j.total) $('kpi-tools').textContent = '🛠️ ' + j.total + ' Tools';
    if (!j.tools || !j.tools.length) {
      list.innerHTML = '<div class="stat"><b>0</b><span>Koi tool match nahi hua</span></div>';
      return;
    }
    list.innerHTML = j.tools.map(t =>
      '<div class="tool-item"><div class="tool-item-head"><b>' + esc(t.name) + '</b><span class="tool-cat">' + esc(t.category) + '</span></div>' +
      '<div style="color:var(--dim);line-height:1.4">' + esc(t.desc || 'Registered OKTIMAS capability') + '</div>' +
      (t.params && t.params.length ? '<div class="tool-params">params: ' + esc(t.params.join(', ')) + '</div>' : '') +
      '</div>'
    ).join('');
  } catch (e) {
    list.innerHTML = '<div class="stat"><b>⚠️</b><span>' + esc(e.message) + '</span></div>';
  }
}
if ($('emp-tool-q')) $('emp-tool-q').addEventListener('keydown', e => { if (e.key === 'Enter') searchToolsCatalog(); });
if ($('emp-tool-cat')) $('emp-tool-cat').addEventListener('change', searchToolsCatalog);

async function loadToolHealth() {
  const el = $('emp-health'); if (!el) return;
  el.innerHTML = '<div class="stat"><b>…</b><span>Auditing 5,241+ tools…</span></div>';
  try {
    const j = await (await fetch('/api/tool-health')).json();
    const broken = (j.broken || []);
    el.innerHTML = '<div class="statgrid">' +
      '<div class="stat"><b style="color:var(--ok)">' + (j.healthy ?? 0) + '</b><span>HEALTHY</span></div>' +
      '<div class="stat"><b>' + (j.total ?? 0) + '</b><span>TOTAL</span></div>' +
      '<div class="stat"><b style="color:' + (broken.length ? 'var(--err)' : 'var(--ok)') + '">' + broken.length + '</b><span>BROKEN</span></div></div>' +
      (broken.length ? '<pre class="txt" style="margin-top:8px;max-height:140px;overflow-y:auto">' + broken.slice(0,8).map(b => '• ' + b.name + ': ' + b.reason).join('\n') + '</pre>' : '<div style="margin-top:8px;font-size:12px;color:var(--ok)">✅ All audited tools healthy!</div>');
  } catch (e) { el.innerHTML = '<div class="stat"><b>⚠️</b><span>' + esc(e.message) + '</span></div>'; }
}

async function loadSubagents() {
  const el = $('emp-subagents'); if (!el) return;
  try {
    const j = await (await fetch('/api/subagents')).json();
    if (!j.ok) throw new Error(j.error || 'unavailable');
    const s = j.summary || {};
    const ev = (j.events || []).slice(-6).reverse();
    el.innerHTML = '<pre class="txt" style="max-height:180px;overflow-y:auto">' +
      esc(typeof s === 'string' ? s : JSON.stringify(s, null, 2)) +
      (ev.length ? '\n\nRecent Events:\n' + ev.map(x => '• ' + esc(JSON.stringify(x))).join('\n') : '') + '</pre>';
  } catch (e) { el.innerHTML = '<div class="stat"><b>—</b><span>' + esc(e.message) + '</span></div>'; }
}

async function loadFinance() {
  const el = $('emp-finance'); if (!el) return;
  try {
    const j = await (await fetch('/api/finance')).json();
    if (!j.ok) throw new Error(j.error || 'unavailable');
    const d = j.digest || {};
    el.innerHTML = '<pre class="txt" style="max-height:200px;overflow-y:auto">' +
      'Digest Available: ' + (d.available ? '✅ YES (' + esc(String(d.generated_at || '')) + ')' : '⚪ Not generated yet') + '\n' +
      (d.files && d.files.length ? 'Files: ' + esc(d.files.join(', ')) + '\n\n' : '\n') +
      esc(JSON.stringify(j.dashboard || {}, null, 2).slice(0, 700)) + '</pre>';
  } catch (e) { el.innerHTML = '<div class="stat"><b>—</b><span>' + esc(e.message) + '</span></div>'; }
}

async function loadAuditViewer() {
  const el = $('emp-audit'); if (!el) return;
  try {
    const j = await (await fetch('/api/audit-viewer')).json();
    if (!j.ok) throw new Error(j.error || 'unavailable');
    const entries = (j.entries || []).slice(-12).reverse();
    if (!entries.length) { el.innerHTML = '<div style="font-size:12px;color:var(--dim)">Abhi koi audit entry nahi.</div>'; return; }
    el.innerHTML = entries.map(e =>
      '<div class="mem" style="padding:8px 10px;font-size:12px"><b>' + esc(String(e.act || 'event')) + '</b> · <span style="color:var(--dim)">' + esc(String(e.ts || '')) + '</span>' +
      '<div style="color:var(--dim);margin-top:2px">' + esc(String(e.d || e.raw || '').slice(0, 140)) + '</div></div>'
    ).join('');
  } catch (e) { el.innerHTML = '<div class="stat"><b>—</b><span>' + esc(e.message) + '</span></div>'; }
}

/* ===== boot: saved personalization turant lagao ===== */
loadUI();
loadHeaderKPIs();
setInterval(loadHeaderKPIs, 20000);
initChatSessions();

/* ===== health poll ===== */
setInterval(async () => {
  try { const j = await (await fetch('/health')).json();
    if (st.textContent === 'Offline' || st.textContent === 'Online') {
      st.textContent = j.ok ? 'Online' : 'Error';
      dot.style.background = j.ok ? 'var(--ok)' : 'var(--err)'; }
  } catch (e) { st.textContent = 'Offline'; dot.style.background = 'var(--err)'; }
}, 15000);
</script>
</body>
</html>"""


# ============================================================
# HTTP HANDLER
# ============================================================
class _Handler(BaseHTTPRequestHandler):
    def _headers(self, code=200, ctype="application/json; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.end_headers()

    @staticmethod
    def _lan_allowed(hostname):
        """Private LAN ranges (Hassan ka ghar/wifi) — public internet block."""
        h = (hostname or "").lower()
        if h in {"localhost", "127.0.0.1", "::1"}:
            return True
        if os.getenv("DASHBOARD_ALLOW_LAN", "0").lower() in ("1", "true", "yes"):
            parts = h.split(".")
            if len(parts) == 4 and all(p.isdigit() for p in parts):
                a, b = int(parts[0]), int(parts[1])
                if a == 10 or (a == 192 and b == 168):
                    return True
                if a == 172 and 16 <= b <= 31:
                    return True
        return False

    def _is_local_request(self):
        try:
            host = urlsplit("//" + self.headers.get("Host", ""))
            if not self._lan_allowed(host.hostname):
                return False
            if host.port != self.server.server_port:
                return False

            origin = self.headers.get("Origin")
            if origin:
                parsed_origin = urlsplit(origin)
                if (parsed_origin.scheme != "http"
                        or not self._lan_allowed(parsed_origin.hostname)
                        or parsed_origin.port != self.server.server_port):
                    return False
            return True
        except ValueError:
            return False

    def _send(self, obj, code=200):
        self._headers(code)
        self.wfile.write(json.dumps(obj, ensure_ascii=False).encode("utf-8"))

    def _send_sse(self, event, data):
        payload = f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n".encode("utf-8")
        self.wfile.write(f"{len(payload):X}\r\n".encode("ascii"))
        self.wfile.write(payload)
        self.wfile.write(b"\r\n")
        self.wfile.flush()

    def log_message(self, *a):  # quiet console
        pass

    def do_OPTIONS(self):
        self._headers(405)

    def do_GET(self):
        if not self._is_local_request():
            return self._send({"ok": False, "error": "local access only"}, 403)
        route = urlsplit(self.path).path
        if route in ("/", "/index.html"):
            self._headers(200, "text/html; charset=utf-8")
            self.wfile.write(_HTML.encode("utf-8"))
        elif route == "/api/live-status":
            try:
                from brain import live_screen
                self._send(live_screen.status())
            except Exception as e:
                self._send({"ok": False, "error": str(e)[:200]}, 500)
        elif route == "/health":
            self._send({"ok": True, "port": _PORT,
                        "brain": "ready" if _brain else "lazy"})
        elif route == "/api/live-screen.mjpg":
            # LIVE SCREEN STREAM — screenshot nahi, continuous MJPEG video
            self.protocol_version = "HTTP/1.1"
            from brain import live_screen
            live_screen.start()
            self._headers(200, "multipart/x-mixed-replace; boundary=oktimasframe")
            try:
                for chunk in live_screen.mjpeg_stream():
                    self.wfile.write(chunk)
                    self.wfile.flush()
            except (ConnectionAbortedError, BrokenPipeError, OSError):
                pass  # client closed the stream
            return
        elif route == "/api/screen-frame.jpg":
            from brain import live_screen
            live_screen.start()
            frame = live_screen.capture_frame_jpeg()
            if frame is None:
                return self._send({"ok": False, "error": "capture failed"}, 500)
            self._headers(200, "image/jpeg")
            self.wfile.write(frame)
            return
        elif route == "/live-screen":
            from brain import live_screen
            live_screen.start()
            self._headers(200, "text/html; charset=utf-8")
            self.wfile.write(live_screen.viewer_html().encode("utf-8"))
            return
        elif route == "/api/chat-sessions":
            try:
                from urllib.parse import parse_qs
                from brain.conversation_memory import conversation_memory
                session_id = parse_qs(urlsplit(self.path).query).get("id", [""])[0]
                if session_id:
                    session = conversation_memory.get_dashboard_session(session_id)
                    if session is None:
                        return self._send({"ok": False, "error": "chat session not found"}, 404)
                    self._send({"ok": True, "session": session})
                else:
                    self._send({
                        "ok": True,
                        "sessions": conversation_memory.list_dashboard_sessions(),
                    })
            except Exception as e:
                self._send({"ok": False, "error": str(e)[:200]}, 500)
        elif route.startswith("/api/status"):
            try:
                self._send(_api_status())
            except Exception as e:
                self._send({"ok": False, "error": str(e)[:200]}, 500)
        elif route == "/api/memory" or route.startswith("/api/memory?"):
            try:
                from urllib.parse import urlparse, parse_qs
                q = parse_qs(urlparse(self.path).query).get("q", [""])[0]
                self._send(_api_memory(q))
            except Exception as e:
                self._send({"ok": False, "error": str(e)[:200]}, 500)
        elif route.startswith("/api/tasks"):
            self._send(_api_tasks())
        elif route == "/api/wave5":
            try:
                self._send(_api_wave5())
            except Exception as e:
                self._send({"ok": False, "error": str(e)[:200]}, 500)
        elif route == "/api/approval":
            self._send(_api_pending_approval())
        elif route == "/api/questions":
            from urllib.parse import parse_qs
            session_id = parse_qs(urlsplit(self.path).query).get("session_id", [""])[0]
            if not session_id or len(session_id) > 64:
                return self._send({"ok": False, "error": "valid session_id required"}, 400)
            self._send(_api_pending_questions(session_id))
        elif route == "/api/quick-actions":
            from tools.dashboard_quick_actions import list_actions
            result = list_actions()
            self._send(result, 200 if result["ok"] else 500)
        elif route == "/api/user-tasks":
            from tools.task_board import list_tasks
            result = list_tasks()
            self._send(result, 200 if result["ok"] else 500)
        elif route == "/api/live":
            try:
                from brain.dashboard_extras import api_live
                self._send(api_live())
            except Exception as e:
                self._send({"ok": False, "error": str(e)[:200]}, 500)
        elif route == "/api/tool-health":
            try:
                from roadmap.tool_health import collect_status, fix_loop
                status = collect_status()
                status["fix_plan"] = fix_loop(status)
                self._send(status)
            except Exception as e:
                self._send({"ok": False, "error": str(e)[:200]}, 500)
        elif route == "/api/audit-viewer":
            try:
                from roadmap.audit_viewer import build
                report = build(limit=100)
                entries = report.pop("entries", [])
                self._send({"ok": True, "summary": report, "entries": entries})
            except Exception as e:
                self._send({"ok": False, "error": str(e)[:200]}, 500)
        elif route == "/ui-tool-health":
            try:
                from roadmap.tool_health import collect_status, render_html
                self._headers(200, "text/html; charset=utf-8")
                self.wfile.write(render_html(collect_status()).encode("utf-8"))
            except Exception as e:
                self._send({"ok": False, "error": str(e)[:200]}, 500)
            return
        elif route == "/ui-audit-viewer":
            try:
                from roadmap.audit_viewer import build, render_html
                self._headers(200, "text/html; charset=utf-8")
                self.wfile.write(render_html(build(limit=100)).encode("utf-8"))
            except Exception as e:
                self._send({"ok": False, "error": str(e)[:200]}, 500)
            return
        elif route == "/ui-roadmap":
            self._headers(200, "text/html; charset=utf-8")
            self.wfile.write(
                "<h2>Roadmap Stage-2 panels</h2>"
                "<p><a href='/ui-tool-health'>Tool health + fix loop</a></p>"
                "<p><a href='/ui-audit-viewer'>Audit log viewer</a></p>"
                "<p>JSON: <a href='/api/tool-health'>/api/tool-health</a> · "
                "<a href='/api/audit-viewer'>/api/audit-viewer</a></p>".encode("utf-8"))
            return
        elif route == "/api/shot":
            try:
                from brain.dashboard_extras import api_shot_take
                self._send(api_shot_take())
            except Exception as e:
                self._send({"ok": False, "error": str(e)[:200]}, 500)
        elif route == "/api/shot/latest":
            try:
                from brain.dashboard_extras import api_shot_latest
                self._send(api_shot_latest())
            except Exception as e:
                self._send({"ok": False, "error": str(e)[:200]}, 500)
        elif route.startswith("/api/memory-records"):
            try:
                from urllib.parse import urlparse, parse_qs
                from brain.dashboard_extras import api_mem_records
                qs = parse_qs(urlparse(self.path).query)
                self._send(api_mem_records(
                    q=qs.get("q", [""])[0],
                    n=qs.get("n", ["20"])[0]))
            except Exception as e:
                self._send({"ok": False, "error": str(e)[:200]}, 500)
        elif route == "/api/perms":
            try:
                from brain.dashboard_extras import api_perms
                self._send(api_perms())
            except Exception as e:
                self._send({"ok": False, "error": str(e)[:200]}, 500)
        elif route.startswith("/api/memfile"):
            try:
                from urllib.parse import urlparse, parse_qs
                from brain.dashboard_extras import api_memfile
                qs = parse_qs(urlparse(self.path).query)
                self._send(api_memfile(name=qs.get("name", [""])[0],
                                       do_list="name" not in qs))
            except Exception as e:
                self._send({"ok": False, "error": str(e)[:200]}, 500)
        elif route.startswith("/api/ui"):
            try:
                self._send(_api_ui())
            except Exception as e:
                self._send({"ok": False, "error": str(e)[:200]}, 500)
        elif route.startswith("/api/cellular"):
            try:
                self._send(_api_cellular())
            except Exception as e:
                self._send({"ok": False, "error": str(e)[:200]}, 500)
        elif route == "/api/empire-overview":
            try:
                from brain.dashboard_extras import api_empire_overview
                self._send(api_empire_overview())
            except Exception as e:
                self._send({"ok": False, "error": str(e)[:200]}, 500)
        elif route == "/api/tools-catalog":
            try:
                from urllib.parse import parse_qs
                from brain.dashboard_extras import api_tools_catalog
                qs = parse_qs(urlsplit(self.path).query)
                self._send(api_tools_catalog(
                    q=qs.get("q", [""])[0],
                    cat=qs.get("cat", [""])[0],
                    limit=qs.get("limit", ["60"])[0],
                ))
            except Exception as e:
                self._send({"ok": False, "error": str(e)[:200]}, 500)
        elif route == "/api/skills":
            try:
                from brain import skill_packs
                self._send({"ok": True, "skills": skill_packs.list_skills()})
            except Exception as e:
                self._send({"ok": False, "error": str(e)[:200]}, 500)
        elif route == "/api/subagents":
            try:
                from brain.subagent_tracker import get_tracker, read_events
                self._send({"ok": True, "summary": get_tracker().summary(),
                            "events": read_events(30)})
            except Exception as e:
                self._send({"ok": False, "error": str(e)[:200]}, 500)
        elif route == "/api/finance":
            try:
                from brain.skill_packs import email_intel
                payload = {"ok": True, "dashboard": email_intel.finance_dashboard()}
                try:
                    from brain.finance_digest_pipeline import latest_manifest
                    last = latest_manifest()
                    payload["digest"] = {
                        "available": bool(last.get("ok")),
                        "generated_at": last.get("generated_at"),
                        "out_dir": last.get("out_dir"),
                        "files": [f.get("path") for f in (last.get("files") or [])],
                        "draft": last.get("draft", ""),
                        "dry_run": last.get("dry_run"),
                    }
                except Exception:
                    payload["digest"] = {"available": False}
                self._send(payload)
            except Exception as e:
                self._send({"ok": False, "error": str(e)[:200]}, 500)
        elif route == "/manifest.json":
            self._send(_manifest())
        elif route == "/icon.svg":
            self._headers(200, "image/svg+xml; charset=utf-8")
            self.wfile.write(_ICON_SVG.encode("utf-8"))
        elif route.startswith("/ui-img/"):
            from urllib.parse import unquote
            name = unquote(self.path[len("/ui-img/"):].split("?")[0])
            img = _ui_image_file(name)
            if img is None:
                self._send({"ok": False, "error": "image not found"}, 404)
            else:
                self._headers(200, img[1])
                self.wfile.write(img[0])
        elif route.startswith("/ui-live/"):
            # Live browser screenshot serve (browser_profile/screenshots/)
            from urllib.parse import unquote
            from brain.dashboard_extras import _SHOT_NAME_RE, _SHOTS_DIR
            name = unquote(self.path[len("/ui-live/"):].split("?")[0])
            if not _SHOT_NAME_RE.match(name):
                return self._send({"ok": False, "error": "bad name"}, 400)
            p = os.path.join(_SHOTS_DIR, name)
            if not os.path.isfile(p):
                return self._send({"ok": False, "error": "shot not found"}, 404)
            mime = ("image/png" if name.endswith(".png")
                    else "image/webp" if name.endswith(".webp")
                    else "image/jpeg")
            try:
                with open(p, "rb") as f:
                    blob = f.read()
                self._headers(200, mime)
                self.wfile.write(blob)
            except Exception as e:
                self._send({"ok": False, "error": str(e)[:120]}, 500)
        else:
            self._send({"ok": False, "error": "not found"}, 404)

    def do_POST(self):
        if not self._is_local_request():
            return self._send({"ok": False, "error": "local access only"}, 403)
        try:
            n = int(self.headers.get("Content-Length", 0))
            if n < 0 or n > _MAX_BODY_BYTES:
                return self._send({"ok": False, "error": "request too large"}, 413)
            body = json.loads(self.rfile.read(n) or b"{}")
            if not isinstance(body, dict):
                return self._send({"ok": False, "error": "JSON body must be an object"}, 400)

            if self.path == "/api/chat-sessions":
                from brain.conversation_memory import conversation_memory
                session = conversation_memory.create_dashboard_session()
                self._send({"ok": True, "session": session}, 201)
            elif self.path == "/api/quick-actions":
                from tools.dashboard_quick_actions import (
                    add_action, import_legacy_actions, remove_action,
                )
                action = body.get("action")
                if action == "add":
                    result = add_action(body.get("label"), body.get("command"))
                elif action == "remove":
                    result = remove_action(body.get("id"))
                elif action == "import":
                    result = import_legacy_actions(body.get("actions"))
                else:
                    return self._send({
                        "ok": False, "error": "action must be add or remove",
                    }, 400)
                self._send(result, 200 if result["ok"] else 400)
            elif self.path == "/api/user-tasks":
                from tools.task_board import add_task, update_task
                action = body.get("action")
                if action == "add":
                    result = add_task(
                        body.get("title", ""),
                        body.get("description", ""),
                        body.get("priority", "medium"),
                        body.get("due_date", ""),
                    )
                elif action == "update":
                    result = update_task(
                        body.get("id", ""),
                        status=body.get("status"),
                        priority=body.get("priority"),
                    )
                else:
                    return self._send({
                        "ok": False, "error": "action must be add or update",
                    }, 400)
                self._send(result, 200 if result["ok"] else 400)
            elif self.path in ("/chat", "/chat/stream"):
                msg = str(body.get("message", "")).strip()
                if not msg:
                    return self._send({"ok": False, "error": "empty message"}, 400)
                session_id = body.get("session_id")
                if not isinstance(session_id, str) or not session_id or len(session_id) > 64:
                    return self._send({"ok": False, "error": "valid session_id required"}, 400)
                from brain.conversation_memory import conversation_memory
                if conversation_memory.get_dashboard_session(session_id) is None:
                    return self._send({"ok": False, "error": "chat session not found"}, 404)
                from brain.approval_system import approval_system
                from brain.user_question import request_handler as question_request_handler
                dashboard_question_handler = (
                    lambda question, options: _request_dashboard_question(
                        question, options, session_id
                    )
                )
                with (
                    approval_system.request_handler(_request_dashboard_approval),
                    question_request_handler(dashboard_question_handler),
                    conversation_memory.dashboard_session(session_id),
                ):
                    if self.path == "/chat/stream":
                        self.protocol_version = "HTTP/1.1"
                        self.send_response(200)
                        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
                        self.send_header("Cache-Control", "no-cache, no-transform")
                        self.send_header("X-Accel-Buffering", "no")
                        self.send_header("Transfer-Encoding", "chunked")
                        self.end_headers()
                        try:
                            reply = _get_brain().process(
                                msg, on_chunk=lambda chunk: self._send_sse(
                                    "chunk", {"text": str(chunk)}
                                ),
                            )
                            self._send_sse("done", {"reply": str(reply)})
                        except Exception as e:
                            print(f"[Dashboard] Chat stream failed: {e}")
                            try:
                                self._send_sse("error", {"error": str(e)[:300]})
                            except OSError:
                                pass
                        finally:
                            try:
                                self.wfile.write(b"0\r\n\r\n")
                                self.wfile.flush()
                            except OSError:
                                pass
                    else:
                        reply = _get_brain().process(msg)
                        self._send({"ok": True, "reply": str(reply)})
            elif self.path == "/api/approval/resolve":
                request_id = body.get("id")
                approved = body.get("approved")
                if not isinstance(request_id, str) or not request_id:
                    return self._send({"ok": False, "error": "approval id required"}, 400)
                if not isinstance(approved, bool):
                    return self._send({"ok": False, "error": "approved must be true or false"}, 400)
                if not _resolve_dashboard_approval(request_id, approved):
                    return self._send({"ok": False, "error": "approval request expired or not found"}, 404)
                self._send({"ok": True})
            elif self.path == "/api/questions/resolve":
                request_id = body.get("id")
                option_index = body.get("option_index")
                answer = body.get("answer")
                session_id = body.get("session_id")
                if not isinstance(request_id, str) or not request_id:
                    return self._send({"ok": False, "error": "question id required"}, 400)
                if not isinstance(session_id, str) or not session_id or len(session_id) > 64:
                    return self._send({"ok": False, "error": "valid session_id required"}, 400)
                if answer is not None:
                    if not isinstance(answer, str) or not answer.strip() or len(answer) > 1000:
                        return self._send({
                            "ok": False, "error": "answer must contain 1-1000 characters",
                        }, 400)
                elif (not isinstance(option_index, int)
                      or isinstance(option_index, bool)
                      or option_index < 0):
                    return self._send({"ok": False, "error": "valid option_index required"}, 400)
                if not _resolve_dashboard_question(
                        request_id, option_index, session_id, answer):
                    return self._send({"ok": False, "error": "question expired or option not found"}, 404)
                self._send({"ok": True})
            elif self.path == "/api/memfile":
                from brain.dashboard_extras import api_memfile_save
                self._send(api_memfile_save(body.get("name"),
                                            body.get("content")))
            elif self.path == "/api/memory-records":
                action = str(body.get("action", ""))
                mid = str(body.get("id", "")).strip()
                from brain.dashboard_extras import (api_mem_record_conf,
                                                    api_mem_record_delete,
                                                    api_mem_record_edit)
                if not mid:
                    return self._send({"ok": False, "error": "memory id required"}, 400)
                if action == "edit":
                    content = body.get("content")
                    if not isinstance(content, str) or not content.strip() or len(content) > 20000:
                        return self._send({"ok": False, "error": "content 1-20000 chars"}, 400)
                    self._send(api_mem_record_edit(mid, content))
                elif action == "delete":
                    self._send(api_mem_record_delete(mid))
                elif action == "confidence":
                    self._send(api_mem_record_conf(mid, body.get("value")))
                else:
                    self._send({"ok": False, "error": "action: edit|delete|confidence"}, 400)
            elif self.path == "/api/perms":
                from brain.dashboard_extras import api_perms_action
                self._send(api_perms_action(body.get("action"), body))
            elif self.path == "/api/ui":
                try:
                    ui = _ui_save_patch(body)
                except ValueError as e:
                    return self._send({"ok": False, "error": str(e)}, 400)
                self._send({"ok": True, "ui": ui})
            else:
                self._send({"ok": False, "error": "not found"}, 404)
        except Exception as e:
            self._send({"ok": False, "error": str(e)[:300]}, 500)


# ============================================================
# PUBLIC API
# ============================================================
def _open_window(url):
    """Chrome/Edge --app mode — apni alag window (tabs/address bar ke bagair).
    Nahi mila to default browser fallback."""
    import os
    import subprocess
    for exe in [
        os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%LocalAppData%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"),
        os.path.expandvars(r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"),
    ]:
        if os.path.exists(exe):
            try:
                subprocess.Popen([exe, f"--app={url}"])
                return
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    webbrowser.open(url)


def _wait_port(port, timeout=15.0):
    """Port LISTENING hone tak wait — warna browser 'localhost refused' deta hai."""
    import socket
    import time
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.4):
                return True
        except OSError:
            time.sleep(0.25)
    return False


def _open_when_ready(port):
    """Server ready hote hi app window kholo (background thread — race fix)."""
    def _w():
        _wait_port(port)
        _open_window(f"http://localhost:{port}")
    threading.Thread(target=_w, daemon=True, name="oktimas-open-ui").start()


def _lan_ip():
    """Laptop ka LAN IP — doosre devices (phone/PC, same wifi) ke liye."""
    try:
        import socket as _s
        s = _s.socket(_s.AF_INET, _s.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception as _e:
        return "?"


def _warm_registry_async():
    """Pre-warm tool catalog index in background so Empire tab responds instantly."""
    def _w():
        try:
            from brain.dashboard_extras import _build_tools_index
            _build_tools_index()
        except Exception:
            pass
    threading.Thread(target=_w, daemon=True, name="oktimas-tools-warm").start()


def start_dashboard(port=_PORT, open_browser=False):
    global _server, _thread
    if _server:
        return f"⚠️ Dashboard pehle se chal raha hai — http://localhost:{port}"
    try:
        _server = ThreadingHTTPServer(("0.0.0.0", port), _Handler)
    except OSError:
        _server = None
        return f"❌ Port {port} busy hai — kuch aur chal raha hai?"
    _thread = threading.Thread(target=_server.serve_forever, daemon=True,
                               name="oktimas-dashboard")
    _thread.start()
    _warm_registry_async()
    if open_browser:
        _open_when_ready(port)
    return (f"✅ DASHBOARD LIVE — http://localhost:{port} (laptop tab)\n"
            f"   📡 WEB (LAN): http://{_lan_ip()}:{port} — phone/PC same wifi par\n"
            f"   Chat + Memory + Agents — hands-free voice: \"Hey Oktimas\" bolo")


def stop_dashboard():
    global _server, _thread
    if not _server:
        return "⚠️ Dashboard chal nahi raha"
    _server.shutdown()
    _server.server_close()
    _server, _thread = None, None
    return "✅ Dashboard band ho gaya"


def dashboard_status():
    return (f"🌐 Dashboard: {'✅ LIVE — http://localhost:' + str(_PORT) if _server else '❌ band'}\n"
            f"   Brain: {'ready' if _brain else 'lazy (pehli chat par load)'}")


def run_dashboard_command(text):
    t = text.lower().strip()
    if "stop" in t or "band" in t:
        return stop_dashboard()
    if "status" in t:
        return dashboard_status()
    if "open" in t or "kholo" in t:
        global _server, _thread
        if not _server:
            # server band hai to pehle chalao (warna browser ko localhost refused milta)
            try:
                _server = ThreadingHTTPServer(("0.0.0.0", _PORT), _Handler)
                _thread = threading.Thread(target=_server.serve_forever, daemon=True,
                                           name="oktimas-dashboard")
                _thread.start()
            except OSError:
                _server = None  # koi aur instance shayad 8766 par chal raha hai
        _open_when_ready(_PORT)
        return (f"🌐 http://localhost:{_PORT} — server ready hote hi app window khulega\n"
                f"   (pehle 'localhost refused' isi race ki wajah se aata tha — ab fix)")
    if "start" in t or "chalu" in t or t == "dashboard":
        return start_dashboard(open_browser=True)
    return ("🌐 DASHBOARD commands:\n"
            "  dashboard start — server + browser kholo\n"
            "  dashboard open  — browser kholo\n"
            "  dashboard status\n"
            "  dashboard stop")


if __name__ == "__main__":
    print(start_dashboard(open_browser=True))
    try:
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print(stop_dashboard())
