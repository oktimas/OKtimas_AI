"""
OKTIMAS TELEGRAM LAYER v1.0 — draft-and-hold (WhatsApp pattern)
================================================================
Blueprint area #2 "Next": Telegram — same pattern, bot API.
- Token: .env mein `TELEGRAM_BOT_TOKEN=` (Hassan ke BotFather se)
- READ (getUpdates): free, chat-map banata hai (brain/tg_chats.json)
- SEND: sirf DRAFT-and-HOLD — `tg draft` sirf local, `tg send <id>`
  explicit + TG_DAILY_CAP=20/din + exact-text post-verify + audit outbox
- Offline pure helpers test-friendly hain (_parse_env_token, _norm_chat)
Commands (router):
  tg status | tg inbox [n] | tg draft <chat|index> | <text> |
  tg drafts | tg rm <id> | tg send <id> | tg help
"""
import os
import re
import json
import time
import hashlib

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


TG_URL = "https://api.telegram.org/bot{tok}/{api}"
TG_DRAFTS_FILE = "brain/tg_drafts.json"
TG_OUTBOX_FILE = "brain/tg_outbox.json"
TG_CHATS_FILE = "brain/tg_chats.json"
TG_OFFSET_FILE = "brain/tg_offset.json"
TG_MAX_DRAFTS = 50
TG_DAILY_CAP = 20
TG_MAX_LEN = 3500
TG_MAX_CHATS = 60


def _load_j(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            v = json.load(f)
        return v if v is not None else default
    except FileNotFoundError:
        return default
    except Exception as e:
        _sf_log(__file__, 0, e)
        return default


def _save_j(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
    except Exception as e:
        _sf_log(__file__, 0, e)


# ---------------- pure helpers (offline-testable) ----------------
def _parse_env_token(env_text):
    """.env ka text → TELEGRAM_BOT_TOKEN value ya None (safety: format check)."""
    m = re.search(r"^\s*TELEGRAM_BOT_TOKEN\s*=\s*(\S+)\s*$",
                  str(env_text or ""), re.M)
    if not m:
        return None
    tok = m.group(1).strip().strip('"').strip("'")
    # BotFather tokens: <digits>:<A-Za-z0-9_->
    return tok if re.fullmatch(r"\d{6,12}:[A-Za-z0-9_-]{25,}", tok) else None


def _token():
    p = os.path.join(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))), ".env")
    try:
        with open(p, "r", encoding="utf-8", errors="ignore") as f:
            return _parse_env_token(f.read())
    except Exception as e:
        _sf_log(__file__, 0, e)
        return None


def _mask(tok):
    return ("…" + tok[-5:]) if tok and len(tok) > 10 else "n/a"


def _norm_chat(chat, chats):
    """User input chat → dict(chat_id, label). chat '@username' ya index."""
    chats = chats or {}
    c = str(chat or "").strip()
    if c.startswith("@"):
        key = c.lower().lstrip("@")
        for _k, v in chats.items():
            if str(v.get("username", "")).lower() == key:
                return {"chat_id": v.get("chat_id"),
                        "label": "@" + key}
        return None
    # index → sorted labels ki 1-based list
    items = sorted(chats.items(), key=lambda kv: str(kv[0]).lower())
    try:
        n = int(c)
    except ValueError:
        return None
    if not 1 <= n <= len(items):
        return None
    label, v = items[n - 1]
    return {"chat_id": v.get("chat_id"), "label": label[:60]}


def _add_chat(chats, chat_id, title, username=""):
    """chat-mapping add (cap 60 — bada map na bane). Naam gaeb ho to
    record NAHI likha jata (bikul anonymous chat-ids se map bhara nahi
    karna — baad mein '@username:' se resolve ho sakta hai)."""
    username = str(username or "").strip().lstrip("@")
    label = (("@" + username) if username else str(title or "").strip())[:60]
    if not label:
        return chats
    chats.pop(label, None)
    chats[label] = {"chat_id": chat_id, "username": username}
    if len(chats) > TG_MAX_CHATS:
        try:
            for k in sorted(chats.keys(),
                            key=lambda x: x)[:-TG_MAX_CHATS]:
                chats.pop(k, None)
        except Exception as e:
            _sf_log(__file__, 0, e)
    return chats


def _new_id(text):
    return "T" + hashlib.sha1(
        (str(time.time()) + str(text)).encode("utf-8")).hexdigest()[:6]


# ---------------- network (sirf explicit commands par) ----------------
def _tg(api, params, token=None):
    tok = token or _token()
    if not tok:
        return None
    try:
        import requests
        r = requests.post(TG_URL.format(tok=tok, api=api), json=params,
                          timeout=25)
        data = r.json()
        if isinstance(data, dict) and data.get("ok"):
            return data.get("result", {})
    except Exception as e:
        _sf_log(__file__, 0, e)
    return None


def status():
    tok = _token()
    if not tok:
        return ("❌ Telegram TOKEN nahi — Hassan @BotFather se bot banao, "
                "token .env mein:\n   TELEGRAM_BOT_TOKEN=123456789:AA...\n"
                "   (main khud token net par NAHI bhejta — sirf tum likho)")
        # note: token format-guard hai; galat format ka jawab bhi yahi
    me = _tg("getMe", {}, tok)
    drafts = _load_j(TG_DRAFTS_FILE, [])
    ob = _load_j(TG_OUTBOX_FILE, [])
    chats = _load_j(TG_CHATS_FILE, {})
    day = time.strftime("%Y-%m-%d")
    sent = sum(1 for e in ob
               if str(e.get("ts", "")).startswith(day))
    if not me:
        return (f"Telegram: token {'theek-lag' if tok else 'MISSING'}, "
                f"API nahi pahunchi (net?) | drafts {len(drafts)} | "
                f"aaj send {sent}/{TG_DAILY_CAP} | chats {len(chats)}")
    return (f"🤖 Telegram LIVE: @{me.get('username', '?')}\n"
            f"   drafts {len(drafts)} | aaj send {sent}/{TG_DAILY_CAP} | "
            f"known chats {len(chats)}\n"
            f"   Commands: tg inbox | tg draft <chat|idx> | <text> | "
            f"tg drafts | tg send <id>")


def inbox(limit=10):
    tok = _token()
    if not tok:
        return status()
    off = _load_j(TG_OFFSET_FILE, {"offset": 0})
    res = _tg("getUpdates", {"offset": off.get("offset", 0),
                             "limit": 100})
    if res is None:
        return ("❌ Telegram API se jawab nahi — token/net check karo "
                "(pehle bot ko koi message bhejo, phir 'tg inbox')")
    updates = res if isinstance(res, list) else res.get("updates", [])
    chats = _load_j(TG_CHATS_FILE, {})
    if not updates:
        if chats:
            lines = ["📥 Aaj koi naya update nahi. Saved chats:"]
            for i, (label, v) in enumerate(sorted(chats.items()), 1):
                lines.append(f"  {i}. {label} (id {v.get('chat_id')})")
            return "\n".join(lines)
        return ("📥 Updates khali — bot ko pehle/aik message bhejo "
                "(Hassan +1 dost ka test message) phir 'tg inbox'")
    msgs, maxupd = [], 0
    for u in updates:
        upd_id = int(u.get("update_id", 0))
        maxupd = max(maxupd, upd_id)
        m = u.get("message") or u.get("edited_message") or {}
        if not m:
            continue
        ch = m.get("chat", {})
        chats = _add_chat(chats, ch.get("id"),
                          ch.get("title") or ch.get("first_name") or "",
                          ch.get("username", ""))
        txt = str(m.get("text", ""))[:90]
        frm = str((m.get("from") or {}).get("first_name", "?"))
        msgs.append(f"  💬 {frm}: {txt}")
    _save_j(TG_CHATS_FILE, chats)
    if maxupd:
        _save_j(TG_OFFSET_FILE, {"offset": maxupd + 1})
    lines = [f"📥 TELEGRAM — {len(msgs)} messages (chats saved: "
             f"{len(chats)})"]
    lines.extend(msgs[-int(limit or 10):])
    lines.append("→ 'tg draft <chat|idx> | <text>' — DRAFT (net par "
                 "kuch nahi jata jab tak 'tg send' na karo)")
    return "\n".join(lines)


def draft(chat, text):
    clean = re.sub(r"\s+", " ", str(text or "")).strip()[:TG_MAX_LEN]
    if not clean:
        return "❌ Text likho: 'tg draft <chat|idx> | <apna message>'"
    chats = _load_j(TG_CHATS_FILE, {})
    tgt = _norm_chat(chat, chats)
    if tgt is None:
        c = str(chat or "").strip()
        if not c:
            return ("❌ Chat do: '@username' ya 'tg inbox' mein aya index. "
                    f"Known chats: {len(chats)}")
        if not c.startswith("@"):
            return (f"❌ Chat '{c}' saved chats mein nahi — 'tg inbox' chala "
                    f"ke pehle map karo")
        tgt = {"chat_id": None, "label": c[:60]}  # public username bhi chal ja
    drafts = _load_j(TG_DRAFTS_FILE, [])
    did = _new_id(clean)
    drafts.append({"id": did, "chat": tgt["label"], "chat_id": tgt["chat_id"],
                   "text": clean, "ts": time.strftime("%Y-%m-%d %H:%M")})
    drafts = drafts[-TG_MAX_DRAFTS:]
    _save_j(TG_DRAFTS_FILE, drafts)
    return (f"📝 TG DRAFT SAVED ({did}) — net par KUCH NAHIN gaya:\n"
            f"   {tgt['label']} ← {clean[:80]}"
            f"{'…' if len(clean) > 80 else ''}\n"
            f"   Bhejne ke liye: 'tg send {did}' — APPROVAL + cap 20/din")


def drafts_list():
    d = _load_j(TG_DRAFTS_FILE, [])
    if not d:
        return ("📝 Koi TG draft nahi — 'tg draft <chat|idx> | <text>' se "
                "banao (DRAFT kuch nahi bhejta)")
    ob = _load_j(TG_OUTBOX_FILE, [])
    day = time.strftime("%Y-%m-%d")
    sent = sum(1 for e in ob if str(e.get("ts", "")).startswith(day))
    lines = [f"📝 TG DRAFTS — {len(d)} | aaj send {sent}/{TG_DAILY_CAP}"]
    for e in d:
        lines.append(f"  • {e['id']} ({e['chat']}) — {e['text'][:55]!r}")
    return "\n".join(lines)


def rm(did):
    d = _load_j(TG_DRAFTS_FILE, [])
    keep = [e for e in d if str(e.get("id")) != str(did)]
    if len(keep) == len(d):
        return f"❌ Draft {did} nahi mila — 'tg drafts'"
    _save_j(TG_DRAFTS_FILE, keep)
    return f"🗑️ Draft {did} deleted"


def send(did):
    """APPROVAL GATE — explicit call par hi bhejta. Cap + verify + audit."""
    tok = _token()
    if not tok:
        return status()
    d = _load_j(TG_DRAFTS_FILE, [])
    entry = next((e for e in d if str(e.get("id")) == str(did)), None)
    if not entry:
        return f"❌ Draft {did} nahi mila — 'tg drafts'"
    from brain.whatsapp_layer import can_send, record_outbox
    outbox = _load_j(TG_OUTBOX_FILE, [])
    allowed, n, cap = can_send(outbox, cap=TG_DAILY_CAP)
    if not allowed:
        return (f"🛑 TG DAILY CAP ({n}/{cap}) — aaj ka limit khatam "
                f"(kal try karo, safety)")
    chat_id = entry.get("chat_id")
    label = entry.get("chat", "?")
    if not chat_id:
        c = str(label).strip()
        if not c.startswith("@"):
            return ("🛑 chat_id gayab aur chat '@username' bhi nahi — "
                    f"'tg inbox' ke baad dobara draft banao ({did})")
    params = {"text": entry.get("text", ""), "parse_mode": ""}
    res = _tg("sendMessage", {**({"chat_id": chat_id} if chat_id else
                                 {"chat_id": label}), "text": params["text"]},
              tok)
    if not res:
        return ("❌ send fail (API/net/token?) — kuch nahi bha ja, "
                "draft salamat hai")
    got = res.get("text") if isinstance(res, dict) else None
    if (got or "").strip() != str(entry.get("text", "")).strip():
        return ("🛑 POST-VERIFY fail — API ne jawab diya lekin text "
                "match nahi. Khud check karo (draft intact hai)")
    outbox, newn, _a = record_outbox(
        outbox, entry.get("text", ""), label,
        path=TG_OUTBOX_FILE, keep=TG_DAILY_CAP * 40)
    _save_j(TG_DRAFTS_FILE,
            [e for e in _load_j(TG_DRAFTS_FILE, [])
             if str(e.get("id")) != str(did)])
    return (f"✅ TG SENT ({did} → {label}) — {newn}/{TG_DAILY_CAP} aaj "
            f"\n   Audit: tg_outbox.json")


def telegram_command(text=""):
    t = str(text or "").strip()
    low = t.lower()
    if not low or low in ("help", "tg help", "commands"):
        return (f"🤖 TELEGRAM v1.0\n"
                f"  tg status            — bot/token/counts/token mask\n"
                f"  tg inbox [n]         — getUpdates read + chat-map\n"
                f"  tg draft <chat|idx> | <text> — DRAFT (hold)\n"
                f"  tg drafts            — list + aaj ka send count\n"
                f"  tg rm <id>           — draft delet\n"
                f"  tg send <id>         — APPROVAL + cap {TG_DAILY_CAP}/din")
    if low.startswith("status"):
        return status()
    if low.startswith("inbox"):
        n = low.split()
        limit = int(n[2]) if len(n) > 2 and n[2].isdigit() else 10
        return inbox(limit)
    if low.startswith("drafts"):
        return drafts_list()
    if low.startswith("rm "):
        return rm(low.split()[1])
    if low.startswith("send "):
        return send(low.split()[1])
    if low.startswith(("draft ",)):
        rest = t.split(None, 2)[2] if len(t.split(None, 2)) > 2 else ""
        if "|" in rest:
            chat, msg = rest.split("|", 1)
            return draft(chat.strip(), msg.strip())
        return "❌ Format: tg draft <chat|idx> | <message>"
    return telegram_command("help")


if __name__ == "__main__":
    print(telegram_command("help"))
