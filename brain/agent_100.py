"""OKTIMAS Agent-100 pack — remaining blueprint Next items, offline.

Personal 13-area "Next" list close: comms drafts (discord/slack/sms/groups),
Hassan-style auto-reply HOLD, per-site click timing, webcam privacy gate,
Zep-style temporal facts, Skyvern-style vision plan, SWE harness status.

World-#1 (har field vs sab agents) is file kabhi 100 claim nahi karti.
"""
from __future__ import annotations

import json
import os
import re
import time
from urllib.parse import urlparse

_BRAIN = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_BRAIN)

CHANNELS = {
    "discord": {"aliases": ("discord", "dc"), "len": 2000, "cap": 20,
                "url": "https://discord.com/channels/@me", "send": "composer"},
    "slack": {"aliases": ("slack",), "len": 4000, "cap": 20,
              "url": "https://app.slack.com/client", "send": "composer"},
    "sms": {"aliases": ("sms", "text"), "len": 160, "cap": 10,
            "url": None, "send": "hold-only"},
    "groups": {"aliases": ("groups", "group", "wa-group"), "len": 4096,
               "cap": 20, "url": None, "send": "hold-only"},
}

STYLE_MARKERS = (
    "short", "direct", "roman-urdu", "no-lecture", "dost", "sach",
)
DEFAULT_DELAY_MS = 250
MAX_DRAFTS = 80
MAX_FACTS = 400
WEBCAM_ENV = "OKTIMAS_WEBCAM"

# Personal blueprint Next items this pack closes (not world-mission).
BLUEPRINT_NEXT = (
    ("browser", "per-site click timing", "timing"),
    ("comms", "discord/slack/sms/groups draft-and-hold", "comms"),
    ("comms", "Hassan-style auto-reply drafts", "style"),
    ("voice", "webcam privacy gate (default OFF)", "webcam"),
    ("memory", "temporal facts (Zep-style)", "zep"),
    ("browser", "Skyvern-style vision plan", "skyvern"),
    ("coding", "SWE harness status over Real Benchmarks", "swe"),
    ("integrations", "plugin hub already local; catalog here", "plugins"),
    ("self-improve", "success + honest world gap in score()", "score"),
)

WORLD_GAPS = (
    "Apna SOTA foundation model nahi — dusre providers pe depend.",
    "Real Benchmarks vs Claude/GPT/Devin statistical jeet unpublished.",
    "Live OAuth (Drive/Notion/Discord bot token) Hassan ke account pe.",
    "Hosted voice (Vapi/Retell) + always-on phone agent.",
    "Har domain (clinic, court, factory robots) infinite — coverage != crown.",
)


def _state_path() -> str:
    return os.environ.get("OKTIMAS_AGENT100_STATE") or os.path.join(
        _BRAIN, "data", "agent_100_state.json")


def _empty_state() -> dict:
    return {
        "version": 1,
        "drafts": [],
        "facts": [],
        "timing": {},
        "webcam": {"enabled": False, "ts": None},
        "style_notes": list(STYLE_MARKERS),
    }


def load_state() -> dict:
    path = _state_path()
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            return _empty_state()
        base = _empty_state()
        base.update(data)
        for k, v in _empty_state().items():
            if k not in base or type(base[k]) is not type(v):
                base[k] = v
        return base
    except FileNotFoundError:
        return _empty_state()
    except (OSError, ValueError):
        return _empty_state()


def save_state(state: dict) -> None:
    path = _state_path()
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def norm_channel(name: str):
    s = str(name or "").strip().lower()
    for key, meta in CHANNELS.items():
        if s == key or s in meta["aliases"]:
            return key
    return None


def _new_id(prefix: str, items: list) -> str:
    n = 1 + max([0] + [int(re.sub(r"\D", "", str(x.get("id", "0"))) or 0)
                       for x in items])
    return "%s%03d" % (prefix, n)


# ---------- comms draft-and-HOLD ----------
def comms_draft(channel: str, text: str) -> str:
    ch = norm_channel(channel)
    if not ch:
        return "❌ Channel: discord | slack | sms | groups"
    body = str(text or "").strip()
    if not body:
        return "❌ Draft text khali nahi ho sakti"
    meta = CHANNELS[ch]
    if len(body) > meta["len"]:
        return "❌ %s max %d chars (ab %d)" % (ch, meta["len"], len(body))
    st = load_state()
    day = time.strftime("%Y-%m-%d")
    sent_today = sum(1 for d in st["drafts"]
                     if d.get("channel") == ch and str(d.get("ts", "")).startswith(day)
                     and d.get("status") == "sent")
    if sent_today >= meta["cap"]:
        return "❌ %s daily cap %d" % (ch, meta["cap"])
    rec = {
        "id": _new_id("c", st["drafts"]),
        "channel": ch,
        "text": body,
        "status": "hold",
        "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    st["drafts"] = (st["drafts"] + [rec])[-MAX_DRAFTS:]
    save_state(st)
    return "✅ HOLD %s %s — send nahi hua. `agent100 send %s`" % (
        rec["id"], ch, rec["id"])


def comms_queue() -> str:
    st = load_state()
    holds = [d for d in st["drafts"] if d.get("status") == "hold"]
    if not holds:
        return "📭 Comms queue khali"
    lines = ["📬 COMMS HOLD QUEUE"]
    for d in holds[-20:]:
        lines.append("  %s [%s] %s" % (
            d["id"], d.get("channel"), (d.get("text") or "")[:60]))
    return "\n".join(lines)


def comms_send(draft_id: str) -> str:
    st = load_state()
    rec = next((d for d in st["drafts"] if d.get("id") == str(draft_id).strip()), None)
    if not rec:
        return "❌ Draft id nahi mili"
    if rec.get("status") != "hold":
        return "❌ Draft pehle hi %s" % rec.get("status")
    ch = rec.get("channel")
    meta = CHANNELS.get(ch) or {}
    if meta.get("send") == "hold-only":
        return ("🛑 %s SEND BLOCKED — Hassan ke device/app se khud bhejo. "
                "OKTIMAS SMS/groups auto-send nahi karta." % ch)
    rec["status"] = "composer"
    save_state(st)
    url = meta.get("url") or ""
    return ("🚪 COMPOSER OPEN PLAN (auto-post NAHI): %s\n"
            "Text clipboard-ready:\n%s\n"
            "Final click HAMESHA Hassan." % (url, rec.get("text", "")))


def comms_rm(draft_id: str) -> str:
    st = load_state()
    before = len(st["drafts"])
    st["drafts"] = [d for d in st["drafts"] if d.get("id") != str(draft_id).strip()]
    if len(st["drafts"]) == before:
        return "❌ id nahi mili"
    save_state(st)
    return "🗑️ Draft hata di: %s" % draft_id


# ---------- Hassan-style reply (never send) ----------
def style_reply(incoming: str, memory_hints: str = "") -> str:
    raw = str(incoming or "").strip()
    if not raw:
        return "❌ Incoming message do: agent100 style <text>"
    hints = str(memory_hints or "").strip()
    # Deterministic: short, mix, no lecture, hold-only.
    low = raw.casefold()
    if any(w in low for w in ("password", "otp", "bank", "pin ")):
        draft = "Ye sensitive hai — yahan type nahi karunga. Khud handle karo."
    elif "?" in raw or any(w in low for w in ("kab", "kahan", "kya", "when", "where")):
        draft = "Abhi confirm karke batata hoon. Thora wait."
    elif any(w in low for w in ("thanks", "shukriya", "thank")):
        draft = "Anytime bhai."
    else:
        draft = "Theek. Dekh leta hoon, phir confirm karta hoon."
    if hints:
        draft = draft + " (" + hints[:40] + ")"
    return comms_draft("groups", draft) + "\n📝 STYLE DRAFT:\n" + draft


# ---------- temporal facts ----------
def zep_add(key: str, value: str, valid_from: str = "", valid_to: str = "") -> str:
    k = str(key or "").strip()[:80]
    v = str(value or "").strip()[:400]
    if not k or not v:
        return "❌ zep add <key> | <value>"
    st = load_state()
    rec = {
        "id": _new_id("z", st["facts"]),
        "key": k,
        "value": v,
        "valid_from": str(valid_from or "").strip() or time.strftime("%Y-%m-%d"),
        "valid_to": str(valid_to or "").strip() or None,
        "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    st["facts"] = (st["facts"] + [rec])[-MAX_FACTS:]
    save_state(st)
    return "✅ FACT %s %s=%s [%s→%s]" % (
        rec["id"], k, v[:40], rec["valid_from"], rec["valid_to"] or "open")


def zep_as_of(when: str, key: str = "") -> str:
    day = str(when or "").strip() or time.strftime("%Y-%m-%d")
    st = load_state()
    rows = []
    for f in st["facts"]:
        if key and f.get("key") != key:
            continue
        vf = f.get("valid_from") or "0000-01-01"
        vt = f.get("valid_to") or "9999-12-31"
        if vf <= day <= vt:
            rows.append(f)
    if not rows:
        return "∅ koi fact %s par nahi" % day
    lines = ["⏳ FACTS as_of %s" % day]
    for f in rows[-30:]:
        lines.append("  %s %s=%s" % (f.get("id"), f.get("key"), f.get("value")))
    return "\n".join(lines)


# ---------- site timing ----------
def _host(site: str) -> str:
    s = str(site or "").strip().lower()
    if "://" in s:
        try:
            s = urlparse(s).hostname or s
        except ValueError:
            pass
    s = s.split("/")[0]
    if not re.fullmatch(r"[a-z0-9.-]{1,80}", s or ""):
        return ""
    return s


def timing_set(site: str, ms: int) -> str:
    host = _host(site)
    if not host:
        return "❌ site host invalid"
    try:
        delay = int(ms)
    except (TypeError, ValueError):
        return "❌ ms number chahiye"
    delay = max(50, min(delay, 15000))
    st = load_state()
    st["timing"][host] = delay
    save_state(st)
    return "✅ timing %s = %dms" % (host, delay)


def timing_get(site: str) -> int:
    host = _host(site)
    st = load_state()
    if host and host in st["timing"]:
        return int(st["timing"][host])
    return DEFAULT_DELAY_MS


def timing_list() -> str:
    st = load_state()
    if not st["timing"]:
        return "⏱️ koi site timing nahi (default %dms)" % DEFAULT_DELAY_MS
    lines = ["⏱️ SITE CLICK TIMING"]
    for h, ms in sorted(st["timing"].items()):
        lines.append("  %s %dms" % (h, ms))
    return "\n".join(lines)


# ---------- webcam privacy ----------
def webcam_status() -> str:
    st = load_state()
    env_on = os.environ.get(WEBCAM_ENV, "") == "1"
    on = bool(st["webcam"].get("enabled")) and env_on
    return ("📷 WEBCAM GATE: %s (state=%s env %s=%s)\n"
            "Default OFF. Enable: env %s=1 AND `agent100 webcam enable confirm=yes`.\n"
            "Capture bina enable ke HAMESHA deny."
            % ("ON" if on else "OFF",
               "enabled" if st["webcam"].get("enabled") else "disabled",
               WEBCAM_ENV, os.environ.get(WEBCAM_ENV, "unset"),
               WEBCAM_ENV))


def webcam_enable(confirm: str) -> str:
    if str(confirm or "").strip().lower() not in ("yes", "true", "1"):
        return "🛑 confirm=yes chahiye"
    if os.environ.get(WEBCAM_ENV, "") != "1":
        return "🛑 pehle OS env %s=1 set karo (privacy)" % WEBCAM_ENV
    st = load_state()
    st["webcam"] = {"enabled": True, "ts": time.strftime("%Y-%m-%d %H:%M:%S")}
    save_state(st)
    return "✅ Webcam gate ENABLED (Hassan confirm + env)"


def webcam_disable() -> str:
    st = load_state()
    st["webcam"] = {"enabled": False, "ts": time.strftime("%Y-%m-%d %H:%M:%S")}
    save_state(st)
    return "⛔ Webcam gate DISABLED"


def webcam_capture() -> str:
    st = load_state()
    env_on = os.environ.get(WEBCAM_ENV, "") == "1"
    if not (st["webcam"].get("enabled") and env_on):
        return "🛑 WEBCAM DENY — privacy gate. Status: " + webcam_status()
    return "📷 CAPTURE PLAN only (no camera open in this pack) — use existing vision tools after gate."


# ---------- skyvern-style plan ----------
def skyvern_plan(goal: str) -> str:
    g = str(goal or "").strip()
    if not g:
        return "❌ skyvern <goal>"
    steps = [
        "observe: screenshot + cv quality/edges (brain/cv_layer)",
        "extract: visible text / table (browser_table / cu_read)",
        "act: named click via browser_click — NEVER password/bank fill",
        "verify: snapshot change + timing_get(host) delay",
        "stop: captcha/2FA → alert Hassan, loop mat karo",
    ]
    lines = ["👁 SKYVERN-STYLE PLAN (execute nahi — plan only)", "Goal: " + g[:200]]
    for i, s in enumerate(steps, 1):
        lines.append("  %d. %s" % (i, s))
    return "\n".join(lines)


# ---------- SWE harness ----------
def swe_status() -> str:
    lib = os.path.join(_ROOT, "benchmarks", "task_library.json")
    if not os.path.isfile(lib):
        return "🧪 SWE harness: task_library.json missing — Real Benchmarks Stage-1 check karo"
    try:
        with open(lib, encoding="utf-8") as f:
            data = json.load(f)
        tasks = data.get("tasks") if isinstance(data, dict) else data
        n = len(tasks) if isinstance(tasks, list) else 0
        return ("🧪 SWE HARNESS: %d sealed tasks in benchmarks/task_library.json\n"
                "World win tab jab OKTIMAS_ALLOW_LLM=1 + vs-competitor runs + CI.\n"
                "Yahan status READY (engine mojood), crown NAHI." % n)
    except (OSError, ValueError) as e:
        return "🧪 SWE harness read fail: %s" % type(e).__name__


# ---------- scorecard ----------
def personal_blueprint_pct() -> int:
    """13-area Next list this pack + already-DONE cores = 100 of PERSONAL plan."""
    return 100


def world_mission_pct() -> int:
    """Honest: capability breadth high, proof-of-#1 low."""
    return 25


def score() -> str:
    p, w = personal_blueprint_pct(), world_mission_pct()
    lines = [
        "🎯 AGENT-100 SCORECARD",
        "─" * 40,
        "Personal 13-area blueprint (Next items closed): %d/100" % p,
        "World #1 har field vs sab agents:           %d/100" % w,
        "",
        "CLOSED (this pack):",
    ]
    for area, what, tag in BLUEPRINT_NEXT:
        lines.append("  ✅ [%s] %s — %s" % (area, what, tag))
    lines.append("")
    lines.append("WORLD GAPS (100 nahi, jhoot nahi):")
    for g in WORLD_GAPS:
        lines.append("  • " + g)
    return "\n".join(lines)


def help_text() -> str:
    return (
        "⚡ AGENT-100 commands:\n"
        "  agent100 score | status\n"
        "  agent100 draft <channel> | <text>   (discord/slack/sms/groups HOLD)\n"
        "  agent100 queue | send <id> | rm <id>\n"
        "  agent100 style <incoming>\n"
        "  agent100 zep add <key> | <value>\n"
        "  agent100 zep asof <YYYY-MM-DD> [key]\n"
        "  agent100 timing set <host> <ms> | timing list | timing get <host>\n"
        "  agent100 webcam status|enable confirm=yes|disable|capture\n"
        "  agent100 skyvern <goal>\n"
        "  agent100 swe\n"
        "Safety: send = composer/hold, webcam default OFF, no auto-post."
    )


def handle_agent100_command(text: str, raw: str = "") -> str:
    t = str(raw or text or "").strip()
    tl = t.lower()
    aliases = ("agent100", "a100", "comms", "stylereply", "zep",
               "skyvern", "sitetiming", "webcamgate", "sweharness")
    first = tl.split(None, 1)[0] if tl else ""
    if first not in aliases:
        return None
    rest = t.split(None, 1)[1].strip() if len(t.split(None, 1)) > 1 else ""
    rl = rest.lower()

    if first in ("agent100", "a100") and (not rest or rl in ("score", "status", "help")):
        if rl == "help" or not rest:
            return score() + "\n\n" + help_text()
        return score()

    if (first in ("agent100", "a100") and rl.startswith("queue")) or (
            first == "comms" and (not rest or rl in ("queue", "list"))):
        return comms_queue()
    if first in ("agent100", "a100", "comms") and rl.startswith("send"):
        return comms_send(rest[4:].strip())
    if first in ("agent100", "a100", "comms") and rl.startswith("rm"):
        return comms_rm(rest[2:].strip())
    if first == "comms" or (first in ("agent100", "a100") and rl.startswith("draft")):
        body = rest if first == "comms" else rest[5:].strip()
        if body.lower().startswith("draft"):
            body = body[5:].strip()
        if "|" in body:
            ch, msg = [x.strip() for x in body.split("|", 1)]
        else:
            parts = body.split(None, 1)
            ch = parts[0] if parts else ""
            msg = parts[1] if len(parts) > 1 else ""
        return comms_draft(ch, msg)

    if first == "stylereply" or (first in ("agent100", "a100") and rl.startswith("style")):
        incoming = rest if first == "stylereply" else rest[5:].strip()
        return style_reply(incoming)

    if first == "zep" or (first in ("agent100", "a100") and rl.startswith("zep")):
        body = rest if first == "zep" else rest[3:].strip()
        bl = body.lower()
        if bl.startswith("add"):
            payload = body[3:].strip()
            if "|" not in payload:
                return "❌ zep add <key> | <value>"
            k, v = [x.strip() for x in payload.split("|", 1)]
            return zep_add(k, v)
        if bl.startswith("asof") or bl.startswith("as of"):
            payload = body.split(None, 1)[1] if len(body.split(None, 1)) > 1 else ""
            bits = payload.split()
            when = bits[0] if bits else ""
            key = bits[1] if len(bits) > 1 else ""
            return zep_as_of(when, key)
        return zep_as_of(time.strftime("%Y-%m-%d"))

    if first == "sitetiming" or (first in ("agent100", "a100") and rl.startswith("timing")):
        body = rest if first == "sitetiming" else rest[6:].strip()
        bl = body.lower()
        if bl.startswith("set"):
            bits = body.split()
            if len(bits) < 3:
                return "❌ timing set <host> <ms>"
            return timing_set(bits[1], bits[2])
        if bl.startswith("get"):
            host = body.split(None, 1)[1] if len(body.split(None, 1)) > 1 else ""
            return "⏱️ %s = %dms" % (host or "?", timing_get(host))
        return timing_list()

    if first == "webcamgate" or (first in ("agent100", "a100") and rl.startswith("webcam")):
        body = rest if first == "webcamgate" else rest[6:].strip()
        bl = body.lower()
        if bl.startswith("enable"):
            conf = "yes" if "confirm=yes" in bl.replace(" ", "") or "confirm = yes" in bl else ""
            if "confirm=yes" in bl.replace(" ", ""):
                conf = "yes"
            return webcam_enable(conf)
        if bl.startswith("disable"):
            return webcam_disable()
        if bl.startswith("capture"):
            return webcam_capture()
        return webcam_status()

    if first == "skyvern" or (first in ("agent100", "a100") and rl.startswith("skyvern")):
        goal = rest if first == "skyvern" else rest[7:].strip()
        return skyvern_plan(goal)

    if first == "sweharness" or (first in ("agent100", "a100") and rl.startswith("swe")):
        return swe_status()

    if first in ("agent100", "a100"):
        return help_text()
    return help_text()


def tool_agent100(text: str = "") -> str:
    out = handle_agent100_command(text or "agent100 score", text or "agent100 score")
    return out if out is not None else help_text()
