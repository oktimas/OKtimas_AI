# -*- coding: utf-8 -*-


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

"""OKTIMAS TRIAL LAB — A/B testing + canary rollout + long-horizon benchmark + agent reputation.

100% offline deterministic (zero LLM). Atomic state writes (tempfile + os.replace).
Route: `trial lab | trial-lab | tlab <sub>`.
"""
import hashlib
import json
import math
import os
import re
import tempfile
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(BASE_DIR, "trial_lab_state.json")

_NOW = None

CANARY_STAGES = [5, 25, 50, 100]
CANARY_MIN = 5
CANARY_HOLD = 0.10
CANARY_ROLLBACK = 0.20
AB_MIN = 5
AB_Z = 1.65

_CMD_RE = re.compile(r"^(?:trial[\s-]?lab|tlab)\b\s*(.*)$", re.I)
_Q_RE = re.compile(r"\b(?:kya|kaise|kia|kaisay|what|how)\b", re.I)

HELP = (
    "\U0001f9ea TRIAL LAB \u2014 A/B + canary + horizon + reputation (offline)\n"
    "ab new <naam> [A,B]            \u2014 naya A/B experiment\n"
    "ab assign <exp> <user>         \u2014 deterministic variant assign (md5)\n"
    "ab record <exp> <variant> win|loss \u2014 conversion record\n"
    "ab report <exp>                \u2014 min 5 samples + z-test winner\n"
    "ab list\n"
    "canary new <naam>              \u2014 rollout stages 5/25/50/100%\n"
    "canary step <id> ok|fail       \u2014 health gate: fail>10% hold, >20% rollback\n"
    "canary report <id> | canary list\n"
    "horizon new <naam> <steps> [every] \u2014 long-horizon benchmark\n"
    "horizon start <id> | horizon step <id> ok|fail | horizon report <id>\n"
    "reputation (rep)               \u2014 agent_os state se agent scores\n"
    "stats | history | audit"
)


def _default_state():
    return {"ab": {}, "next_ab": 1, "canary": {}, "next_canary": 1,
            "horizon": {}, "next_horizon": 1, "history": []}


def _load_state():
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if not isinstance(s, dict):
            raise ValueError
        s.setdefault("ab", {})
        s.setdefault("next_ab", 1)
        s.setdefault("canary", {})
        s.setdefault("next_canary", 1)
        s.setdefault("horizon", {})
        s.setdefault("next_horizon", 1)
        s.setdefault("history", [])
        return s
    except Exception as _e:
        return _default_state()


def _save_state(s):
    try:
        d = os.path.dirname(STATE_FILE)
        if d:
            os.makedirs(d, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=d or ".", suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(s, f, ensure_ascii=False, indent=2)
        os.replace(tmp, STATE_FILE)
        return True
    except Exception as _e:
        return False


def _log(s, kind, detail):
    s["history"].append({"ts": _iso(), "kind": kind, "detail": str(detail)[:300]})
    s["history"] = s["history"][-120:]


def _now():
    return _NOW or datetime.now()


def _iso():
    return _now().strftime("%Y-%m-%d %H:%M:%S")


def _norm_id(x):
    return str(x or "").strip().upper()


def _get_ab(s, eid):
    return (s.get("ab") or {}).get(_norm_id(eid))


def _is_ok(word):
    return str(word or "").strip().lower() in (
        "ok", "pass", "win", "1", "true", "success", "kamyab", "converted")


# ---------------------------------------------------------------- A/B ----
def ab_new(name, variants=None):
    vs = [str(v).strip() for v in (variants or ["A", "B"]) if str(v).strip()]
    if len(vs) < 2:
        return "\u26d4 A/B ke liye kam az kam 2 variants chahiye."
    s = _load_state()
    eid = "A-%d" % s["next_ab"]
    s["next_ab"] += 1
    s["ab"][eid] = {"id": eid, "name": str(name or "exp")[:80],
                    "variants": {v: {"sends": 0, "conv": 0} for v in vs},
                    "created": _iso(), "status": "running"}
    _log(s, "ab-new", "%s %s" % (eid, name))
    _save_state(s)
    return "\u2705 A/B %s banaya \u2014 variants: %s" % (eid, ", ".join(vs))


def ab_assign(exp_id, user):
    s = _load_state()
    e = _get_ab(s, exp_id)
    if not e:
        return "\u26d4 A/B experiment nahi mila: %s" % exp_id
    vs = list(e.get("variants", {}).keys())
    if not vs:
        return "\u26d4 variants nahi."
    h = hashlib.md5(("%s|%s" % (e["id"], str(user or ""))).encode("utf-8")).hexdigest()
    v = vs[int(h[:8], 16) % len(vs)]
    return "\U0001f3af %s \u2192 variant %s" % (str(user or "user"), v)


def ab_record(exp_id, variant, outcome):
    s = _load_state()
    e = _get_ab(s, exp_id)
    if not e:
        return "\u26d4 A/B experiment nahi mila: %s" % exp_id
    key = None
    for k in e.get("variants", {}):
        if k.lower() == str(variant or "").strip().lower():
            key = k
            break
    if key is None:
        return "\u26d4 Variant nahi mila: %s (maujood: %s)" % (variant, ", ".join(e["variants"].keys()))
    d = e["variants"][key]
    d["sends"] += 1
    if _is_ok(outcome):
        d["conv"] += 1
    _save_state(s)
    return "\u2705 %s/%s \u2014 sends %d, conv %d" % (e["id"], key, d["sends"], d["conv"])


def ab_report(exp_id):
    s = _load_state()
    e = _get_ab(s, exp_id)
    if not e:
        return "\u26d4 A/B experiment nahi mila: %s" % exp_id
    vs = e.get("variants", {})
    lines = ["\U0001f4ca A/B %s \u2014 %s" % (e["id"], e["name"])]
    ready = []
    for k, d in vs.items():
        n, c = d["sends"], d["conv"]
        rate = (100.0 * c / n) if n else 0.0
        mark = "" if n >= AB_MIN else "  (min %d chahiye)" % AB_MIN
        if n >= AB_MIN:
            ready.append(k)
        lines.append("  %s: sends %d, conv %d, rate %.1f%%%s" % (k, n, c, rate, mark))
    if len(ready) < 2:
        lines.append("\U0001f7e1 abhi aur data chahiye (kam az kam 2 variants ko min %d samples)." % AB_MIN)
    else:
        a, b = sorted(ready, key=lambda k: -vs[k]["sends"])[:2]
        n1, c1 = vs[a]["sends"], vs[a]["conv"]
        n2, c2 = vs[b]["sends"], vs[b]["conv"]
        p1, p2 = float(c1) / n1, float(c2) / n2
        p = float(c1 + c2) / (n1 + n2)
        se = math.sqrt(p * (1 - p) * (1.0 / n1 + 1.0 / n2))
        z = (p1 - p2) / se if se > 0 else 0.0
        if abs(z) >= AB_Z:
            w = a if p1 > p2 else b
            lines.append("\u2705 WINNER: %s (z=%.2f, 90%% level) \u2014 ise roll out karo, test rok do." % (w, abs(z)))
            e["status"] = "winner:" + w
            _log(s, "ab-winner", "%s -> %s (z=%.2f)" % (e["id"], w, abs(z)))
        else:
            lines.append("\U0001f7e1 Koi clear winner nahi (z=%.2f < %.2f) \u2014 data barhao." % (abs(z), AB_Z))
    _save_state(s)
    return "\n".join(lines)


def ab_list():
    s = _load_state()
    ab = s.get("ab") or {}
    if not ab:
        return "\U0001f7e1 Koi A/B experiment nahi."
    lines = ["AB EXPERIMENTS:"]
    for eid, e in ab.items():
        lines.append("- %s | %s | variants %s | status %s"
                     % (eid, e.get("name", "?"), ",".join(e.get("variants", {}).keys()), e.get("status", "?")))
    return "\n".join(lines)


# ------------------------------------------------------------- canary ----
def canary_new(name):
    s = _load_state()
    cid = "C-%d" % s["next_canary"]
    s["next_canary"] += 1
    s["canary"][cid] = {"id": cid, "name": str(name or "rollout")[:80],
                        "stages": list(CANARY_STAGES), "stage_idx": 0,
                        "ok": 0, "fail": 0, "stage_ok": 0, "stage_fail": 0,
                        "status": "running", "created": _iso()}
    _log(s, "canary-new", cid)
    _save_state(s)
    return ("\U0001f423 Canary %s shuru \u2014 stage 5%% (min %d samples/stage, "
            "fail>10%% hold, >20%% rollback)" % (cid, CANARY_MIN))


def canary_step(cid, result):
    s = _load_state()
    c = (s.get("canary") or {}).get(_norm_id(cid))
    if not c:
        return "\u26d4 Canary nahi mila: %s" % cid
    if c.get("status") != "running":
        return "\u26d4 Canary %s band ho chuka hai (status: %s)." % (c["id"], c.get("status"))
    if _is_ok(result):
        c["ok"] += 1
        c["stage_ok"] += 1
    else:
        c["fail"] += 1
        c["stage_fail"] += 1
    n = c["stage_ok"] + c["stage_fail"]
    rate = float(c["stage_fail"]) / n if n else 0.0
    stage = c["stages"][c["stage_idx"]]
    if n < CANARY_MIN:
        msg = "\u2026 %d/%d samples stage %d%%." % (n, CANARY_MIN, stage)
    elif rate > CANARY_ROLLBACK:
        c["status"] = "rolled_back"
        msg = ("\u26d4 ROLLBACK recommend \u2014 stage %d%% par fail rate %.0f%% (>20%%). "
               "Pehle fix karo." % (stage, rate * 100))
        _log(s, "canary-rollback", "%s stage %d%% rate %.0f%%" % (c["id"], stage, rate * 100))
    elif rate > CANARY_HOLD:
        msg = "\U0001f7e1 HOLD \u2014 fail rate %.0f%% (>10%%), samples barhao ya hold karo." % (rate * 100)
    elif c["stage_idx"] + 1 >= len(c["stages"]):
        c["status"] = "promoted"
        msg = "\u2705 PROMOTED \u2014 100% live, canary kamyab."
        _log(s, "canary-promote", c["id"])
    else:
        c["stage_idx"] += 1
        c["stage_ok"] = 0
        c["stage_fail"] = 0
        msg = "\u2705 Stage agla: %d%% (fail rate %.0f%% ok)." % (c["stages"][c["stage_idx"]], rate * 100)
    _save_state(s)
    return msg


def canary_report(cid):
    s = _load_state()
    c = (s.get("canary") or {}).get(_norm_id(cid))
    if not c:
        return "\u26d4 Canary nahi mila: %s" % cid
    n = c.get("stage_ok", 0) + c.get("stage_fail", 0)
    rate = (100.0 * c.get("stage_fail", 0) / n) if n else 0.0
    stage = c["stages"][c.get("stage_idx", 0)]
    rec = {"running": "\u2026 monitoring jari rakho",
           "rolled_back": "\u26d4 rollback ho chuka \u2014 fix karke naya canary banao",
           "promoted": "\u2705 100% live \u2014 kamyab rollout"}.get(c.get("status"), "-")
    lines = ["\U0001f423 CANARY %s \u2014 %s" % (c["id"], c.get("name", "?")),
             "status: %s | stage %d%% | stage samples %d (ok %d fail %d, rate %.0f%%)"
             % (c.get("status"), stage, n, c.get("stage_ok", 0), c.get("stage_fail", 0), rate),
             "total: ok %d fail %d | rec: %s" % (c.get("ok", 0), c.get("fail", 0), rec)]
    return "\n".join(lines)


def canary_list():
    s = _load_state()
    can = s.get("canary") or {}
    if not can:
        return "\U0001f7e1 Koi canary rollout nahi."
    lines = ["CANARY ROLLOUTS:"]
    for cid, c in can.items():
        lines.append("- %s | %s | stage %d%% | %s"
                     % (cid, c.get("name", "?"), c["stages"][c.get("stage_idx", 0)], c.get("status", "?")))
    return "\n".join(lines)


# ------------------------------------------------------------ horizon ----
def _elapsed_s(c):
    if not c.get("started"):
        return 0
    try:
        t0 = datetime.strptime(c["started"], "%Y-%m-%d %H:%M:%S")
        return int((_now() - t0).total_seconds())
    except Exception as _e:
        return 0


def horizon_new(name, total_steps, checkpoint_every=5):
    try:
        total = int(total_steps)
    except Exception as _e:
        return "\u26d4 steps number do (jaise: horizon new bench 10 5)."
    if total < 1:
        return "\u26d4 steps kam az kam 1."
    try:
        every = int(checkpoint_every or 5)
    except Exception as _e:
        every = 5
    if every < 1:
        every = 5
    s = _load_state()
    hid = "H-%d" % s["next_horizon"]
    s["next_horizon"] += 1
    s["horizon"][hid] = {"id": hid, "name": str(name or "bench")[:80],
                         "total": total, "every": every, "step": 0,
                         "ok": 0, "fail": 0, "status": "created",
                         "checkpoints": [], "started": "", "ended": "",
                         "created": _iso()}
    _log(s, "horizon-new", "%s %d steps" % (hid, total))
    _save_state(s)
    return "\u2705 Horizon %s banaya \u2014 %d steps, checkpoint har %d." % (hid, total, every)


def horizon_start(hid):
    s = _load_state()
    c = (s.get("horizon") or {}).get(_norm_id(hid))
    if not c:
        return "\u26d4 Horizon benchmark nahi mila: %s" % hid
    if c.get("status") != "created":
        return "\u26d4 Horizon %s pehle se %s hai." % (c["id"], c.get("status"))
    c["status"] = "running"
    c["started"] = _iso()
    _save_state(s)
    return "\U0001f680 Horizon %s start \u2014 0/%d steps." % (c["id"], c["total"])


def horizon_step(hid, result):
    s = _load_state()
    c = (s.get("horizon") or {}).get(_norm_id(hid))
    if not c:
        return "\u26d4 Horizon benchmark nahi mila: %s" % hid
    if c.get("status") != "running":
        return "\u26d4 Horizon %s running nahi (status: %s)." % (c["id"], c.get("status"))
    ok = _is_ok(result)
    c["step"] += 1
    if ok:
        c["ok"] += 1
    else:
        c["fail"] += 1
    if not ok:
        c["status"] = "failed"
        c["ended"] = _iso()
        msg = "\u26d4 FAIL step %d par \u2014 benchmark ruk gaya." % c["step"]
        _log(s, "horizon-fail", "%s step %d" % (c["id"], c["step"]))
    elif c["step"] >= c["total"]:
        c["status"] = "complete"
        c["ended"] = _iso()
        msg = "\u2705 COMPLETE \u2014 %d/%d steps, sab ok." % (c["step"], c["total"])
        _log(s, "horizon-complete", c["id"])
    else:
        msg = "\u2026 step %d/%d (ok)." % (c["step"], c["total"])
    if ok and c["step"] % c["every"] == 0:
        c["checkpoints"].append({"step": c["step"], "elapsed_s": _elapsed_s(c),
                                 "ok": c["ok"], "fail": c["fail"]})
    _save_state(s)
    return msg


def horizon_report(hid):
    s = _load_state()
    c = (s.get("horizon") or {}).get(_norm_id(hid))
    if not c:
        return "\u26d4 Horizon benchmark nahi mila: %s" % hid
    st = c.get("status")
    verdict = {"complete": "\u2705 PASS (sab steps ok)",
               "failed": "\u26d4 FAIL (step %d par toot gaya)" % c.get("step", 0),
               "running": "\u2026 chal raha",
               "created": "\u2026 abhi start nahi hua"}.get(st, "-")
    lines = ["\U0001f3c1 HORIZON %s \u2014 %s" % (c["id"], c.get("name", "?")),
             "status: %s | step %d/%d | ok %d fail %d | elapsed %ds"
             % (st, c.get("step", 0), c["total"], c.get("ok", 0), c.get("fail", 0), _elapsed_s(c)),
             "verdict: %s" % verdict]
    cps = c.get("checkpoints") or []
    if cps:
        lines.append("checkpoints:")
        for cp in cps[-5:]:
            lines.append("  \u2022 step %d \u2014 ok %d, fail %d, %ds"
                         % (cp["step"], cp["ok"], cp["fail"], cp["elapsed_s"]))
    else:
        lines.append("checkpoints: (abhi koi nahi)")
    return "\n".join(lines)


def horizon_list():
    s = _load_state()
    hor = s.get("horizon") or {}
    if not hor:
        return "\U0001f7e1 Koi horizon benchmark nahi."
    lines = ["HORIZON BENCHMARKS:"]
    for hid, c in hor.items():
        lines.append("- %s | %s | step %d/%d | %s"
                     % (hid, c.get("name", "?"), c.get("step", 0), c["total"], c.get("status", "?")))
    return "\n".join(lines)


# --------------------------------------------------------- reputation ----
def reputation():
    try:
        from brain import agent_os as ao
        st = ao._load_state()
    except Exception as _e:
        return []
    agents = st.get("agents") or {}
    tasks = st.get("tasks") or {}
    if not agents:
        return []
    per = {}
    for t in tasks.values():
        if not isinstance(t, dict):
            continue
        aid = str(t.get("agent") or "")
        if not aid:
            continue
        d = per.setdefault(aid, {"done": 0, "failed": 0})
        if t.get("status") == "done":
            d["done"] += 1
        elif t.get("status") == "failed":
            d["failed"] += 1
    out = []
    for aid, a in agents.items():
        if not isinstance(a, dict):
            continue
        d = per.get(aid, {"done": 0, "failed": 0})
        done, failed = d["done"], d["failed"]
        total = done + failed
        sr = (float(done) / total) if total else 0.5
        vol = min(1.0, done / 10.0)
        score = round(0.6 * sr + 0.4 * vol, 2)
        grade = ("A+" if score >= 0.9 else "A" if score >= 0.8 else
                 "B" if score >= 0.65 else "C" if score >= 0.5 else "D")
        out.append({"id": aid, "name": a.get("name", "?"), "role": a.get("role", "?"),
                    "done": done, "failed": failed, "score": score, "grade": grade})
    out.sort(key=lambda x: (-x["score"], x["id"]))
    return out


def reputation_report():
    rows = reputation()
    if not rows:
        return "\U0001f7e1 Koi agent data nahi mila (agent_os khali) \u2014 pehle `aos hire` karo."
    lines = ["\U0001f3c5 AGENT REPUTATION (agent_os state, offline)"]
    for i, r in enumerate(rows[:15], 1):
        lines.append("%2d. %s | %s | score %.2f (%s) | done %d fail %d"
                     % (i, r["id"], r["name"], r["score"], r["grade"], r["done"], r["failed"]))
    lines.append("(score = 0.6*success_rate + 0.4*volume; max 1.00)")
    return "\n".join(lines)


# ------------------------------------------------------------ reports ----
def stats_report():
    s = _load_state()
    ab = s.get("ab") or {}
    can = s.get("canary") or {}
    hor = s.get("horizon") or {}
    running = sum(1 for e in ab.values() if e.get("status") == "running")
    promoted = sum(1 for c in can.values() if c.get("status") == "promoted")
    rolled = sum(1 for c in can.values() if c.get("status") == "rolled_back")
    hcomp = sum(1 for h in hor.values() if h.get("status") == "complete")
    hfail = sum(1 for h in hor.values() if h.get("status") == "failed")
    return ("TRIAL LAB STATS\n"
            "- A/B: %d experiments (%d running)\n"
            "- canary: %d (%d promoted, %d rolled back)\n"
            "- horizon: %d (%d complete, %d failed)\n"
            "- reputation rows: %d" % (len(ab), running, len(can), promoted, rolled,
                                       len(hor), hcomp, hfail, len(reputation())))


def history_report():
    s = _load_state()
    h = s.get("history") or []
    lines = ["TRIAL LAB HISTORY (last 10):"]
    if not h:
        lines.append("(khali)")
    for e in h[-10:]:
        lines.append("- %s | %s | %s" % (e.get("ts", "?"), e.get("kind", "?"), e.get("detail", "")))
    return "\n".join(lines)


def audit_report():
    return ("TRIAL LAB AUDIT\n"
            "- sab data local: brain/trial_lab_state.json (atomic writes)\n"
            "- 100% offline deterministic (zero LLM)\n"
            "- A/B: min 5 samples/variant, two-proportion z >= 1.65 (90% level)\n"
            "- canary: stages 5/25/50/100%, gate fail>10% hold, >20% rollback\n"
            "- reputation: agent_os state read-only (tasks done/failed + volume)\n"
            "- honest limit: ye offline simulation hai, real traffic/payments nahi")


# ------------------------------------------------------------- router ----
_AB_USAGE = ("AB usage: ab new <naam> [A,B] | ab assign <exp> <user> | "
             "ab record <exp> <variant> win|loss | ab report <exp> | ab list")
_CANARY_USAGE = "canary usage: canary new <naam> | canary step <id> ok|fail | canary report <id> | canary list"
_HORIZON_USAGE = ("horizon usage: horizon new <naam> <steps> [every] | horizon start <id> | "
                  "horizon step <id> ok|fail | horizon report <id> | horizon list")


def _ab_cmd(toks):
    if len(toks) < 2:
        return _AB_USAGE
    sub = toks[1].lower()
    if sub == "new":
        name = toks[2] if len(toks) > 2 else "exp"
        vs = toks[3].split(",") if len(toks) > 3 else None
        return ab_new(name, vs)
    if sub == "assign" and len(toks) >= 4:
        return ab_assign(toks[2], toks[3])
    if sub == "record" and len(toks) >= 5:
        return ab_record(toks[2], toks[3], toks[4])
    if sub == "report" and len(toks) >= 3:
        return ab_report(toks[2])
    if sub == "list":
        return ab_list()
    return _AB_USAGE


def _canary_cmd(toks):
    if len(toks) < 2:
        return _CANARY_USAGE
    sub = toks[1].lower()
    if sub == "new" and len(toks) >= 3:
        return canary_new(toks[2])
    if sub == "step" and len(toks) >= 4:
        return canary_step(toks[2], toks[3])
    if sub == "report" and len(toks) >= 3:
        return canary_report(toks[2])
    if sub == "list":
        return canary_list()
    return _CANARY_USAGE


def _horizon_cmd(toks):
    if len(toks) < 2:
        return _HORIZON_USAGE
    sub = toks[1].lower()
    if sub == "new" and len(toks) >= 4:
        every = toks[4] if len(toks) > 4 else 5
        return horizon_new(toks[2], toks[3], every)
    if sub == "start" and len(toks) >= 3:
        return horizon_start(toks[2])
    if sub == "step" and len(toks) >= 4:
        return horizon_step(toks[2], toks[3])
    if sub == "report" and len(toks) >= 3:
        return horizon_report(toks[2])
    if sub == "list":
        return horizon_list()
    return _HORIZON_USAGE


def trial_command(user_input):
    text = str(user_input or "").strip()
    m = _CMD_RE.match(text)
    if not m:
        return None
    rest = (m.group(1) or "").strip()
    low = rest.lower()
    if not rest or low in ("help", "?", "commands"):
        return HELP
    if _Q_RE.search(low):
        return HELP
    toks = rest.split()
    c0 = toks[0].lower()
    if c0 == "stats":
        return stats_report()
    if c0 == "history":
        return history_report()
    if c0 == "audit":
        return audit_report()
    if c0 in ("rep", "reputation", "agents"):
        return reputation_report()
    if c0 == "ab":
        return _ab_cmd(toks)
    if c0 in ("canary", "rollout"):
        return _canary_cmd(toks)
    if c0 == "horizon":
        return _horizon_cmd(toks)
    return None


# ----------------------------------------------------------- self-test ----
def self_test():
    global STATE_FILE, _NOW
    checks = []

    def check(name, ok, note=None):
        checks.append((name, bool(ok), note))

    import shutil
    old_state, old_now = STATE_FILE, _NOW
    ao = None
    old_ao_state = None
    tmpdir = tempfile.mkdtemp(prefix="tlab_test_")
    try:
        STATE_FILE = os.path.join(tmpdir, "trial_lab_state.json")
        _NOW = datetime(2026, 10, 11, 12, 0, 0)
        try:
            from brain import agent_os as ao_mod
            ao = ao_mod
            old_ao_state = ao.STATE_FILE
            ao.STATE_FILE = os.path.join(tmpdir, "agent_os_state.json")
        except Exception as _e:
            ao = None

        # --- A/B ---
        r = ab_new("checkout flow")
        check("ab-new", "A-1" in r and "A, B" in r, r)
        r = ab_new("pricing", ["x", "y", "z"])
        check("ab-new-custom", "A-2" in r and "x, y, z" in r, r)
        v1 = ab_assign("A-1", "hassan")
        v2 = ab_assign("a-1", "hassan")
        check("ab-assign-det", v1 == v2 and ("variant A" in v1 or "variant B" in v1), v1)
        check("ab-assign-unknown", "\u26d4" in ab_assign("A-9", "x"))
        vs = set(ab_assign("A-1", "u%d" % i)[-1] for i in range(40))
        check("ab-assign-spread", vs == {"A", "B"}, str(vs))

        for i in range(4):
            ab_record("A-1", "A", "win")
        r = ab_report("A-1")
        check("ab-min-sample", "aur data chahiye" in r and "B: sends 0" in r, r)
        for i in range(26):
            ab_record("A-1", "A", "loss")
        for i in range(12):
            ab_record("A-1", "B", "win")
        for i in range(18):
            ab_record("A-1", "B", "loss")
        r = ab_report("A-1")
        check("ab-winner", "WINNER: B" in r and "z=2." in r, r)
        for i in range(10):
            ab_record("A-2", "x", "win")
        for i in range(10):
            ab_record("A-2", "x", "loss")
        for i in range(11):
            ab_record("A-2", "y", "win")
        for i in range(9):
            ab_record("A-2", "y", "loss")
        r = ab_report("A-2")
        check("ab-no-winner", "clear winner nahi" in r, r)
        r = ab_list()
        check("ab-list", "A-1" in r and "A-2" in r, r)

        # --- canary ---
        r = canary_new("login rollout")
        check("canary-new", "C-1" in r and "5" in r, r)
        r = canary_step("C-1", "ok")
        check("canary-min", "1/5" in r, r)
        for i in range(4):
            r = canary_step("C-1", "ok")
        check("canary-promote-25", "25%" in r and "\u2705" in r, r)
        for i in range(4):
            canary_step("C-1", "ok")
        r = canary_step("C-1", "fail")
        check("canary-hold", "HOLD" in r, r)
        r = canary_step("C-1", "fail")
        check("canary-rollback", "ROLLBACK" in r, r)
        r = canary_step("C-1", "ok")
        check("canary-frozen", "band ho chuka" in r, r)
        canary_new("full")
        last = ""
        for i in range(20):
            last = canary_step("C-2", "ok")
        check("canary-promoted", "PROMOTED" in last, last)
        r = canary_report("C-2")
        check("canary-report", "C-2" in r and "promoted" in r.lower(), r)

        # --- horizon ---
        r = horizon_new("stability", 10, 5)
        check("horizon-new", "H-1" in r, r)
        r = horizon_start("H-1")
        check("horizon-start", "0/10" in r, r)
        for i in range(4):
            horizon_step("H-1", "ok")
        r = horizon_step("H-1", "ok")
        check("horizon-step", "5/10" in r, r)
        _NOW = datetime(2026, 10, 11, 12, 2, 0)
        r = horizon_report("H-1")
        check("horizon-checkpoint", "step 5" in r and "120s" in r, r)
        for i in range(5):
            r = horizon_step("H-1", "ok")
        check("horizon-complete", "COMPLETE" in r, r)
        r = horizon_report("H-1")
        check("horizon-verdict", "PASS" in r, r)
        horizon_new("crash", 5, 2)
        horizon_start("H-2")
        horizon_step("H-2", "ok")
        r = horizon_step("H-2", "fail")
        check("horizon-fail", "FAIL" in r and "step 2" in r, r)
        r = horizon_report("H-2")
        check("horizon-fail-report", "FAIL" in r, r)

        # --- reputation ---
        check("rep-nodata", "nahi mila" in reputation_report())
        if ao is not None:
            ao_state = {"agents": {
                "A-1": {"id": "A-1", "name": "Builder", "role": "builder", "tasks_done": 2},
                "A-2": {"id": "A-2", "name": "Researcher", "role": "researcher", "tasks_done": 1}},
                "tasks": {
                    "T-1": {"agent": "A-1", "status": "done"},
                    "T-2": {"agent": "A-1", "status": "done"},
                    "T-3": {"agent": "A-1", "status": "done"},
                    "T-4": {"agent": "A-1", "status": "done"},
                    "T-5": {"agent": "A-2", "status": "done"},
                    "T-6": {"agent": "A-2", "status": "failed"},
                    "T-7": {"agent": "A-2", "status": "failed"},
                    "T-8": {"agent": "A-2", "status": "failed"}}}
            with open(ao.STATE_FILE, "w", encoding="utf-8") as f:
                json.dump(ao_state, f)
            rows = reputation()
            check("rep-compute", bool(rows) and rows[0]["id"] == "A-1" and rows[0]["done"] == 4
                  and rows[0]["score"] > rows[1]["score"], str(rows))
            r = reputation_report()
            check("rep-report", "A-1" in r and "score" in r, r)
        else:
            check("rep-compute", False, "agent_os import fail")
            check("rep-report", False, "agent_os import fail")

        # --- reports ---
        check("stats-report", "TRIAL LAB STATS" in stats_report())
        check("history-report", "TRIAL LAB HISTORY" in history_report())
        check("audit-report", "TRIAL LAB AUDIT" in audit_report())

        # --- router ---
        r = trial_command
        ok = ("TRIAL LAB" in r("trial lab") and "TRIAL LAB" in r("tlab")
              and "AB EXPERIMENTS" in r("tlab ab list"))
        check("router-variants", ok)
        miss = (r("trial lab blabla") is None and r("hello") is None)
        qg = "TRIAL LAB" in (r("trial lab kya hai") or "")
        check("router-miss-guard", miss and qg)

        # --- guards + atomic state ---
        check("guards", "\u26d4" in canary_step("C-9", "ok")
              and "\u26d4" in horizon_step("H-9", "ok")
              and "\u26d4" in ab_record("A-9", "A", "win")
              and "\u26d4" in horizon_new("x", "abc"))
        ok = False
        try:
            with open(STATE_FILE, encoding="utf-8") as f:
                d = json.load(f)
            ok = isinstance(d, dict) and "ab" in d and "canary" in d and "horizon" in d
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        check("state-atomic", ok)
    finally:
        STATE_FILE, _NOW = old_state, old_now
        if ao is not None and old_ao_state is not None:
            try:
                ao.STATE_FILE = old_ao_state
            except Exception as _e:
                _sf_log(__file__, 0, _e)
        shutil.rmtree(tmpdir, ignore_errors=True)

    passed = sum(1 for _, ok, _ in checks if ok)
    return {"passed": passed, "total": len(checks), "checks": checks}


if __name__ == "__main__":
    res = self_test()
    print("TRIAL LAB self-test: %d/%d" % (res["passed"], res["total"]))
    for n, ok, note in res["checks"]:
        if not ok:
            print("FAIL:", n, note)
