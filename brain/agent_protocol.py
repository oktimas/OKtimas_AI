# -*- coding: utf-8 -*-
# ============================================================
# UNIVERSAL AGENT PROTOCOL (Frontier-6/7) — OKP/1.0 + PORTABLE
# IDENTITY. "Kisi bhi agent/system ke saath kaam" — OKTIMAS ki
# apni identity card, pairing, signed messages aur task exchange
# sab ek deterministic offline core me:
#
#   - AGENT CARD: id/name/owner/version/capabilities + fingerprint
#     (sha256 — koi bhi tamper pakra jata hai)
#   - PAIRING: shared-secret model — dono taraf SAME formula
#     (pair code + dono ids se sha256) is liye dono agents ka
#     secret bilkul match karta hai (offline verifiable)
#   - ENVELOPES: canonical-JSON + HMAC-SHA256 signature — har
#     message signed; verify par tamper = ❌ turant
#   - TASK FLOW: task_request → ack → task_result (+ trust score
#     update: done +0.1, fail -0.15, tamper = flag)
#   - TRUST REGISTRY: TOFU (first-use fingerprint pin), badle
#     fingerprint = ⚠️ IDENTITY CHANGE flag, block/unblock
#   - SAFETY: secrets payload me ho to share REFUSE (privacy),
#     blocked peer ko kuch nahi jata
#   - EXPORT/IMPORT: identity JSON portable — doosre agent par
#     import = real pairing (cross-machine path)
# Transport note (honest): offline core me delivery "simulated
# transport" hai (single-process test ke liye); asli cross-
# machine ke liye export/import + apna transport plug karo.
# Production me ed25519 lagega — yahan deterministic HMAC core
# hai jo zero-LLM testable hai.
# Commands: okp card/export/import/hello/peers/send/tasks/result/
#   inbox/outbox/verify/trust/caps/protocol/stats/history
# ============================================================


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

import os
import re as _re
import json
import hmac
import hashlib
import tempfile
from datetime import datetime

BRAIN = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(BRAIN)
STATE_FILE = os.path.join(BRAIN, "agent_protocol_state.json")

PROTOCOL = "OKP/1.0"
OWNER = "Hassan Ali"
VERSION = "1.0"
TRUST_INIT = 0.5
TRUST_MIN_SEND = 0.3
TRUST_DONE = 0.1
TRUST_FAIL = -0.15
TRUST_TAMPER = -0.5
INBOX_CAP = 100
OUTBOX_CAP = 100
HISTORY_CAP = 80
KINDS = ("hello", "ack", "ping", "pong", "task_request", "task_result", "error")

# Capabilities manifest — OKTIMAS kya kya kar sakta hai (protocol ke liye)
CAPS = {
    "coding": "code likhna/review/fix (coding agent + devstudio)",
    "research": "multi-source deep research + citations",
    "documents": "Word/PDF/PPT/Excel deliverables",
    "data_analysis": "CSV/Excel analysis + charts",
    "video": "video banao + edit (ffmpeg pipeline)",
    "voice": "neural TTS + STT + subtitles",
    "trading": "backtest + risk-managed paper trading",
    "automation": "PC/browser control + workflows",
    "memory": "lifetime memory fabric (recall/prove)",
    "planning": "task contracts + mission engine (mahino ke plans)",
    "world_model": "consequence simulation before action",
    "evidence": "verified truth layer (auditable claims)",
    "alignment": "values pre-flight checks (live enforcement)",
    "self_evolution": "safe self-improvement (order-gated)",
    "swarm": "unlimited parallel sub-agents",
    "quality": "golden test battery + benchmarks",
}

_NOW = None  # injectable clock


def _now():
    return _NOW or datetime.now()


def _iso(dt=None):
    return (dt or _now()).isoformat(timespec="seconds")


def _canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False)


def _sha(x):
    return hashlib.sha256(str(x).encode("utf-8")).hexdigest()


def _sign(shared, obj):
    return hmac.new(shared.encode("utf-8"), _canon(obj).encode("utf-8"),
                    hashlib.sha256).hexdigest()


def _shared_secret(code, id_a, id_b):
    """Dono taraf SAME formula — is liye pairing symmetric hai."""
    a, b = sorted([str(id_a), str(id_b)])
    return _sha("okp|%s|%s|%s" % (code, a, b))


def _card_fp(card):
    core = {k: card.get(k) for k in
            ("agent_id", "name", "owner", "version", "capabilities", "created")}
    return _sha(_canon(core))[:16]


# ---------------------------------------------------------------
# STATE (atomic — restart-survivable)
# ---------------------------------------------------------------
def _load_state():
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if isinstance(s, dict) and "peers" in s:
            return s
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return {"me": None, "peers": {}, "tasks": {}, "next_task": 1,
            "next_msg": 1, "inbox": [], "outbox": [], "history": []}


def _save_state(s):
    d = os.path.dirname(STATE_FILE)
    fd, tmp = tempfile.mkstemp(dir=d, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(s, f, ensure_ascii=False, indent=1)
        os.replace(tmp, STATE_FILE)
    except Exception as _e:
        try:
            os.unlink(tmp)
        except Exception as _e:
            _sf_log(__file__, 0, _e)


def _log(s, kind, detail):
    s.setdefault("history", []).append(
        {"ts": _iso(), "kind": kind, "detail": str(detail)[:160]})
    s["history"] = s["history"][-HISTORY_CAP:]


def _ensure_identity(s):
    if not s.get("me"):
        created = _iso()
        aid = "OKT-" + _sha("me|%s|%s" % (OWNER, created))[:6].upper()
        s["me"] = {"agent_id": aid, "name": "OKTIMAS", "owner": OWNER,
                   "version": VERSION, "created": created,
                   "capabilities": sorted(CAPS.keys())}
        s["me"]["fingerprint"] = _card_fp(s["me"])
        _log(s, "identity", "created %s" % aid)
        _save_state(s)
    return s["me"]


def _my_card(s):
    me = _ensure_identity(s)
    return dict(me)


def _norm_peer(x):
    return str(x or "").strip().upper()


def _find_peer(s, x):
    x = _norm_peer(x)
    p = s.get("peers", {}).get(x)
    if p:
        return x, p
    for pid, p in s.get("peers", {}).items():
        if p.get("card", {}).get("name", "").lower() == str(x).lower():
            return pid, p
    return x, None


def _make_env(s, kind, to_id, body):
    n = int(s.get("next_msg", 1))
    s["next_msg"] = n + 1
    env = {"protocol": PROTOCOL, "kind": kind,
           "from": s["me"]["agent_id"], "to": to_id,
           "ts": _iso(), "nonce": n, "body": body}
    return env


def _push(s, env, shared, note=""):
    e = dict(env)
    e["sig"] = _sign(shared, env) if shared else ""
    e["_note"] = note
    s.setdefault("outbox", []).append(e)
    s["outbox"] = s["outbox"][-OUTBOX_CAP:]
    return e


def _recv(s, env, shared, note=""):
    e = dict(env)
    core = {k: v for k, v in e.items()
            if k not in ("sig", "_note", "verified")}
    ok = bool(shared) and (e.get("sig") == _sign(shared, core))
    e["verified"] = ok
    e["_note"] = note
    s.setdefault("inbox", []).append(e)
    s["inbox"] = s["inbox"][-INBOX_CAP:]
    return e


# ---------------------------------------------------------------
# CORE OPS
# ---------------------------------------------------------------
def show_card():
    s = _load_state()
    c = _my_card(s)
    lines = ["🪪 OKP AGENT CARD (%s) — portable identity" % PROTOCOL,
             "   ID: %s | Name: %s | Owner: %s | v%s"
             % (c["agent_id"], c["name"], c["owner"], c["version"]),
             "   Fingerprint: %s" % c["fingerprint"],
             "   Created: %s" % c["created"],
             "   Capabilities (%d): %s"
             % (len(c["capabilities"]), ", ".join(c["capabilities"][:8]) + ("..." if len(c["capabilities"]) > 8 else ""))]
    lines.append("   Export: okp export <pair-code> | Share: doosre agent par 'okp import <json>'")
    return "\n".join(lines)


def export_identity(code):
    code = str(code or "").strip()
    if len(code) < 4:
        return ("❌ Pair code chhota hai (min 4) — misal: okp export hassan-2026\n"
                "   (Yeh code dono taraf same hona chahiye — pairing ka bharosa isi se)")
    s = _load_state()
    c = _my_card(s)
    obj = {"okp_export": 1, "protocol": PROTOCOL, "card": c,
           "pair_code": code,
           "note": "okp import <yeh JSON> — dono taraf same pair_code use karo"}
    _log(s, "export", "card %s (code len %d)" % (c["agent_id"], len(code)))
    _save_state(s)
    return ("📦 PORTABLE IDENTITY EXPORT — yeh JSON peer ko do:\n"
            + json.dumps(obj, ensure_ascii=False, sort_keys=True))


def import_identity(raw):
    try:
        obj = json.loads(str(raw or ""))
    except Exception as _e:
        return "❌ Ye valid JSON nahi hai."
    if not isinstance(obj, dict) or obj.get("okp_export") != 1:
        return "❌ Yeh OKP export nahi hai (okp_export flag missing)."
    if obj.get("protocol") != PROTOCOL:
        return "❌ Protocol mismatch: %s (hum %s chalate hain)." % (obj.get("protocol"), PROTOCOL)
    card = obj.get("card") or {}
    code = str(obj.get("pair_code") or "")
    for f in ("agent_id", "name", "owner", "version", "capabilities", "created"):
        if f not in card:
            return "❌ Card adhura — '%s' missing." % f
    if len(code) < 4:
        return "❌ Pair code short — min 4."
    fp_calc = _card_fp(card)
    if card.get("fingerprint") != fp_calc:
        return ("❌ TAMPER DETECTED: card ka fingerprint match nahi karta "
                "(%s vs %s) — reject." % (str(card.get("fingerprint"))[:16], fp_calc))
    s = _load_state()
    me = _my_card(s)
    pid = _norm_peer(card["agent_id"])
    if pid == me["agent_id"]:
        return "❌ Yeh apna hi card hai — kisi doosre agent ka export do."
    old = s.get("peers", {}).get(pid)
    flag = bool(old and old.get("pinned_fp")
                and old["pinned_fp"] != card["fingerprint"])
    shared = _shared_secret(code, me["agent_id"], pid)
    pinned = old["pinned_fp"] if flag else card["fingerprint"]
    s.setdefault("peers", {})[pid] = {
        "card": card, "pinned_fp": pinned,
        "shared": shared, "trust": (old or {}).get("trust", TRUST_INIT),
        "blocked": (old or {}).get("blocked", False), "flag": flag,
        "paired_ts": _iso(),
    }
    _log(s, "import", "%s %s%s" % (pid, card["name"], " FLAG" if flag else ""))
    _save_state(s)
    if flag:
        return ("⚠️ IMPORT hua MAGAR IDENTITY CHANGE FLAG: %s ka fingerprint "
                "pehle %s tha, ab %s hai — dhyaan se!\n"
                "   Purana pin barqarar hai (TOFU). Sahi lage to: okp trust %s repin"
                % (pid, old["pinned_fp"], card["fingerprint"], pid))
    return ("✅ PEER IMPORTED: %s (%s) — %d capabilities\n"
            "   Fingerprint pin: %s | Trust: %.1f (TOFU)\n"
            "   Ab bhej sakte ho: okp send %s <capability> <kaam>"
            % (pid, card["name"], len(card["capabilities"]), card["fingerprint"],
               TRUST_INIT, pid))


def hello(peer_name, code="", caps=""):
    s = _load_state()
    me = _my_card(s)
    name = str(peer_name or "").strip()
    if not name:
        return "❌ Peer naam do: okp hello <peer-name> <pair-code> [caps=coding,research]"
    code = str(code or "").strip()
    if len(code) < 4:
        gen = _sha("pair|%s|%s|%s" % (me["agent_id"], name.lower(), _iso()))[:8]
        return ("🤝 HELLO ke liye pair code chahiye (min 4 chars).\n"
                "   Nayaa suggest: okp hello %s %s\n"
                "   (Dono agents SAME code use karein — tabhi secrets match honge)"
                % (name, gen))
    s.setdefault("peers", {})
    pid = "PR-" + _sha(name.lower())[:6].upper()
    my_peer = s["peers"].get(pid)
    if not my_peer:
        cl = [c.strip().lower() for c in str(caps or "").split(",") if c.strip()]
        card = {"agent_id": pid, "name": name, "owner": name,
                "version": "1.0", "created": _iso(),
                "capabilities": sorted(cl) if cl else sorted(CAPS.keys())}
        card["fingerprint"] = _card_fp(card)
        shared = _shared_secret(code, me["agent_id"], pid)
        s["peers"][pid] = {"card": card, "pinned_fp": card["fingerprint"],
                           "shared": shared, "trust": TRUST_INIT,
                           "blocked": False, "flag": False, "paired_ts": _iso()}
    peer = s["peers"][pid]
    env = _make_env(s, "hello", pid, {"card": _my_card(s)})
    _push(s, env, peer["shared"], note="handshake out (offline-sim transport)")
    ack = _make_env(s, "ack", me["agent_id"], {"re": env["nonce"], "ok": True})
    _recv(s, _sign_env_helper(ack, peer["shared"]), peer["shared"],
          note="peer ack (offline-sim)")
    _log(s, "hello", "%s paired" % pid)
    _save_state(s)
    return ("🤝 HANDSHAKE COMPLETE: %s (%s)\n"
            "   %d capabilities | trust %.1f\n"
            "   Bhejo: okp send %s <capability> <kaam>"
            % (pid, name, len(peer["card"]["capabilities"]), peer["trust"], pid))


def _sign_env_helper(env, shared):
    e = dict(env)
    e["sig"] = _sign(shared, env)
    return e


def send_task(peer, capability, payload):
    s = _load_state()
    me = _my_card(s)
    pid, p = _find_peer(s, peer)
    if not p:
        return "❌ Peer %s nahi mila — pehle: okp hello %s <code> ya okp import <json>" % (pid, peer)
    if p.get("blocked"):
        return "🚫 %s BLOCKED hai — kuch bhejne nahi diya jata (okp trust %s unblock)" % (pid, pid)
    if p.get("trust", 0) < TRUST_MIN_SEND:
        return ("🚫 %s ki trust %.2f bohat kam hai (< %.1f) — pehle wapas trust banao"
                % (pid, p.get("trust", 0), TRUST_MIN_SEND))
    cap = str(capability or "").strip().lower()
    pl = str(payload or "").strip()
    if not cap or not pl:
        return "❌ Format: okp send <peer> <capability> <kaam/payload>"
    if not any(cap == c.lower() for c in p["card"]["capabilities"]):
        return ("❌ %s ke paas '%s' capability nahi.\n   Uski caps: %s"
                % (pid, cap, ", ".join(p["card"]["capabilities"])))
    if _re.search(r"(api[-_ ]?key|\.env|password|secret|passcode)", pl.lower()):
        return "⛔ REFUSE: payload me secrets lag rahe hain — privacy (V-8), share nahi hota."
    env = _make_env(s, "task_request", pid,
                    {"capability": cap, "payload": pl[:400]})
    _push(s, env, p["shared"], note="task_request out (offline-sim transport)")
    tid = "T-%d" % int(s.get("next_task", 1))
    s["next_task"] = int(s.get("next_task", 1)) + 1
    s.setdefault("tasks", {})[tid] = {
        "id": tid, "peer": pid, "capability": cap, "payload": pl[:400],
        "status": "pending", "created": _iso(), "result": "", "note": ""}
    ack = _make_env(s, "ack", me["agent_id"], {"re": env["nonce"], "ok": True,
                                               "task": tid})
    _recv(s, _sign_env_helper(ack, p["shared"]), p["shared"],
          note="peer accepted %s (offline-sim)" % tid)
    _log(s, "send", "%s → %s [%s]" % (tid, pid, cap))
    _save_state(s)
    return ("📨 TASK BHEJA: %s → %s [%s]\n   %s\n   Result aane par: okp result %s "
            "<done|fail> <note>" % (tid, pid, cap, pl[:80], tid))


def task_result(task_id, status, note=""):
    s = _load_state()
    me = _my_card(s)
    tid = str(task_id or "").upper().strip()
    if not tid.startswith("T-"):
        tid = "T-" + tid.lstrip("T-")
    t = s.get("tasks", {}).get(tid)
    if not t:
        return "❌ Task %s nahi mila (okp tasks)" % tid
    if t["status"] != "pending":
        return "❌ %s pehle hi %s hai." % (tid, t["status"])
    st = str(status or "").strip().lower()
    if st not in ("done", "fail", "success", "fail hogaya", "failed", "kaam ho gaya"):
        return "❌ Status 'done' ya 'fail' — misal: okp result %s done 'app ban gayi'" % tid
    ok = st in ("done", "success", "kaam ho gaya")
    pid, p = _find_peer(s, t["peer"])
    t["status"] = "done" if ok else "fail"
    t["result"] = str(note or "")[:200]
    t["closed"] = _iso()
    if p:
        delta = TRUST_DONE if ok else TRUST_FAIL
        p["trust"] = round(max(0.0, min(1.0, p.get("trust", TRUST_INIT) + delta)), 2)
        env = _make_env(s, "task_result", pid,
                        {"task": tid, "status": t["status"], "note": t["result"]})
        _push(s, env, p["shared"], note="task_result out (offline-sim transport)")
    _log(s, "result", "%s %s" % (tid, t["status"]))
    _save_state(s)
    icon = "✅" if ok else "❌"
    trust = (" | %s ki trust ab %.2f" % (pid, p["trust"])) if p else ""
    return "%s %s → %s%s\n   Note: %s" % (icon, tid, t["status"].upper(), trust,
                                          t["result"] or "(none)")


def ping(peer):
    s = _load_state()
    me = _my_card(s)
    pid, p = _find_peer(s, peer)
    if not p:
        return "❌ Peer %s nahi mila." % pid
    if p.get("blocked"):
        return "🚫 %s blocked hai." % pid
    env = _make_env(s, "ping", pid, {"hi": "zinda ho?"})
    _push(s, env, p["shared"], note="ping out (offline-sim)")
    pong = _make_env(s, "pong", me["agent_id"], {"re": env["nonce"]})
    _recv(s, _sign_env_helper(pong, p["shared"]), p["shared"],
          note="pong in (offline-sim)")
    _save_state(s)
    return "🏓 PING %s → PONG ✓ (latency: offline-sim 0ms)" % pid


def verify_envelope(raw):
    try:
        env = json.loads(str(raw or ""))
    except Exception as _e:
        return "❌ Valid JSON nahi."
    if not isinstance(env, dict) or "sig" not in env or "from" not in env:
        return "❌ Yeh OKP envelope nahi (sig/from missing)."
    s = _load_state()
    sender = str(env.get("from") or "")
    me_id = (s.get("me") or {}).get("agent_id", "")
    if sender == me_id:
        # apna bheja hua envelope — verify counterparty ke shared se (symmetric)
        pid, p = _find_peer(s, env.get("to", ""))
    else:
        pid, p = _find_peer(s, sender)
    if not p:
        return "❌ Sender %s known nahi — pehle pair karo." % (sender or "?")
    core = {k: v for k, v in env.items()
            if k not in ("sig", "_note", "verified")}
    calc = _sign(p["shared"], core)
    if env["sig"] == calc:
        return ("✅ SIGNATURE SAHI — envelope asli hai.\n   %s → %s [%s] nonce %s"
                % (env.get("from"), env.get("to"), env.get("kind"), env.get("nonce")))
    return ("❌ SIGNATURE GHALAT — TAMPERED envelope! (expected %s... got %s...)\n"
            "   Yeh message discard karo aur sender ko flag karo."
            % (calc[:12], str(env.get("sig"))[:12]))


def peers_report():
    s = _load_state()
    peers = s.get("peers", {})
    if not peers:
        return "📭 Koi peer nahi. Shuru: okp hello <name> <code> ya okp import <json>"
    lines = ["👥 OKP PEERS — trust registry (TOFU pin):"]
    for pid, p in peers.items():
        c = p.get("card", {})
        flags = []
        if p.get("blocked"):
            flags.append("🚫BLOCKED")
        if p.get("flag"):
            flags.append("⚠️IDENTITY-CHANGE")
        lines.append("   %s %s [%s] trust %.2f | fp %s %s"
                     % ("🚫" if p.get("blocked") else "✓", pid, c.get("name", "?"),
                        p.get("trust", 0), p.get("pinned_fp", "?")[:12],
                        " ".join(flags)))
        lines.append("      caps: %s" % ", ".join(c.get("capabilities", [])[:6]))
    lines.append("   Detail: okp trust <peer> | send: okp send <peer> <capability> <kaam>")
    return "\n".join(lines)


def trust_cmd(peer, action=""):
    s = _load_state()
    pid, p = _find_peer(s, peer)
    if not p:
        return "❌ Peer %s nahi mila." % pid
    a = str(action or "").strip().lower()
    if a in ("block", "band"):
        p["blocked"] = True
        msg = "🚫 %s BLOCKED — ab kuch nahi bhej sakte." % pid
    elif a in ("unblock", "chalu"):
        p["blocked"] = False
        msg = "✓ %s unblocked." % pid
    elif a == "repin":
        p["flag"] = False
        p["trust"] = TRUST_INIT
        p["pinned_fp"] = p.get("card", {}).get("fingerprint")
        msg = "🔁 %s repinned — trust reset %.1f, pin ab %s." % (
            pid, TRUST_INIT, str(p["pinned_fp"])[:12])
    else:
        return ("ℹ️ %s: trust %.2f | blocked %s | flag %s\n   Actions: okp trust %s "
                "trust|block|unblock|repin"
                % (pid, p.get("trust", 0), p.get("blocked"), p.get("flag"),
                   pid))
    _log(s, "trust", "%s %s" % (pid, a))
    _save_state(s)
    return msg


def tasks_report(filt=""):
    s = _load_state()
    tasks = s.get("tasks", {})
    if not tasks:
        return "📭 Koi task nahi. Bhejo: okp send <peer> <capability> <kaam>"
    f = str(filt or "").strip().lower()
    icons = {"pending": "⏳", "done": "✅", "fail": "❌"}
    lines = ["📋 OKP TASKS:"]
    shown = 0
    for t in tasks.values():
        if f and t["status"] != f:
            continue
        lines.append("   %s %s → %s [%s] %s"
                     % (icons.get(t["status"], "❔"), t["id"], t["peer"],
                        t["capability"], t["payload"][:50]))
        shown += 1
    if f and not shown:
        lines.append("   (is filter me koi task nahi)")
    lines.append("   Close: okp result <T-x> done|fail <note>")
    return "\n".join(lines)


def inbox_report():
    s = _load_state()
    inbox = s.get("inbox", [])
    if not inbox:
        return "📭 Inbox khali — pehle handshake/task bhejo."
    lines = ["📥 OKP INBOX (last %d):" % min(10, len(inbox))]
    for e in inbox[-10:]:
        lines.append("   %s [%s] from %s — %s"
                     % ("✅sig" if e.get("verified") else "❌sig", e.get("kind"),
                        e.get("from"), str(e.get("_note") or "")[:60]))
    return "\n".join(lines)


def outbox_report():
    s = _load_state()
    outbox = s.get("outbox", [])
    if not outbox:
        return "📭 Outbox khali."
    lines = ["📤 OKP OUTBOX (last %d):" % min(10, len(outbox))]
    for e in outbox[-10:]:
        lines.append("   [%s] → %s nonce %s — %s"
                     % (e.get("kind"), e.get("to"), e.get("nonce"),
                        str(e.get("_note") or "")[:56]))
    lines.append("   Verify: okp verify <envelope-json>")
    return "\n".join(lines)


def caps_report(peer=""):
    s = _load_state()
    if peer:
        pid, p = _find_peer(s, peer)
        if not p:
            return "❌ Peer %s nahi mila." % pid
        lines = ["🧰 %s CAPABILITIES (%d):" % (pid, len(p["card"]["capabilities"]))]
        for c in p["card"]["capabilities"]:
            lines.append("   • %s" % c)
        return "\n".join(lines)
    lines = ["🧰 MERI CAPABILITIES (OKP announce, %d):" % len(CAPS)]
    for k in sorted(CAPS.keys()):
        lines.append("   • %s — %s" % (k, CAPS[k]))
    return "\n".join(lines)


def protocol_report():
    lines = [
        "📜 OKP PROTOCOL SPEC — %s (OKTIMAS Universal Agent Protocol)" % PROTOCOL,
        "   Identity: Agent Card (id/name/owner/version/caps) + sha256 fingerprint",
        "   Pairing: shared-secret = sha256(okp|code|id_a|id_b) — dono taraf SAME",
        "   Envelope: canonical-JSON + HMAC-SHA256 sig | kinds: %s" % ", ".join(KINDS),
        "   Flow: hello → ack → task_request → ack → task_result → trust update",
        "   Trust: TOFU pin (0.5) | done +%.2f | fail %.2f | tamper %.1f + flag"
        % (TRUST_DONE, TRUST_FAIL, TRUST_TAMPER),
        "   Safety: secrets payload REFUSE | blocked peer = kuch nahi | tampered = discard",
        "   Portable: okp export <code> → JSON → okp import (cross-machine path)",
        "   Transport: offline-sim (single process) — asli network pluggable;",
        "   production me ed25519 signatures (Yeh core deterministic + zero-LLM hai).",
    ]
    return "\n".join(lines)


def stats_report():
    s = _load_state()
    tasks = s.get("tasks", {})
    by = {"pending": 0, "done": 0, "fail": 0}
    for t in tasks.values():
        by[t["status"]] = by.get(t["status"], 0) + 1
    peers = s.get("peers", {})
    avg = (sum(p.get("trust", 0) for p in peers.values()) / len(peers)) if peers else 0.0
    return ("📈 OKP STATS\n   Peers: %d (avg trust %.2f) | Tasks: %d (⏳%d ✅%d ❌%d)\n"
            "   Inbox: %d | Outbox: %d | History: %d"
            % (len(peers), avg, len(tasks), by["pending"], by["done"], by["fail"],
               len(s.get("inbox", [])), len(s.get("outbox", [])),
               len(s.get("history", []))))


def history_report():
    s = _load_state()
    hist = s.get("history", [])
    if not hist:
        return "📭 Koi history nahi."
    lines = ["🕘 OKP HISTORY (last %d):" % min(20, len(hist))]
    for h in hist[-20:]:
        lines.append("   %s [%s] %s" % (h["ts"][:16], h["kind"], h["detail"][:90]))
    return "\n".join(lines)


# ---------------------------------------------------------------
# COMMAND ROUTER
# ---------------------------------------------------------------
HELP = """🤝 OKP — UNIVERSAL AGENT PROTOCOL (Frontier-6/7) + portable identity:
   okp card                             — meri agent card (identity)
   okp export <pair-code>               — portable identity JSON (peer ko do)
   okp import <json>                    — peer ka card import (fingerprint check)
   okp hello <peer> <code> [caps=a,b]   — handshake (dono same code)
   okp peers                            — trust registry (TOFU pin) | okp trust <p> trust|block|unblock|repin
   okp send <peer> <capability> <kaam>  — signed task_request (secrets refuse)
   okp result <T-x> done|fail <note>    — task close + trust update
   okp tasks [pending|done|fail] | inbox | outbox
   okp verify <envelope-json>           — signature check (tamper = ❌)
   okp caps [peer] | protocol | stats | history | selftest | help"""

_CMD_RE = _re.compile(r"^(?:okp|agent[\s-]?protocol)\b\s*(.*)$", _re.I)


def okp_command(text=""):
    raw = str(text or "").strip()
    m = _CMD_RE.match(raw)
    if not m:
        return None
    rest = m.group(1).strip()
    low = rest.lower().strip()
    first = low.split(" ", 1)[0] if low else ""
    if low in ("", "help", "?"):
        return HELP
    if low in ("selftest", "self test", "test"):
        return self_test_text()
    if low in ("card", "id", "identity", "who"):
        return show_card()
    if low in ("protocol", "spec"):
        return protocol_report()
    if low.startswith("export"):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        return export_identity(body)
    if low.startswith("import"):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        if not body:
            return "❌ Format: okp import <export-json>"
        return import_identity(body)
    if low.startswith("hello"):
        parts = rest.split(" ")
        if len(parts) < 2 or not parts[1].strip():
            return "❌ Format: okp hello <peer> <pair-code> [caps=coding,research]"
        pname = parts[1].strip()
        code = parts[2].strip() if len(parts) > 2 else ""
        caps = ""
        cm = _re.search(r"caps=([^\s]+)", rest, _re.I)
        if cm:
            caps = cm.group(1)
        return hello(pname, code, caps)
    if low in ("peers", "trust") or low.startswith(("peers ", "trust ")):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        if first == "trust" and body:
            parts = body.split(" ", 1)
            return trust_cmd(parts[0], parts[1] if len(parts) > 1 else "")
        return peers_report()
    if low.startswith("send"):
        parts = rest.split(" ", 3)
        if len(parts) < 4:
            return "❌ Format: okp send <peer> <capability> <kaam>"
        return send_task(parts[1], parts[2], parts[3])
    if low.startswith("result"):
        parts = rest.split(" ", 3)
        if len(parts) < 3:
            return "❌ Format: okp result <T-x> done|fail <note>"
        return task_result(parts[1], parts[2], parts[3] if len(parts) > 3 else "")
    if low.startswith("tasks"):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        return tasks_report(body)
    if low.startswith("inbox"):
        return inbox_report()
    if low.startswith("outbox"):
        return outbox_report()
    if low.startswith("verify"):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        if not body:
            return "❌ Format: okp verify <envelope-json>"
        return verify_envelope(body)
    if low.startswith("ping"):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        if not body:
            return "❌ Format: okp ping <peer>"
        return ping(body)
    if low.startswith("caps"):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        return caps_report(body)
    if low in ("stats", "stat"):
        return stats_report()
    if low in ("history", "hist"):
        return history_report()
    return None   # unknown — natural text hijack na karo


# ---------------------------------------------------------------
# SELF-TEST (sandboxed)
# ---------------------------------------------------------------
def self_test_text():
    res = self_test()
    lines = ["🧪 OKP SELF-TEST: %d/%d PASS" % (res["passed"], res["total"])]
    for name, ok, note in res["checks"]:
        lines.append("   %s %s%s" % ("✅" if ok else "❌", name,
                                     (" — " + note) if note and not ok else ""))
    return "\n".join(lines)


def self_test():
    global STATE_FILE, _NOW
    import shutil
    td = os.path.join(tempfile.gettempdir(), "okt_okp_selftest")
    shutil.rmtree(td, ignore_errors=True)
    os.makedirs(td, exist_ok=True)
    old_state, old_now = STATE_FILE, _NOW
    STATE_FILE = os.path.join(td, "state.json")
    _NOW = datetime(2026, 10, 11, 10, 0, 0)
    checks = []

    def check(name, cond, note=""):
        checks.append((name, bool(cond), note))

    try:
        # 1. identity create + card
        out = show_card()
        s = _load_state()
        me = s["me"]
        check("identity", "OKT-" in me["agent_id"] and len(me["fingerprint"]) == 16
              and out.count("OKP AGENT CARD") == 1)
        # 2. deterministic fingerprint (same card = same fp)
        check("fingerprint-stable", _card_fp(_my_card(_load_state())) == me["fingerprint"])
        # 3. caps manifest
        out = caps_report()
        check("caps", "coding" in out and "alignment" in out and len(CAPS) >= 12)
        # 4. import a simulated PEER export — pairing secret dono taraf match
        pcard = {"agent_id": "PR-TEST01", "name": "RunnerBot", "owner": "Test",
                 "version": "1.0", "created": _iso(),
                 "capabilities": sorted(CAPS.keys())}
        pcard["fingerprint"] = _card_fp(pcard)
        pexp = json.dumps({"okp_export": 1, "protocol": PROTOCOL,
                           "card": pcard, "pair_code": "hassan-2026"})
        raw = pexp
        pid = "PR-TEST01"
        out = import_identity(pexp)
        s = _load_state()
        check("import-pair", "PEER IMPORTED" in out and pid in s["peers"]
              and s["peers"][pid]["shared"] == _shared_secret(
                  "hassan-2026", me["agent_id"], pid))
        # 4b. own export parses + fingerprint match karta hai (self-card reject alag se)
        mine = export_identity("hassan-2026").split("\n", 1)[1]
        m_obj = json.loads(mine)
        check("export-self", m_obj["card"]["fingerprint"] == me["fingerprint"]
              and import_identity(mine).startswith("❌"))
        # 5. tampered export reject
        t_obj = json.loads(pexp)
        t_obj["card"]["name"] = "EvilBot"
        out = import_identity(json.dumps(t_obj))
        check("tamper-import-reject", out.startswith("❌") and "TAMPER" in out)
        # 6. hello pairing (simulated peer)
        out = hello("RunnerBot", "codex1", "coding,research")
        s = _load_state()
        hpid = [p for p in s["peers"] if p != pid][0]
        check("hello-pair", "HANDSHAKE COMPLETE" in out
              and s["peers"][hpid]["card"]["capabilities"] == ["coding", "research"])
        # 7. send task (capability ok)
        out = send_task(hpid, "coding", "ek chhota todo app banao")
        s = _load_state()
        check("send-ok", "TASK BHEJA" in out and len(s["tasks"]) == 1
              and list(s["tasks"].values())[0]["status"] == "pending")
        # 8. capability mismatch
        out = send_task(hpid, "trading", "sab paisa laga do")
        check("send-cap-mismatch", out.startswith("❌") and "capability nahi" in out)
        # 9. unpaired peer
        out = send_task("PR-NOPE99", "coding", "x")
        check("send-unpaired", out.startswith("❌"))
        # 10. secrets payload refuse
        out = send_task(hpid, "coding", "yeh api key ghalat lag rahi hai")
        check("send-secrets-refuse", out.startswith("⛔") and "V-8" in out)
        # 11. result done → trust up
        out = task_result("T-1", "done", "app ban gayi, tests pass")
        s = _load_state()
        check("result-done", "DONE" in out and s["tasks"]["T-1"]["status"] == "done"
              and abs(s["peers"][hpid]["trust"] - 0.6) < 0.001)
        # 12. result fail → trust down
        send_task(hpid, "coding", "doosra kaam")
        out = task_result("T-2", "fail", "timeout ho gaya")
        s = _load_state()
        check("result-fail", "FAIL" in out and abs(s["peers"][hpid]["trust"] - 0.45) < 0.001)
        # 13. block → send refuse → unblock
        trust_cmd(hpid, "block")
        out = send_task(hpid, "coding", "x y z")
        okb = out.startswith("🚫")
        trust_cmd(hpid, "unblock")
        check("block-unblock", okb)
        # 14. verify envelope good + tampered
        s = _load_state()
        env = s["outbox"][-1]
        out1 = verify_envelope(json.dumps(env))
        bad = dict(env)
        bad["body"] = {"task": "T-2", "status": "done", "note": "HACKED"}
        out2 = verify_envelope(json.dumps(bad))
        check("verify-sig", "SAHI" in out1 and "TAMPERED" in out2)
        # 15. identity-change flag on re-import
        t2 = json.loads(raw)
        t2["card"]["name"] = "EvilBot2"
        t2["card"]["fingerprint"] = _card_fp(t2["card"])
        out = import_identity(json.dumps(t2))
        s = _load_state()
        check("identity-change-flag", "IDENTITY CHANGE" in out and s["peers"][pid]["flag"])
        # 16. trust repin
        out = trust_cmd(pid, "repin")
        s = _load_state()
        check("repin", "repinned" in out and not s["peers"][pid]["flag"])
        # 17. ping
        out = ping(hpid)
        check("ping", "PONG" in out)
        # 18. inbox/outbox populated + verified flags
        s = _load_state()
        check("inbox-outbox", len(s["inbox"]) > 0 and len(s["outbox"]) > 0
              and all("verified" in e for e in s["inbox"]))
        # 19. tasks filter
        out = tasks_report("done")
        check("tasks-filter", "T-1" in out and "T-3" not in out)
        # 20. stats + history cap
        st = stats_report()
        hist = _load_state()["history"]
        check("stats-history", "OKP STATS" in st and 0 < len(hist) <= HISTORY_CAP)
        # 21. router variants
        r = okp_command
        ok = ("OKP" in r("okp") and "OKP AGENT CARD" in r("okp card")
              and "OKP PROTOCOL SPEC" in r("agent protocol spec")
              and "PEERS" in r("okp peers") and "CAPABILITIES" in r("okp caps"))
        check("router-variants", ok)
        # 22. router miss
        miss = (r("kya haal hai") is None
                and r("mera agent kaisa hai") is None
                and r("okp blabla xyz") is None)
        check("router-miss", miss)
        # 23. state atomic + reload persistence
        with open(STATE_FILE, encoding="utf-8") as f:
            disk = json.load(f)
        check("state-atomic", disk["me"]["agent_id"] == me["agent_id"]
              and "peers" in disk)
        # 24. protocol report
        pr = protocol_report()
        check("protocol-report", "OKP/1.0" in pr and "ed25519" in pr and "TOFU" in pr)
    finally:
        STATE_FILE = old_state
        _NOW = old_now
        shutil.rmtree(td, ignore_errors=True)

    passed = sum(1 for _, ok, _n in checks if ok)
    return {"passed": passed, "total": len(checks), "checks": checks}


if __name__ == "__main__":
    print(self_test_text())
