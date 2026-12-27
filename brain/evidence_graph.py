# -*- coding: utf-8 -*-
# ============================================================
# EVIDENCE GRAPH (Frontier-5) — VERIFIED TRUTH LAYER
# "har major conclusion ki evidence chain" — OKTIMAS jo bhi
# bara dawa kare (bug mila / file aisi hai / price itni hai /
# ye code theek hai / yeh faisla sahi hai), us dawa ke peeche
# ki poori daleel zanjir machine-checkable ho.
#
# Rules (honest by construction, 100% offline zero-LLM):
#   - Saboot sirf 6 qism ke: tool_run / doc / web / human /
#     memory / inference (LLM nateeja — parents ke bina NAHI)
#   - "Proven" sirf tab jab DIRECT strong primary (tool_run/doc)
#     ho + confidence >= 0.8 + koi tazad nahi. Sirf LLM ki baat
#     ya sirf insaan ki baat = supported (proven nahi).
#   - Inference ki confidence = min(parents) * 0.9 (zanjir
#     jitni lambi, bharosa utna kam — depth cap 8)
#   - Koi tazad (dispute) mile to status disputed + confidence
#     aadhi — chupke se nahi, likha jata hai
#   - Puranay web/memory saboot (30 din+) = STALE flag
#   - Accepted/Rejected = Hassan ka faisla (locked, audit me
#     hamesha dikhta hai — kisne kab kya kaha)
# Commands: evidence new/list/status/add/verify/chain/dispute/
#   resolve/stale/audit/search/stats/history/selftest
# ============================================================
import os
import re as _re
import json
import tempfile
from datetime import datetime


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


BRAIN = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(BRAIN)
STATE_FILE = os.path.join(BRAIN, "evidence_graph_state.json")

E_BASE = {"tool_run": 0.90, "doc": 0.85, "human": 0.90,
          "web": 0.70, "memory": 0.80, "inference": 0.50}
STRONG = ("tool_run", "doc")          # proven ke liye direct strong chahiye
PRIMARY = ("tool_run", "doc", "web", "human", "memory")
E_TYPES = tuple(E_BASE.keys())
STALE_DAYS = 30
DEPTH_CAP = 8
CAP = 0.99
HISTORY_CAP = 80

_NOW = None  # injectable clock (offline staleness testing)


def _now():
    return _NOW or datetime.now()


def _iso(dt=None):
    return (dt or _now()).isoformat(timespec="seconds")


def _parse_dt(s):
    try:
        return datetime.fromisoformat(str(s))
    except Exception as _e:
        return None


# ---------------------------------------------------------------
# STATE (atomic — restart-survivable)
# ---------------------------------------------------------------
def _load_state():
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if isinstance(s, dict) and "claims" in s:
            return s
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return {"next_claim": 1, "next_ev": 1, "claims": {},
            "evidence": {}, "history": []}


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


def _norm_cid(x):
    x = str(x or "").upper().strip()
    m = _re.match(r"^(?:C-?)?(\d+)$", x)
    return "C-%03d" % int(m.group(1)) if m else x


def _norm_eid(x):
    x = str(x or "").upper().strip()
    m = _re.match(r"^(?:E-?)?(\d+)$", x)
    return "E-%d" % int(m.group(1)) if m else x


def _find_claim(s, cid):
    return s.get("claims", {}).get(_norm_cid(cid))


# ---------------------------------------------------------------
# CONFIDENCE MATH (deterministic, honest)
# ---------------------------------------------------------------
def _conf(ev, s, depth=0, memo=None):
    """Evidence node ki asli confidence. Inference = min(parents)*0.9."""
    memo = memo if memo is not None else {}
    eid = ev["id"]
    if eid in memo:
        return memo[eid]
    if depth > DEPTH_CAP:
        return 0.0
    if ev["type"] == "inference":
        ps = [p for p in ev.get("parents", []) if p in s.get("evidence", {})]
        if not ps:
            val = 0.0
        else:
            val = min(_conf(s["evidence"][p], s, depth + 1, memo) for p in ps) * 0.9
    else:
        val = E_BASE.get(ev["type"], 0.0)
    memo[eid] = val
    return val


def _ancestry_primary(ev, s, seen=None, depth=0):
    """Kya is node ki zanjir zameen (primary source) tak jati hai?"""
    seen = seen if seen is not None else set()
    if ev["id"] in seen or depth > DEPTH_CAP + 2:
        return False
    seen.add(ev["id"])
    if ev["type"] in PRIMARY:
        return True
    return any(_ancestry_primary(s["evidence"][p], s, seen, depth + 1)
               for p in ev.get("parents", []) if p in s.get("evidence", {}))


def verify_claim(cid, save=True):
    """Recompute status + confidence — honest verdict, koi chhupawa nahi."""
    s = _load_state()
    c = _find_claim(s, cid)
    if not c:
        return "❌ Claim %s nahi mila." % _norm_cid(cid)
    if c["status"] in ("accepted", "rejected"):
        return ("🔒 %s pehle hi %s ho chuka (Hassan ka faisla, locked).\n"
                "   Chain: evidence chain %s" % (c["id"], c["status"].upper(), c["id"]))
    ids = c.get("evidence", [])
    nodes = [s["evidence"][i] for i in ids if i in s.get("evidence", {})]
    supports = [n for n in nodes if n.get("role", "support") == "support"]
    contradicts = [n for n in nodes if n.get("role") == "contradict"]
    # supports ki combined confidence (noisy-OR, cap 0.99)
    confs = sorted((_conf(n, s) for n in supports), reverse=True)
    comb = 0.0
    for cf in confs:
        comb = comb + cf * (1 - comb)
    comb = min(CAP, comb)
    has_primary = any(_ancestry_primary(n, s) for n in supports)
    direct_strong = any(n["type"] in STRONG and _conf(n, s) >= 0.8 for n in supports)
    stale = []
    for n in nodes:
        if n["type"] in ("web", "memory"):
            dt = _parse_dt(n.get("ts"))
            if dt and (_now() - dt).total_seconds() / 86400.0 > STALE_DAYS:
                stale.append(n["id"])
    if contradicts:
        status = "disputed"
        comb = round(comb * 0.5, 3)
        reason = "TAZAD! %d contradicting evidence — faisla chahiye (evidence resolve %s accept|reject)" \
            % (len(contradicts), c["id"])
    elif not nodes:
        status = "unverified"
        reason = "koi evidence nahi — pehle saboot add karo"
    elif not has_primary:
        status = "unverified"
        comb = round(comb * 0.5, 3)
        reason = "sirf inference — PRIMARY source (tool_run/doc/web/human/memory) chahiye, " \
                 "LLM ki baat akeli sach nahi"
    elif direct_strong and comb >= 0.8:
        status = "proven"
        reason = "direct strong primary + confidence %.2f — saboot zameen tak jati hai" % comb
    elif comb >= 0.5:
        status = "supported"
        reason = "primary zanjir maujood hai magar proven tier se kam (%.2f)" % comb
    elif comb >= 0.25:
        status = "weak"
        reason = "confidence kam (%.2f) — mazeed/mazboot saboot do" % comb
    else:
        status = "unverified"
        reason = "zanjir ki confidence bohat kam (%.2f) — zameen tak pahunch nahi rahi" % comb
    if stale and status in ("proven", "supported"):
        reason += " | ⚠️ STALE: %s purana ho gaya (%d+ din)" % (", ".join(stale), STALE_DAYS)
    c["status"] = status
    c["verdict"] = {"confidence": round(comb, 3), "primary": has_primary,
                    "direct_strong": direct_strong, "supports": len(supports),
                    "contradicts": len(contradicts), "reason": reason,
                    "stale": stale, "verified_at": _iso()}
    c["updated"] = _iso()
    if save:
        _log(s, "verify", "%s → %s (%.2f)" % (c["id"], status, comb))
        _save_state(s)
    icons = {"proven": "🟢", "supported": "🔵", "weak": "🟡", "unverified": "⚪",
             "disputed": "🟠", "accepted": "✅", "rejected": "❌"}
    lines = ["%s %s → %s (conf %.2f)" % (icons.get(status, "❔"), c["id"],
                                         status.upper(), comb),
             "   Dawa: %s" % c["text"][:120],
             "   Wajah: %s" % reason,
             "   Saboot: %d nodes (%d supports, %d contradicts)"
             % (len(nodes), len(supports), len(contradicts))]
    return "\n".join(lines)


# ---------------------------------------------------------------
# CORE OPS
# ---------------------------------------------------------------
def new_claim(text):
    text = str(text or "").strip()
    if len(text) < 4:
        return "❌ Dawa chhoti hai. Misal: evidence new yeh file safe hai"
    s = _load_state()
    cid = "C-%03d" % int(s.get("next_claim", 1))
    s["next_claim"] = int(s.get("next_claim", 1)) + 1
    s["claims"][cid] = {"id": cid, "text": text, "status": "unverified",
                        "created": _iso(), "updated": _iso(),
                        "evidence": [], "verdict": None, "resolution": None}
    _log(s, "new", "%s %s" % (cid, text[:80]))
    _save_state(s)
    return ("📌 NAYA CLAIM: %s — %s\n"
            "   Status: UNVERIFIED (saboot ke bina kuch claim nahi hota)\n"
            "   Saboot do: evidence add %s tool_run <pointer> | <snippet>\n"
            "   Phir: evidence verify %s" % (cid, text, cid, cid))


def add_evidence(cid, etype, pointer, snippet="", parents=None):
    s = _load_state()
    c = _find_claim(s, cid)
    if not c:
        return "❌ Claim %s nahi mila. Pehle: evidence new <dawa>" % _norm_cid(cid)
    if c["status"] in ("accepted", "rejected"):
        return "🔒 %s locked hai (%s) — naya saboot add nahi ho sakta." % (c["id"], c["status"])
    etype = str(etype or "").lower().strip()
    if etype not in E_TYPES:
        return "❌ Type ghalat. Valid: %s" % ", ".join(E_TYPES)
    parents = parents or []
    if etype == "inference":
        parents = [_norm_eid(p) for p in parents if str(p).strip()]
        if not parents:
            return ("❌ Inference ke parents ZAROORI hain — yeh LLM ka nateeja hai, "
                    "uski bunyaad ke saboot batao: evidence add %s inference <nateeja> from E-1,E-2"
                    % c["id"])
        missing = [p for p in parents if p not in s.get("evidence", {})]
        if missing:
            return "❌ Parent evidence nahi mile: %s" % ", ".join(missing)
    elif parents:
        return "❌ parents sirf 'inference' type ke liye — %s me nahi." % etype
    eid = "E-%d" % int(s.get("next_ev", 1))
    s["next_ev"] = int(s.get("next_ev", 1)) + 1
    s.setdefault("evidence", {})[eid] = {
        "id": eid, "claim": c["id"], "type": etype,
        "pointer": str(pointer or "")[:200], "snippet": str(snippet or "")[:300],
        "ts": _iso(), "parents": parents, "role": "support",
    }
    c["evidence"].append(eid)
    c["status"] = "unverified"  # naya saboot = dobara verify karo
    c["updated"] = _iso()
    _log(s, "add_ev", "%s %s %s" % (c["id"], eid, etype))
    _save_state(s)
    return ("➕ %s me saboot: %s [%s] %s\n   Ab verify karo: evidence verify %s"
            % (c["id"], eid, etype, str(pointer)[:80], c["id"]))


def dispute_claim(cid, reason):
    s = _load_state()
    c = _find_claim(s, cid)
    if not c:
        return "❌ Claim %s nahi mila." % _norm_cid(cid)
    if c["status"] in ("accepted", "rejected"):
        return "🔒 %s locked hai (%s)." % (c["id"], c["status"])
    eid = "E-%d" % int(s.get("next_ev", 1))
    s["next_ev"] = int(s.get("next_ev", 1)) + 1
    s.setdefault("evidence", {})[eid] = {
        "id": eid, "claim": c["id"], "type": "human",
        "pointer": "TAZAD (dispute)", "snippet": str(reason or "")[:300],
        "ts": _iso(), "parents": [], "role": "contradict",
    }
    c["evidence"].append(eid)
    _log(s, "dispute", "%s %s" % (c["id"], str(reason)[:60]))
    _save_state(s)
    out = verify_claim(c["id"])
    return "🟠 TAZAD record ho gaya (%s) — %s\n\n%s" % (eid, str(reason)[:80], out)


def resolve_claim(cid, decision, note=""):
    s = _load_state()
    c = _find_claim(s, cid)
    if not c:
        return "❌ Claim %s nahi mila." % _norm_cid(cid)
    if c["status"] in ("accepted", "rejected"):
        return "🔒 %s pehle hi %s hai." % (c["id"], c["status"])
    d = str(decision or "").lower().strip()
    if d not in ("accept", "reject", "manzoor", "rad"):
        return "❌ Faisla 'accept' ya 'reject' — misal: evidence resolve %s accept" % c["id"]
    c["status"] = "accepted" if d in ("accept", "manzoor") else "rejected"
    c["resolution"] = {"ts": _iso(), "by": "hassan", "decision": c["status"],
                       "note": str(note or "")[:200]}
    c["updated"] = _iso()
    _log(s, "resolve", "%s → %s" % (c["id"], c["status"]))
    _save_state(s)
    icon = "✅" if c["status"] == "accepted" else "❌"
    return ("%s FAISLA LOCKED: %s → %s (Hassan) — audit trail me hamesha rahega%s"
            % (icon, c["id"], c["status"].upper(),
               (" | note: " + str(note)[:100]) if note else ""))


def chain_report(cid):
    s = _load_state()
    c = _find_claim(s, cid)
    if not c:
        return "❌ Claim %s nahi mila." % _norm_cid(cid)
    icons = {"proven": "🟢", "supported": "🔵", "weak": "🟡", "unverified": "⚪",
             "disputed": "🟠", "accepted": "✅", "rejected": "❌"}
    v = c.get("verdict") or {}
    lines = ["🧾 EVIDENCE CHAIN — %s %s (%s)" % (c["id"], c["text"][:90],
                                                 icons.get(c["status"], "❔") + " " + c["status"].upper())]
    if v:
        lines.append("   Confidence: %.2f | Primary: %s | Direct strong: %s"
                     % (v.get("confidence", 0), v.get("primary"), v.get("direct_strong")))
        lines.append("   Wajah: %s" % v.get("reason", ""))
    if not c.get("evidence"):
        lines.append("   (koi saboot nahi — abhi UNVERIFIED)")
    for eid in c["evidence"]:
        ev = s.get("evidence", {}).get(eid)
        if not ev:
            continue
        role = "⛔TAZAD" if ev.get("role") == "contradict" else "✓"
        cf = _conf(ev, s)
        line = "   %s %s [%s] %s (conf %.2f)" % (role, ev["id"], ev["type"],
                                                 ev["pointer"][:70], cf)
        lines.append(line)
        if ev.get("snippet"):
            lines.append("        └ \"%s\"" % ev["snippet"][:100])
        for p in ev.get("parents", []):
            pev = s.get("evidence", {}).get(p)
            if pev:
                lines.append("        ← %s [%s] %s (conf %.2f)"
                             % (p, pev["type"], pev["pointer"][:60], _conf(pev, s)))
    if c.get("resolution"):
        lines.append("   🔒 Faisla: %s — %s (%s)"
                     % (c["resolution"]["decision"], c["resolution"]["note"][:60],
                        c["resolution"]["ts"][:10]))
    return "\n".join(lines)


def list_claims(status=None):
    s = _load_state()
    claims = s.get("claims", {})
    if not claims:
        return "📭 Koi claim nahi. Shuru: evidence new <dawa>"
    icons = {"proven": "🟢", "supported": "🔵", "weak": "🟡", "unverified": "⚪",
             "disputed": "🟠", "accepted": "✅", "rejected": "❌"}
    want = None
    if status:
        aliases = {"proven": "proven", "sachit": "proven", "supported": "supported",
                   "unverified": "unverified", "disputed": "disputed",
                   "accepted": "accepted", "rejected": "rejected", "weak": "weak"}
        want = aliases.get(str(status).lower().strip(), str(status).lower().strip())
    lines = ["📋 CLAIMS (%d total%s):" % (len(claims),
                                          (", filter: " + want) if want else "")]
    shown = 0
    for c in claims.values():
        if want and c["status"] != want:
            continue
        v = c.get("verdict") or {}
        cf = (" conf %.2f" % v["confidence"]) if v else ""
        lines.append("  %s %s [%s%s] %s"
                     % (icons.get(c["status"], "❔"), c["id"], c["status"].upper(),
                        cf, c["text"][:60]))
        shown += 1
    if want and shown == 0:
        lines.append("  (is status me koi claim nahi)")
    lines.append("   Detail: evidence status <C-xxx> | chain <C-xxx>")
    return "\n".join(lines)


def status_one(cid):
    out = chain_report(cid)
    return out


def stale_report(days=None):
    days = int(days) if days else STALE_DAYS
    s = _load_state()
    hits = []
    for c in s.get("claims", {}).values():
        if c["status"] in ("rejected",):
            continue
        for eid in c.get("evidence", []):
            ev = s.get("evidence", {}).get(eid)
            if ev and ev["type"] in ("web", "memory"):
                dt = _parse_dt(ev.get("ts"))
                if dt and (_now() - dt).total_seconds() / 86400.0 > days:
                    hits.append((c, ev))
    if not hits:
        return "✅ Koi stale evidence nahi (%d+ din purana kuch nahi)." % days
    lines = ["🕰️ STALE EVIDENCE (%d+ din purana) — dobara verify karo:" % days]
    for c, ev in hits[:10]:
        age = int((_now() - _parse_dt(ev["ts"])).total_seconds() / 86400.0)
        lines.append("   %s %s — %s [%s] %d din purana"
                     % (c["id"], c["text"][:40], ev["id"], ev["type"], age))
    lines.append("   Tip: naya saboot add karo ya evidence verify dobara chalao")
    return "\n".join(lines)


def audit_report():
    s = _load_state()
    claims = list(s.get("claims", {}).values())
    total = len(claims)
    if not total:
        return "📭 Koi claim nahi — audit ke liye pehle claims banao."
    by = {}
    for c in claims:
        by[c["status"]] = by.get(c["status"], 0) + 1
    grounded = by.get("proven", 0) + by.get("supported", 0) + by.get("accepted", 0)
    weak = by.get("weak", 0) + by.get("unverified", 0)
    bad = by.get("disputed", 0) + by.get("rejected", 0)
    confs = [c["verdict"]["confidence"] for c in claims
             if c.get("verdict") and "confidence" in c["verdict"]]
    avg = (sum(confs) / len(confs)) if confs else 0.0
    lines = ["🔍 TRUTH AUDIT — verified truth layer",
             "   Claims: %d | 🟢proven %d | 🔵supported %d | ✅accepted %d"
             % (total, by.get("proven", 0), by.get("supported", 0), by.get("accepted", 0)),
             "   🟡weak %d | ⚪unverified %d | 🟠disputed %d | ❌rejected %d"
             % (by.get("weak", 0), by.get("unverified", 0),
                by.get("disputed", 0), by.get("rejected", 0)),
             "   GROUNDED: %d/%d (%d%%) | avg confidence %.2f"
             % (grounded, total, int(100.0 * grounded / total), avg)]
    ev_count = len(s.get("evidence", {}))
    byt = {}
    for ev in s.get("evidence", {}).values():
        byt[ev["type"]] = byt.get(ev["type"], 0) + 1
    lines.append("   Evidence nodes: %d (%s)"
                 % (ev_count, ", ".join("%s=%d" % (k, v) for k, v in sorted(byt.items()))))
    if weak:
        lines.append("   ⚠️ Bina pukhta saboot wale claims (%d) — inko fix karo:" % weak)
        for c in claims:
            if c["status"] in ("weak", "unverified"):
                lines.append("      %s %s" % (c["id"], c["text"][:60]))
    if bad:
        lines.append("   🟠 Disputed/Rejected claims (%d) — faisla pending/ho chuka:" % bad)
        for c in claims:
            if c["status"] in ("disputed", "rejected"):
                lines.append("      %s [%s] %s" % (c["id"], c["status"], c["text"][:60]))
    return "\n".join(lines)


def search_claims(q):
    s = _load_state()
    q = str(q or "").lower().strip()
    if not q:
        return "❌ Kya dhoondhna hai? evidence search <lafz>"
    hits = [c for c in s.get("claims", {}).values()
            if q in c["text"].lower()]
    lines = ["🔎 Claims me '%s' (%d mile):" % (q, len(hits))]
    for c in hits[:15]:
        lines.append("   %s [%s] %s" % (c["id"], c["status"], c["text"][:70]))
    if not hits:
        lines.append("   (kuch nahi mila)")
    return "\n".join(lines)


def stats_report():
    s = _load_state()
    total = len(s.get("claims", {}))
    lines = ["📈 EVIDENCE GRAPH STATS",
             "   Claims: %d | Evidence nodes: %d | History: %d"
             % (total, len(s.get("evidence", {})), len(s.get("history", [])))]
    by = {}
    for c in s.get("claims", {}).values():
        by[c["status"]] = by.get(c["status"], 0) + 1
    for k in ("proven", "supported", "weak", "unverified", "disputed",
              "accepted", "rejected"):
        if by.get(k):
            lines.append("      %s: %d" % (k, by[k]))
    return "\n".join(lines)


def history_report():
    s = _load_state()
    hist = s.get("history", [])
    if not hist:
        return "📭 Koi history nahi."
    lines = ["🕘 EVIDENCE GRAPH HISTORY (last %d):" % min(20, len(hist))]
    for h in hist[-20:]:
        lines.append("   %s [%s] %s" % (h["ts"][:16], h["kind"], h["detail"][:90]))
    return "\n".join(lines)


def assert_claim(text, evidence):
    """Doosre modules ke liye API: claim + saboot ek call me.
    evidence = [(type, pointer) ya (type, pointer, snippet) ya
                (type, pointer, snippet, [parents])]"""
    r = new_claim(text)
    m = _re.search(r"C-\d+", r)
    if not m:
        return r, None
    cid = m.group(0)
    for ev in (evidence or []):
        ev = list(ev) + [""] * (4 - len(ev))
        etype, pointer, snippet, parents = ev[0], ev[1], ev[2], ev[3]
        out = add_evidence(cid, etype, pointer, snippet or "", parents or [])
        if out.startswith("❌"):
            return "❌ Evidence fail (%s): %s" % (cid, out), None
    return verify_claim(cid), cid


# ---------------------------------------------------------------
# COMMAND ROUTER
# ---------------------------------------------------------------
HELP = """🧾 EVIDENCE GRAPH (Frontier-5) — Verified Truth Layer:
   evidence new <dawa>                      — naya claim (UNVERIFIED shuru)
   evidence add <C-x> <type> <pointer> [| snippet]
        types: tool_run / doc / web / human / memory / inference
        inference ke liye: ... from E-1,E-2  (parents ZAROORI)
   evidence verify <C-x>                    — honest verdict (proven/supported/weak/unverified/disputed)
   evidence chain <C-x>                     — poori daleel zanjir (parents ke saath)
   evidence dispute <C-x> <wajah>           — TAZAD record karo
   evidence resolve <C-x> accept|reject [note]  — Hassan ka faisla (locked)
   evidence list [status] | stale [din] | audit | search <lafz>
   evidence stats | history | selftest | help
   Shorthand: claim <dawa>  == evidence new <dawa>"""

_CMD_RE = _re.compile(r"^(?:evidence|claims?|saboot|daleel)\b\s*(.*)$", _re.I)

# "claim <dawa>" shorthand ke liye: yeh lafz subcommand maane jayenge, dawa nahi
_SINGLE_SUBS = {"list", "sab", "stats", "stat", "history", "hist", "audit",
                "hisab", "report", "stale", "purana", "selftest", "self test",
                "test", "help", "?"}
_SUB_WITH_ARG = _re.compile(
    r"^(?:verify|chain|status|show|check|add|dispute|tazad|resolve|faisla|"
    r"stale|purana|search|dhundo|list|sab)\s+", _re.I)
# sawal-jaisi shuruaat ("claim kya hai?") — claim create NAHI, chat ko jane do
_Q_RE = _re.compile(
    r"^(?:kya|kia|kaise|kaisay|kaun|kon|kab|kahan|hai|hua|kiya|kar|raha|rahi|"
    r"do|de|dikhao|dekho|batao|bata|chahiye|mil)\b", _re.I)


def evidence_command(text=""):
    raw = str(text or "").strip()
    m = _CMD_RE.match(raw)
    if not m:
        return None
    rest = m.group(1).strip()
    low = rest.lower().strip()
    if low in ("", "help", "?"):
        return HELP
    if low in ("selftest", "self test", "test"):
        return self_test_text()
    # Shorthand "claim <dawa>": "claim" khud command hai. Agla lafz subcommand
    # jaisa lage to subcommand chalao; sawal jaisa lage to None (chat ko jane
    # do); warna poori baqi text dawa hai.
    if raw.lower().startswith(("claim ", "claim:", "claims:")):
        body = _re.sub(r"^claims?\s*:?\s*", "", raw, count=1, flags=_re.I).strip()
        if not body:
            return "❌ Format: claim <dawa> — dawa likho"
        bl = body.lower()
        if bl in _SINGLE_SUBS or _SUB_WITH_ARG.match(bl):
            rest = body
            low = bl
        elif _Q_RE.match(bl):
            return None
        else:
            return new_claim(body)
    first = low.split(" ", 1)[0] if low else ""
    if first in ("new", "naya", "nayi"):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        if not body:
            return "❌ Format: evidence new <dawa>"
        return new_claim(body)
    if low in ("list", "sab") or low.startswith(("list ", "sab ")):
        status = rest.split(" ", 1)[1].strip() if " " in rest else None
        return list_claims(status)
    if first in ("status", "show", "check"):
        if " " in rest:
            return status_one(rest.split(" ", 1)[1].strip())
        return list_claims()
    if low.startswith("add "):
        return _parse_add(rest[4:].strip())
    if low == "verify" or low.startswith("verify "):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        if not body:
            return list_claims("unverified")
        return verify_claim(body)
    if low == "chain" or low.startswith("chain "):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        return chain_report(body) if body else "❌ chain <C-x> — claim id do"
    if low.split(" ", 1)[0] in ("dispute", "tazad"):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        if " " not in body:
            return "❌ Format: evidence dispute <C-x> <wajah>"
        cid, reason = body.split(" ", 1)
        return dispute_claim(cid, reason)
    if low.split(" ", 1)[0] in ("resolve", "faisla"):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        parts = body.split(" ", 2)
        if len(parts) < 2:
            return "❌ Format: evidence resolve <C-x> accept|reject [note]"
        return resolve_claim(parts[0], parts[1], parts[2] if len(parts) > 2 else "")
    if low.split(" ", 1)[0] in ("stale", "purana"):
        body = rest.split(" ", 1)[1].strip() if " " in rest else ""
        try:
            days = int(body) if body else None
        except Exception as _e:
            days = None
        return stale_report(days)
    if low in ("audit", "hisab", "report"):
        return audit_report()
    if low.startswith("search ") or low.startswith("dhundo "):
        return search_claims(rest.split(" ", 1)[1].strip())
    if low in ("stats", "stat"):
        return stats_report()
    if low in ("history", "hist"):
        return history_report()
    return None   # unknown subcommand — natural text hijack na karo, chat/LLM ko jane do


def _parse_add(body):
    parts = body.split(" ", 2)
    if len(parts) < 3:
        return ("❌ Format: evidence add <C-x> <type> <pointer> [| snippet]\n"
                "   Misal: evidence add C-001 tool_run brain/x.py:12 | tests pass")
    cid, etype, tail = parts
    snippet = ""
    if "|" in tail:
        tail, snippet = tail.split("|", 1)
        snippet = snippet.strip()
    pointer = tail.strip()
    parents = []
    if etype.lower().strip() == "inference":
        pm = _re.search(r"\s+from\s+((?:E-?\d+\s*,\s*)*E-?\d+)\s*$", pointer, _re.I)
        if pm:
            parents = [p.strip() for p in pm.group(1).split(",") if p.strip()]
            pointer = pointer[:pm.start()].strip()
    return add_evidence(cid, etype, pointer, snippet, parents)


# ---------------------------------------------------------------
# SELF-TEST (sandboxed)
# ---------------------------------------------------------------
def self_test_text():
    res = self_test()
    lines = ["🧪 EVIDENCE GRAPH SELF-TEST: %d/%d PASS" % (res["passed"], res["total"])]
    for name, ok, note in res["checks"]:
        lines.append("   %s %s%s" % ("✅" if ok else "❌", name,
                                     (" — " + note) if note and not ok else ""))
    return "\n".join(lines)


def self_test():
    global STATE_FILE, _NOW
    import shutil
    td = os.path.join(tempfile.gettempdir(), "okt_evidence_graph_selftest")
    shutil.rmtree(td, ignore_errors=True)
    os.makedirs(td, exist_ok=True)
    old_state, old_now = STATE_FILE, _NOW
    STATE_FILE = os.path.join(td, "state.json")
    _NOW = datetime(2026, 10, 11, 10, 0, 0)
    checks = []

    def check(name, cond, note=""):
        checks.append((name, bool(cond), str(note)[:100]))

    try:
        # 1. new claim
        r1 = new_claim("yeh file safe hai")
        check("new-claim", "C-001" in r1 and "UNVERIFIED" in r1)
        # 2. tool_run → PROVEN
        add_evidence("C-001", "tool_run", "brain/x.py:12", "file read ok")
        v1 = verify_claim("C-001")
        s = _load_state()
        c1 = s["claims"]["C-001"]
        check("toolrun-proven", c1["status"] == "proven"
              and c1["verdict"]["confidence"] >= 0.85 and "PROVEN" in v1)
        # 3. inference bina parents → REFUSED; parents ke saath → supported
        new_claim("yeh software duniya ka behtareen hai")
        ar = add_evidence("C-002", "inference", "LLM ne kaha acha hai", parents=[])
        check("inference-no-parents-blocked", ar.startswith("❌")
              and "parents ZAROORI" in ar)
        add_evidence("C-002", "inference", "LLM nateeja: market best",
                     parents=["E-1"])
        v2b = verify_claim("C-002")
        s2 = _load_state()
        check("inference-over-primary", "SUPPORTED" in v2b
              and abs(s2["claims"]["C-002"]["verdict"]["confidence"] - 0.81) < 0.02,
              "%.2f" % s2["claims"]["C-002"]["verdict"]["confidence"])
        # 4. dedup: second strong tool_run → conf up (noisy-OR)
        add_evidence("C-001", "tool_run", "brain/x.py line 13", "second check")
        verify_claim("C-001")
        s = _load_state()
        conf2 = s["claims"]["C-001"]["verdict"]["confidence"]
        check("noisy-or-boost", conf2 > 0.95, "conf=%.3f" % conf2)
        # 5. dispute → DISPUTED + half
        dispute_claim("C-001", "mujhe shak hai")
        s = _load_state()
        c1 = s["claims"]["C-001"]
        check("dispute-works", c1["status"] == "disputed"
              and c1["verdict"]["contradicts"] == 1)
        check("dispute-half", c1["verdict"]["confidence"] <= conf2 * 0.51)
        # 6. resolve reject → locked, verify refuse
        rr = resolve_claim("C-001", "reject", "saboot kaafi nahi")
        s = _load_state()
        check("resolve-reject", "LOCKED" in rr
              and s["claims"]["C-001"]["status"] == "rejected")
        check("locked-immutable",
              "locked" in add_evidence("C-001", "doc", "y.py").lower()
              or "locked" in verify_claim("C-001").lower())
        # 7. web-only → supported (not proven) + stale after 40 din
        new_claim("price 100 rupay hai")
        add_evidence("C-003", "web", "https://example.com/price", "quote")
        v3 = verify_claim("C-003")
        s = _load_state()
        check("web-supported", s["claims"]["C-003"]["status"] == "supported",
              s["claims"]["C-003"]["status"])
        _NOW = datetime(2026, 11, 25, 10, 0, 0)  # +45 din
        verify_claim("C-003")
        s = _load_state()
        check("stale-flag", s["claims"]["C-003"]["verdict"]["stale"] == ["E-5"])
        check("stale-report", "STALE" in stale_report())
        # 8. inference over proven... C-001 rejected ab — naya proven banao
        _NOW = datetime(2026, 10, 11, 10, 0, 0)
        new_claim("asli proven dawa")
        add_evidence("C-004", "doc", "notes.md sha256:abc", "doc content")
        verify_claim("C-004")
        docs_conf = _load_state()["claims"]["C-004"]["verdict"]["confidence"]
        new_claim("derived dawa")
        add_evidence("C-005", "inference", "nateeja: derived fact",
                     parents=["E-6"])  # E-6 = C-004 ka doc
        verify_claim("C-005")
        s = _load_state()
        c5 = s["claims"]["C-005"]
        check("derived-supported", c5["status"] == "supported"
              and abs(c5["verdict"]["confidence"] - docs_conf * 0.9) < 0.02,
              "%.2f vs %.2f" % (c5["verdict"]["confidence"], docs_conf * 0.9))
        # 9. chain report shows parent link
        ch = chain_report("C-005")
        check("chain-parents", "← E-6" in ch and "E-7" in ch)
        # 10. deep chain → conf ~0 (depth cap)
        prev = "E-7"
        for i in range(9):
            new_claim("deep chain %d" % i)
            cid = "C-%03d" % (6 + i)
            add_evidence(cid, "inference", "deep step %d" % i, parents=[prev])
            verify_claim(cid)
            prev = "E-%d" % (8 + i)
        s = _load_state()
        deep = s["claims"]["C-014"]["verdict"]["confidence"]
        check("depth-cap", deep == 0.0, "deep conf=%s" % deep)
        # 11. accept path
        new_claim("human faisla wali dawa")
        add_evidence("C-015", "human", "Hassan ne kaha", "first-hand")
        verify_claim("C-015")
        s = _load_state()
        check("human-supported", s["claims"]["C-015"]["status"] == "supported")
        ra = resolve_claim("C-015", "accept", "main gawah hoon")
        s = _load_state()
        check("resolve-accept", "LOCKED" in ra
              and s["claims"]["C-015"]["status"] == "accepted"
              and s["claims"]["C-015"]["resolution"]["by"] == "hassan")
        # 12. audit + search + list filter
        au = audit_report()
        check("audit-report", "TRUTH AUDIT" in au and "GROUNDED" in au
              and "avg confidence" in au)
        check("search", "C-003" in search_claims("price 100"))
        check("list-filter", "C-001" in list_claims("rejected")
              and "C-015" not in list_claims("rejected"))
        # 13. assert_claim API
        out, cid8 = assert_claim("API test dawa",
                                 [("tool_run", "tests pass")])
        check("assert-claim-api", cid8 is not None and "PROVEN" in out)
        # 14. router variants + miss
        ok_r = all(evidence_command(x) is not None for x in
                   ["evidence", "evidence list", "claim nayi baat kuch",
                    "saboot stats", "daleel audit", "evidence chain C-001"])
        miss = (evidence_command("kya haal hai dost") is None
                and evidence_command("mausam kaisa hai") is None
                and evidence_command("saboot do is baat ka") is None
                and evidence_command("claim kya hai") is None
                and evidence_command("claims officer ne kuch kaha") is None)
        check("router", ok_r and miss)
        # 15. stats + history capped
        st = stats_report()
        hist = _load_state().get("history", [])
        check("stats-history", "EVIDENCE GRAPH STATS" in st
              and 0 < len(hist) <= HISTORY_CAP)
    finally:
        STATE_FILE = old_state
        _NOW = old_now
        shutil.rmtree(td, ignore_errors=True)

    passed = sum(1 for _, ok, _n in checks if ok)
    return {"passed": passed, "total": len(checks), "checks": checks}


if __name__ == "__main__":
    print(self_test_text())

