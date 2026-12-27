"""
OKTIMAS SAFETY LAYER v1.0 — Encrypted Vault + Spending Limits + Kill Switch
===========================================================================
Hassan ka hukam (blueprint Area 11 — "sab se zaroori"):
  "permission levels, risky confirmation, audit log, kill switch, sandbox,
   ENCRYPTED PASSWORD VAULT, kharch limit."

- vault/khazana: Fernet encryption (AES-128-CBC + HMAC) — secrets disk par
  ciphertext mein; key brain/.vault_key mein (local machine par).
  HONESTY: ye local/casual snooping se bachata hai — koi bhi jo laptop +
  key file dono par access rakhta ho woh parh sakta hai.
- spend/hisab: category-wise monthly kharch cap — 80% par warning, 100% par
  BLOCK (Hassan ka `spend allow <cat>` override har dafa audit mein).
- audit: har vault access + spend + override ka append-only jsonl log.
- vault kill on|off: KILL SWITCH — poore agent ko foran rokta hai
  (stop_manager.stop_everything).
- mukhtar: agent autonomy quick-modes (tool_certificates ladder par):
    mukhtar pro      -> L4 (bohat se kaam khud, sirf high-impact par poochhe)
    mukhtar balanced -> L3 (default — risky par approval)
    mukhtar assist   -> L2 (har cheez par poochhe)
100% offline, zero LLM. ORDER-GATE: ye module kabhi khud secrets ya paise
nahi chhuta — sirf Hassan ke hukm par.
"""
import os
import re
import json
import time
import base64
import getpass
import threading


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


from cryptography.fernet import Fernet, InvalidToken

VAULT_FILE = "brain/vault.dat"
KEY_FILE = "brain/.vault_key"
AUDIT_FILE = "brain/safety_audit.jsonl"
SPEND_FILE = "brain/spending.json"

SPEND_CATS = ("api", "ads", "shopping", "food", "travel", "other")
WARN_PCT = 80

_lock = threading.Lock()


def _audit(act, detail=""):
    """Append an audit entry. New entries are hash-chained; old lines stay plain."""
    try:
        from roadmap.audit_chain import append as _chain_append
        _chain_append(act, detail, path=AUDIT_FILE)
        return
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    try:
        line = {"ts": time.strftime("%Y-%m-%d %H:%M:%S"), "act": act,
                "d": str(detail)[:160]}
        os.makedirs(os.path.dirname(AUDIT_FILE), exist_ok=True)
        with open(AUDIT_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(line, ensure_ascii=False) + "\n")
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def _load_json(path, default):
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    return default


def _save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


# ---------------- VAULT (Fernet encrypted) ----------------

def _key():
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, "rb") as f:
            return f.read().strip()
    k = Fernet.generate_key()
    os.makedirs(os.path.dirname(KEY_FILE), exist_ok=True)
    with open(KEY_FILE, "wb") as f:
        f.write(k)
    _audit("vault_key_created", "owner=%s" % getpass.getuser())
    return k


def _fernet():
    return Fernet(_key())


def vault_add(name, secret):
    name = (name or "").strip().lower()
    if not name or not secret:
        return "❌ Format: vault add <naam> | <secret>"
    with _lock:
        data = _load_json(VAULT_FILE, {"entries": {}})
        data["entries"][name] = {
            "ct": _fernet().encrypt(secret.encode("utf-8")).decode("ascii"),
            "ts": time.strftime("%Y-%m-%d %H:%M")}
        _save_json(VAULT_FILE, data)
    _audit("vault_add", name)
    return f"🔐 Vault mein save ho gaya: {name} (encrypted, sirf 'vault get {name}' se khulta hai)"


def vault_get(name):
    name = (name or "").strip().lower()
    data = _load_json(VAULT_FILE, {"entries": {}})
    ent = data.get("entries", {}).get(name)
    if not ent:
        return f"❌ '{name}' vault mein nahi — 'vault list' se dekho"
    try:
        val = _fernet().decrypt(ent["ct"].encode("ascii")).decode("utf-8")
    except InvalidToken:
        _audit("vault_decrypt_fail", name)
        return ("❌ Decrypt nahi hua — key file (.vault_key) badal gayi? "
                "(purani entries is key se nahi khulengi)")
    _audit("vault_get", name)
    return f"🔐 {name}: {val}   (save: {ent.get('ts','?')})"


def vault_list():
    data = _load_json(VAULT_FILE, {"entries": {}})
    ents = data.get("entries", {})
    if not ents:
        return "🔐 Vault khali hai — 'vault add <naam> | <secret>' se daalo"
    lines = [f"🔐 VAULT — {len(ents)} entries (secret masked, key se encrypted):"]
    for n, e in sorted(ents.items()):
        lines.append(f"  • {n}  (save: {e.get('ts','?')})")
    return "\n".join(lines)


def vault_remove(name):
    name = (name or "").strip().lower()
    data = _load_json(VAULT_FILE, {"entries": {}})
    if name not in data.get("entries", {}):
        return f"❌ '{name}' vault mein nahi"
    del data["entries"][name]
    _save_json(VAULT_FILE, data)
    _audit("vault_remove", name)
    return f"✅ '{name}' vault se hata diya"


def vault_rotate():
    """Nayi key + saare entries re-encrypt."""
    old = Fernet(_key())
    data = _load_json(VAULT_FILE, {"entries": {}})
    k = Fernet.generate_key()
    with open(KEY_FILE, "wb") as f:
        f.write(k)
    new = Fernet(k)
    n = 0
    for name, e in data.get("entries", {}).items():
        try:
            val = old.decrypt(e["ct"].encode("ascii"))
            e["ct"] = new.encrypt(val).decode("ascii")
            n += 1
        except InvalidToken:
            pass
    _save_json(VAULT_FILE, data)
    _audit("vault_rotate", "%d entries" % n)
    return f"🔑 Key rotate ho gayi — {n} entries nayi key se re-encrypt."


def vault_status():
    data = _load_json(VAULT_FILE, {"entries": {}})
    n = len(data.get("entries", {}))
    algo = "Fernet (AES-128-CBC + HMAC-SHA256)"
    return (f"🛡️ VAULT STATUS — {n} entries | algo: {algo}\n"
            f"   key: {KEY_FILE} (local machine par)\n"
            f"   honesty: laptop + key file access wala hi parh sakta hai")


# ---------------- SPENDING LIMITS ----------------

def _month():
    return time.strftime("%Y-%m")


def spend_caps():
    return _load_json(SPEND_FILE, {"caps": {}, "log": [], "allow": {}})


def spend_set_cap(cat, amount):
    cat = (cat or "").strip().lower()
    if cat not in SPEND_CATS:
        return f"❌ Category sirf: {', '.join(SPEND_CATS)}"
    try:
        amount = float(str(amount).replace(",", ""))
    except ValueError:
        return "❌ Amount number mein do (e.g. 5000)"
    s = spend_caps()
    s.setdefault("caps", {})[cat] = amount
    _save_json(SPEND_FILE, s)
    _audit("spend_cap", f"{cat}={amount}")
    return f"✅ Kharch cap set: {cat} = Rs {amount:,.0f}/month"


def spend_add(cat, amount, note=""):
    cat = (cat or "").strip().lower()
    if cat not in SPEND_CATS:
        return f"❌ Category sirf: {', '.join(SPEND_CATS)}"
    try:
        amount = float(str(amount).replace(",", "").replace("rs", "").strip())
    except ValueError:
        return "❌ Amount number mein do"
    s = spend_caps()
    caps, log = s.setdefault("caps", {}), s.setdefault("log", [])
    m = _month()
    spent = sum(e["amount"] for e in log
                if e["cat"] == cat and e["month"] == m)
    cap = caps.get(cat)
    total = spent + amount
    if not cap:
        s.setdefault("log", []).append(
            {"ts": time.strftime("%Y-%m-%d %H:%M"), "month": m,
             "cat": cat, "amount": amount, "note": note[:100]})
        s["log"] = s["log"][-400:]
        _save_json(SPEND_FILE, s)
        _audit("spend_add", f"{cat} +{amount} ({note[:60]})")
        return f"💸 Rs {amount:,.0f} → {cat} (koi cap set nahi — 'spend cap {cat} | X' set karo)"
    pct = total / cap * 100
    if pct >= 100 and not s.get("allow", {}).get(f"{cat}:{m}"):
        _audit("spend_block", f"{cat} +{amount} -> {total:.0f}/{cap:.0f}")
        return (f"⛔ {cat}: Rs {total:,.0f}/{cap:,.0f} ({pct:.0f}%) — CAP CROSS!\n"
                f"   Ye kharch BLOCKED (record nahi hua). Override: "
                f"'spend allow {cat}' — har override audit mein jata hai.")
    s.setdefault("log", []).append(
        {"ts": time.strftime("%Y-%m-%d %H:%M"), "month": m,
         "cat": cat, "amount": amount, "note": note[:100]})
    s["log"] = s["log"][-400:]
    _save_json(SPEND_FILE, s)
    _audit("spend_add", f"{cat} +{amount} ({note[:60]})")
    if pct >= 100:
        return (f"⚠️ {cat}: Rs {total:,.0f}/{cap:,.0f} ({pct:.0f}%) — "
                f"cap CROSS (Hassan override se record hua)")
    if pct >= WARN_PCT:
        return (f"💸 Rs {amount:,.0f} → {cat} | month: Rs {total:,.0f}/"
                f"{cap:,.0f} ({pct:.0f}%) — ⚠️ {WARN_PCT}% cap ke qareeb")
    return f"💸 Rs {amount:,.0f} → {cat} | month: Rs {total:,.0f}/{cap:,.0f} ({pct:.0f}%)"


def spend_allow(cat):
    cat = (cat or "").strip().lower()
    s = spend_caps()
    s.setdefault("allow", {})[f"{cat}:{_month()}"] = time.strftime("%H:%M:%S")
    _save_json(SPEND_FILE, s)
    _audit("spend_override", cat)
    return (f"⚠️ OVERRIDE: {cat} ka cap is month ke liye khol diya — "
            f"audit log mein darj. Zimmedari se kharch karo.")


# ---- v1.1 payment PRE-AUTH (kharch hone se PEHLE ka gate) ----
PREAUTH_TTL = 300  # 5 min mein kharch hone wale actions ke liye


def spend_preauth(cat, amount, note=""):
    """Kharch hone se PEHLE poochо: ye amount is cap ke andar hai?

    Policy (safety_vault v1.1) ledger wali hi hai:
      cap nahi          → ALLOW (audit hota hai)
      warn zone (>=80%) → ALLOW + warning
      >=100%            → HOLD (block) — override ke bagair nahi
    Offline-testable: sirf spend state read, koi network nahi.
    """
    cat = (cat or "").strip().lower()
    try:
        amount = float(str(amount).replace(",", "").strip())
    except ValueError:
        return "❌ Amount number mein do"
    s = spend_caps()
    caps, log = s.get("caps", {}), s.get("log", [])
    m = _month()
    spent = sum(e["amount"] for e in log if e["cat"] == cat and e["month"] == m)
    cap = caps.get(cat)
    if not cap:
        _audit("preauth_allow", f"{cat} {amount} (no cap)")
        return (f"✅ PRE-AUTH ALLOW: {cat} Rs {amount:,.0f} — koi cap nahi. "
                f"SPEND HE: 'spend cap {cat} | <amount>' barhega safety")
    total_after = spent + amount
    pct = total_after / cap * 100
    if pct >= 100 and not s.get("allow", {}).get(f"{cat}:{m}"):
        _audit("preauth_hold", f"{cat} {amount} -> {total_after:.0f}/{cap:.0f}")
        return (f"🛑 PRE-AUTH HOLD 🛡 — {cat}: +Rs{amount:,.0f} is month "
                f"Rs{total_after:,.0f}/{cap:,.0f} ({pct:.0f}%) ho (CAP "
                f"CROSS). KUCH NAHI KHARCH HO GA. Override: "
                f"'spend allow {cat}' (audit darj hogi)")
    if pct >= WARN_PCT:
        _audit("preauth_allow", f"{cat} {amount} (warn {pct:.0f}%)")
        return (f"⚠️ PRE-AUTH ALLOW (warn): {cat} is month "
                f"Rs{total_after:,.0f}/{cap:,.0f} ({pct:.0f}%) — carefully")
    _audit("preauth_allow", f"{cat} {amount} ({pct:.0f}%)")
    return (f"✅ PRE-AUTH ALLOW: {cat} Rs{amount:,.0f} | month "
            f"Rs{total_after:,.0f}/{cap:,.0f} ({pct:.0f}%)")


def spend_report():
    s = spend_caps()
    caps, log = s.get("caps", {}), s.get("log", [])
    m = _month()
    lines = [f"💰 SPENDING ({m})"]
    cats = sorted(set(list(caps.keys()) +
                      [e["cat"] for e in log if e["month"] == m]))
    if not cats:
        return "💰 Koi kharch record nahi — 'spend add <cat> | <amount> | <note>'"
    for c in cats:
        cap = caps.get(c)
        spent = sum(e["amount"] for e in log if e["cat"] == c and e["month"] == m)
        if cap:
            pct = spent / cap * 100
            bar = "🟩" * min(10, int(pct / 10)) + "⬜" * (10 - min(10, int(pct / 10)))
            flag = " ⛔CROSS" if pct >= 100 else (" ⚠️" if pct >= WARN_PCT else "")
            lines.append(f"  {c:9s} Rs {spent:>9,.0f} / {cap:>9,.0f}  {bar} {pct:4.0f}%{flag}")
        else:
            lines.append(f"  {c:9s} Rs {spent:>9,.0f} / (no cap)")
    return "\n".join(lines)


# ---------------- KILL SWITCH ----------------

def kill_switch(mode):
    from brain.stop_manager import stop_manager
    if mode in ("on", "band", "stop"):
        stop_manager.stop_everything(reason="kill switch (Hassan)")
        _audit("kill_switch", "ON")
        return ("🛑 KILL SWITCH ON — OKTIMAS ne foran sab kaam rok diye.\n"
                "   Wapas: 'vault kill off'")
    if mode in ("off", "chal", "resume"):
        stop_manager.resume()
        _audit("kill_switch", "OFF")
        return "✅ Kill switch OFF — OKTIMAS wapas kaam par."
    st = "🛑 ON (sab stopped)" if stop_manager.is_stopped() else "✅ OFF (normal)"
    return f"Kill switch status: {st}"


# ---------------- AUTONOMY (mukhtar) QUICK MODES ----------------

_MUKHTAR = {"pro": 4, "balanced": 3, "assist": 2}


def mukhtar(mode=""):
    from brain.tool_certificates import cert_command
    mode = (mode or "").strip().lower()
    if mode in ("", "status", "haal"):
        r = cert_command("autonomy status")
        return f"🤖 MUKHTAR (autonomy) STATUS\n{r}"
    if mode not in _MUKHTAR:
        return ("❌ Mode sirf: pro | balanced | assist | status\n"
                "  pro = L4 khud-mukhtari (sirf high-impact par poochhe)\n"
                "  balanced = L3 (default — risky par approval)\n"
                "  assist = L2 (har cheez par Hassan se poochhe)")
    r = cert_command(f"autonomy set {_MUKHTAR[mode]}")
    _audit("mukhtar", f"{mode} -> L{_MUKHTAR[mode]}")
    note = {"pro": "⚡ PRO — agent bohat se kaam khud karega; sirf paise/"
                   "delete/send jaise high-impact par poochhega.",
            "balanced": "⚖️ BALANCED — default professional behavior.",
            "assist": "🙋 ASSIST — har action par Hassan ki ijazat lazmi."}[mode]
    return f"🤖 MUKHTAR MODE: {note}\n{r}"


# ---------------- ROUTER ----------------

HELP = (
    "🛡️ SAFETY LAYER (blueprint Area 11)\n"
    "  vault add <naam> | <secret>   — encrypted save (Fernet)\n"
    "  vault get <naam>              — secret dikhao (audit mein jata hai)\n"
    "  vault list                    — entries (masked)\n"
    "  vault remove <naam>           — entry hatao\n"
    "  vault rotate                  — nayi key, sab re-encrypt\n"
    "  vault status                  — algo/count\n"
    "  vault kill on|off|status      — KILL SWITCH (poore agent ko rokna)\n"
    "  spend cap <cat> | <amount>    — monthly limit (api/ads/shopping/food/travel/other)\n"
    "  spend add <cat> | <amount> | [note] — kharch record (80% warn, 100% BLOCK)\n"
    "  spend preauth <cat> | <amount> — kharch se PEHLE poochо (ALLOW/HOLD)\n"
    "  spend allow <cat>             — cap override (audit mein darj)\n"
    "  spend report                  — month ki halat (bar chart)\n"
    "  mukhtar pro|balanced|assist   — agent ki khud-mukhtari level\n"
    "  audit                         — safety audit log"
)


def audit_log(last=12):
    if not os.path.exists(AUDIT_FILE):
        return "📋 Audit log khali hai"
    lines = []
    try:
        with open(AUDIT_FILE, "r", encoding="utf-8") as f:
            lines = f.read().splitlines()
    except Exception as _e:
        return "❌ Audit log parh nahi saka"
    out = [f"📋 SAFETY AUDIT (aakhri {min(last, len(lines))}/{len(lines)})"]
    for ln in lines[-last:]:
        try:
            e = json.loads(ln)
            out.append(f"  {e.get('ts','?')}  {e.get('act','?')}: {e.get('d','')}")
        except Exception as _e:
            out.append("  " + ln[:100])
    return "\n".join(out)


def safety_vault_command(text=""):
    t = (text or "").strip()
    low = t.lower()
    if low in ("vault", "khazana", "vault help", "khazana help"):
        return HELP
    if low.startswith(("vault add ", "khazana add ")):
        rest = t.split(None, 2)[2]
        if "|" in rest:
            nm, sec = rest.split("|", 1)
            return vault_add(nm.strip(), sec.strip())
        return "❌ Format: vault add <naam> | <secret>"
    if low.startswith(("vault get ", "khazana get ")):
        return vault_get(t.split(None, 2)[2].strip())
    if low.startswith(("vault remove ", "vault delete ", "khazana remove ")):
        return vault_remove(t.split(None, 2)[2].strip())
    if low.startswith(("vault rotate", "khazana rotate")):
        return vault_rotate()
    if low.startswith(("vault status", "khazana status")):
        return vault_status()
    if low.startswith(("vault kill", "khazana kill")):
        parts = low.split()
        return kill_switch(parts[2] if len(parts) > 2 else "status")
    if low.startswith(("vault list", "khazana list")):
        return vault_list()
    if low.startswith(("spend cap ", "hisab cap ")):
        rest = t.split(None, 2)[2]
        if "|" in rest:
            cat, amt = rest.split("|", 1)
            return spend_set_cap(cat.strip(), amt.strip())
        return "❌ Format: spend cap <cat> | <amount>"
    if low.startswith(("spend add ", "hisab add ")):
        parts = t.split(None, 3)
        rest = parts[3] if len(parts) > 3 else ""
        if "|" in rest:
            bits = [b.strip() for b in rest.split("|")]
            return spend_add(bits[0], bits[1] if len(bits) > 1 else "",
                             bits[2] if len(bits) > 2 else "")
        return "❌ Format: spend add <cat> | <amount> | [note]"
    if low.startswith(("spend allow ", "hisab allow ")):
        return spend_allow(t.split(None, 2)[2].strip())
    if low.startswith(("spend preauth ", "hisab preauth ")):
        rest = t.split(None, 2)[2]
        if "|" in rest:
            cat, amt = rest.split("|", 1)
            return spend_preauth(cat.strip(), amt.strip())
        return "❌ Format: spend preauth <cat> | <amount>"
    if low.startswith(("spend report", "hisab report", "spend status")):
        return spend_report()
    if low.startswith("mukhtar"):
        parts = low.split()
        return mukhtar(parts[1] if len(parts) > 1 else "status")
    if low.startswith("audit"):
        return audit_log()
    return None


if __name__ == "__main__":
    print(safety_vault_command("vault help"))
