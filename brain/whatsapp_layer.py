"""
OKTIMAS WHATSAPP LAYER v1.0 — Draft-and-Hold (Safety-First)
=============================================================
Blueprint #2 — Communication layer: "sab se zyada value wala".

PHILOSOPHY (QAIDA): OKTIMAS WhatsApp pe KABHI khud se kuch NAHI bhejta.
- READ sab kuch theek hai (inbox, open, read) — ye harm nahi karta.
- SENDING sirf Hassan ke explicit 'wa send <id>' se hoga (aur ye tool
  registry ke approval gate se bhi guzarta hai — default approval).
- Draft WhatsApp pe JAATA hi nahi — sirf local file (brain/whatsapp_drafts.json).
- Daily cap (default 20/day) + send text verify-hoti hai post hone se
  pehle (compose mein wahi text jo draft mein tha) — fail ho to ABORT.

Tech: hamara Browser Layer v1.1 (Playwright + system Chrome +
browser_profile/ persistent login) — WA Web ek baar QR scan, phir hamesha
login rehta hai. Koi API key nahi, koi Twilio nahi.

Commands (registry tools):
  wa        → status/help
  wa inbox  → visible chats (naam + preview, index)
  wa open <n>            → chat kholo (read-only)
  wa read <n> [lines]    → recent messages extract
  wa draft <n> <text>    → draft save (WhatsApp pe kuch nahi jata)
  wa drafts / wa rm <id> → drafts manage
  wa send <id>           → APPROVAL KE BAAD send + audit log
=============================================================
"""
import os
import re
import json
import time
import uuid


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


WA_URL = "https://web.whatsapp.com"
DRAFTS_FILE = "brain/whatsapp_drafts.json"
OUTBOX_FILE = "brain/whatsapp_outbox.json"
WA_MAX_LEN = 4000          # ek message ki max length
WA_MAX_DRAFTS = 50         # store mein max drafts
WA_DAILY_CAP = 20          # din mein max sends (safety)
OUTBOX_KEEP = 200          # audit log max entries
QR_HINTS = ("scan me", "scan qr", "use whatsapp on your computer",
            "keep me signed in", "download whatsapp")


# ---------------- module-level helpers (offline-testable) ----------------
def _load_json(path, default):
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    return json.loads(json.dumps(default))


def _save_json(path, data):
    try:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def sanitize_text(text, max_len=WA_MAX_LEN):
    """Draft text saaf karo: line-endings fix, rakh rahe hain, cap 4000.

    WA pe WhatsApp reformats nahi hoga — hum bhejne se PEHLE hi yahan
    exact shape tay karte hain jo compose box mein le jaayega.
    """
    t = str(text or "").replace("\r\n", "\n").replace("\r", "\n")
    lines = [ln.rstrip() for ln in t.split("\n")]
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    t = "\n".join(lines)
    if len(t) > max_len:
        t = t[:max_len].rstrip()
    return t.strip()


def load_drafts(path=DRAFTS_FILE):
    d = _load_json(path, [])
    return d if isinstance(d, list) else []


def save_drafts(drafts, path=DRAFTS_FILE):
    _save_json(path, drafts[-WA_MAX_DRAFTS:])


def add_draft(drafts, text, chat_index=0, chat_name="", max_n=WA_MAX_DRAFTS):
    """Naya draft entry banao (id auto) — pooora list (trim) wapas."""
    clean = sanitize_text(text)
    # uuid suffix: same-second drafts bhi UNIQUE ids rakhte hain
    did = "d" + time.strftime("%y%m%d%H%M%S") + uuid.uuid4().hex[:4]
    entry = {"id": did, "text": clean,
             "chat_index": int(chat_index), "chat_name": str(chat_name)[:60],
             "ts": time.strftime("%Y-%m-%d %H:%M")}
    drafts = list(drafts) + [entry]
    if len(drafts) > max_n:
        drafts = drafts[-max_n:]
    return drafts, did, entry


def remove_draft(drafts, draft_id):
    """Draft delete karо (id match) — (new_list, deleted_bool)."""
    kept = [d for d in drafts if str(d.get("id")) != str(draft_id)]
    return kept, len(kept) < len(drafts)


def load_outbox(path=OUTBOX_FILE):
    d = _load_json(path, [])
    return d if isinstance(d, list) else []


def count_today(outbox, day=None):
    """Aaj ke sends ki ginti — 'YYYY-MM-DD' prefix match."""
    day = day or time.strftime("%Y-%m-%d")
    return sum(1 for e in outbox if str(e.get("ts", "")).startswith(day))


def can_send(outbox, cap=WA_DAILY_CAP):
    """(allowed, count_today, cap) — din ka cap safety deta hai."""
    n = count_today(outbox)
    return (n < cap), n, cap


def record_outbox(outbox, text, chat_name="", path=OUTBOX_FILE,
                  cap=WA_DAILY_CAP, keep=OUTBOX_KEEP):
    """Send record karo (audit trail) — naya list + (count, allowed) wapas."""
    entry = {"ts": time.strftime("%Y-%m-%d %H:%M:%S"),
             "text": str(text)[:500],
             "chat": str(chat_name)[:60]}
    outbox = (list(outbox) + [entry])[-keep:]
    _save_json(path, outbox)
    n = count_today(outbox)
    return outbox, n, (n < cap)


# ---------------- WhatsApp Web DOM readers (JS) ----------------
WA_SIDE_JS = """() => {
  const side = document.querySelector('#side');
  if (!side) return {ok: false, reason: 'no-side'};
  const items = side.querySelectorAll('[role="listitem"]');
  const out = [];
  for (const el of items) {
    const nameEl = el.querySelector('span[title]');
    const name = nameEl ? nameEl.getAttribute('title') : '';
    if (!name) { continue; }
    const lines = (el.innerText || '').split('\\n').filter(Boolean);
    out.push({name: name,
              preview: (lines[lines.length - 1] || '').slice(0, 90)});
    if (out.length >= 40) break;
  }
  return {ok: true, count: out.length, chats: out};
}"""


WA_MSGS_JS = """() => {
  const main = document.querySelector('#main');
  if (!main) return {ok: false, reason: 'no-chat-open'};
  const bubbles = Array.from(main.querySelectorAll('div[data-id]'));
  const out = [];
  for (const b of bubbles.slice(-30)) {
    const out_icon = b.querySelector('[data-icon="msg-dblcheck"], '
        + '[data-icon="msg-check"], [data-icon="msg-dblcheck-ack"]');
    const t = (b.innerText || '').trim();
    if (!t) continue;
    out.push(((out_icon ? 'OUT: ' : 'IN:  ')
              + t.replace(/\\n/g, ' | ')).slice(0, 500));
  }
  return {ok: true, count: out.length, msgs: out};
}"""


WA_QR_JS = """() => {
  const body = (document.body.innerText || '').toLowerCase();
  const qr = !!document.querySelector('canvas[aria-label*="Scan"], '
      + 'div[data-ref]');
  return {qr: qr, hints: body.slice(0, 300)};
}"""


WA_COMPOSE_FIND_JS = """() => {
  const el = document.querySelector('#main div[contenteditable="true"]');
  if (el) { el.focus(); return true; }
  return false;
}"""

WA_COMPOSE_READ_JS = """() => {
  const el = document.querySelector('#main div[contenteditable="true"]');
  return el ? (el.innerText || '') : null;
}"""


def _classify_qr(qr_result):
    """Login screen detect (module-level — golden-testable)."""
    qr = bool(qr_result.get("qr"))
    body = str(qr_result.get("hints", "")).lower()
    hit = any(h in body for h in QR_HINTS)
    return qr or hit


# ---------------- engine ----------------
class WhatsAppAgent:
    def __init__(self, engine=None):
        self.engine = engine or _get_browser_engine()
        self._page = None

    # ---- setup (engine.lock ke andar chalana hi hai) ----
    def _setup_locked(self, load=True, create=False):
        """WA tab dhoondo (create optional) — True/False. Lock held chahiye."""
        if not self.engine._ensure():
            return False
        page = self.engine.find_tab("web.whatsapp.com")
        if not page:
            if not create:
                return False
            page = self.engine.ensure_tab("web.whatsapp.com", WA_URL)
            if not page:
                return False
        if self._need_fresh_load(page, load):
            try:
                page.goto(WA_URL, timeout=45000,
                          wait_until="domcontentloaded")
            except Exception as e:
                _sf_log(__file__, 0, e)
                return False
        self._page = page
        return True

    def _need_fresh_load(self, page, load):
        """WA site jo band khuli hai to reload zaroori."""
        if not load:
            return False
        try:
            u = page.url or ""
        except Exception as _e:
            return True
        return "web.whatsapp.com" not in u

    def _wa_ready_locked(self):
        """Page par #side hai (login ho chuka)? — check via JS."""
        try:
            return bool(self._page.evaluate(
                "!!document.querySelector('#side')"))
        except Exception as _e:
            return False

    def _qr_locked(self):
        try:
            return _classify_qr(self._page.evaluate(WA_QR_JS) or {})
        except Exception as _e:
            return False

    # ---- public commands ----
    def status(self):
        en = self.engine
        with en.lock:
            if not en._ensure():
                return ("💬 WhatsApp: browser band hai — pehle "
                        "'browser start' phir 'wa inbox'")
            if not self._setup_locked(load=False):
                return ("💬 WhatsApp tab khula nahi — 'wa inbox' likho "
                        "(khud tab khol dega)")
            if self._qr_locked():
                return ("💬 WhatsApp: LOGIN NAAHI HUI — QR screen dikh rahi hai."
                        "\n   ↪ Phone se WhatsApp → Linked Devices → QR scan."
                        "\n   Profile persistent hai — EK BAIR scan, hamesha rahega."
                        "\n   Scan ke baad 'wa inbox' chalao.")
            ready = self._wa_ready_locked()
            try:
                tabs = len(en._ctx.pages)
            except Exception as _e:
                tabs = 0
            return (f"💬 WhatsApp: {'LIVE ✅' if ready else 'LOAD WAITING…'}"
                    f" | browser tabs: {tabs}\n"
                    f"   Commands: wa inbox | wa read <n> | wa draft <n> <text> |"
                    f" wa drafts | wa send <id>")

    def inbox(self):
        en = self.engine
        with en.lock:
            if not self._setup_locked(create=True):
                return "❌ Browser nahi chala — 'browser start' karo"
            if self._qr_locked():
                return "💬 WhatsApp pehle login karo — 'wa status' dekho"
            try:
                self._page.wait_for_selector("#side", timeout=10000)
                data = self._page.evaluate(WA_SIDE_JS)
            except Exception as e:
                _sf_log(__file__, 0, e)
                return (f"❌ Chats nahi mile: {str(e)[:80]} — WhatsApp Web "
                        f"load hone mein der ho sakti hai, dobara try karo")
            if not data or not data.get("ok"):
                return ("❌ Chats list nahi mili — WhatsApp design badal "
                        "gaya hoga, 'browser snapshot' dekho")
            chats = data.get("chats", [])
            if not chats:
                return "💬 Koi chat visible nahi (all read ya load pending)"
            lines = [f"💬 WHATSAPP INBOX — {len(chats)} chats visible"]
            for i, c in enumerate(chats, 1):
                lines.append(f"  {i}. {c['name']} — {c['preview']}")
            lines.append("→ 'wa read 2' | 'wa draft 2 <text>' jaise use karo")
            return "\n".join(lines)

    def open_chat(self, chat_index):
        en = self.engine
        with en.lock:
            _, r = self._open_locked(chat_index)
            return r

    def _open_locked(self, chat_index):
        """Chat khoolo list se — (ok, msg). Engine.lock held hona chahiye."""
        if not self._setup_locked(create=True):
            return False, "❌ Browser nahi chala"
        if self._qr_locked():
            return False, "💬 WhatsApp pehle login karo — 'wa status'"
        try:
            self._page.wait_for_selector("#side", timeout=10000)
        except Exception as e:
            return False, f"❌ Chat list load nahi hui: {str(e)[:80]}"
        try:
            clicked = self._page.evaluate(
                """(idx) => {
                     const side = document.querySelector('#side');
                     const items = side.querySelectorAll('[role=\"listitem\"]');
                     const el = items[idx - 1];
                     if (!el) return false;
                     el.click();
                     return true;
                   }""", int(chat_index))
        except Exception as e:
            return False, f"❌ Chat click fail: {str(e)[:80]}"
        if not clicked:
            return False, f"❌ Chat #{chat_index} nahi mila — 'wa inbox' dekho"
        try:
            self._page.wait_for_timeout(700)
        except Exception as _e:
            pass
        return True, f"✅ Chat #{chat_index} khul gaya"

    def read(self, chat_index, max_msgs=30):
        en = self.engine
        with en.lock:
            ok, r = self._open_locked(chat_index)
            if not ok:
                return r
            try:
                self._page.wait_for_selector("#main", timeout=8000)
                data = self._page.evaluate(WA_MSGS_JS)
            except Exception as e:
                _sf_log(__file__, 0, e)
                return f"❌ Messages nahi mile: {str(e)[:80]}"
            if not data or not data.get("ok"):
                return "❌ Chat body nahi mili — chat khulna confirm karo"
            msgs = (data.get("msgs") or [])[-int(max_msgs):]
            if not msgs:
                return f"💬 Chat #{chat_index}: koi message bubble nahi mila"
            lines = [f"💬 CHAT #{chat_index} — last {len(msgs)} messages:",
                     "─" * 40]
            lines += ["  " + m for m in msgs]
            return "\n".join(lines)

    def draft(self, chat_index, text):
        """Draft SAVE karо — WhatsApp pe KUCH nahi jata (safety!)."""
        clean = sanitize_text(text)
        if not clean:
            return "❌ Text khāli na ho — 'wa draft <n> <apna message>'"
        if not (1 <= int(chat_index) <= 40):
            return "❌ Chat index 1–40 hona chahiye ('wa inbox' dekho)"
        drafts = load_drafts()
        drafts, did, _entry = add_draft(drafts, clean, chat_index, "")
        save_drafts(drafts)
        return (f"📝 DRAFT SAVED ({did}) — WhatsApp pe kuch JATA NAHI:\n"
                f"   chat #{chat_index} ← {clean[:80]}"
                f"{'…' if len(clean) > 80 else ''}\n"
                f"   Bhejne ke liye: 'wa send {did}' — APPROVAL ZAROORI hai")

    def drafts(self):
        d = load_drafts()
        if not d:
            return ("📝 Koi draft nahi — 'wa draft <n> <text>' se banao"
                    "\n   Fitrat: DRAFT kuch nahi bhejta — send sirf "
                    "approval par")
        lines = [f"📝 DRAFTS — {len(d)} (WA_DAILY send cap "
                 f"{WA_DAILY_CAP}/din)"]
        for e in d:
            lines.append(f"  • {e['id']} (chat {e['chat_index']}) "
                         f"— {e['text'][:55]!r} — {e['ts']}")
        return "\n".join(lines)

    def rm(self, draft_id):
        drafts = load_drafts()
        drafts, removed = remove_draft(drafts, draft_id)
        if removed:
            save_drafts(drafts)
            return f"🗑️ Draft {draft_id} deleted"
        return f"❌ Draft {draft_id} nahi mila — 'wa drafts' dekho"

    def send(self, draft_id):
        """APPROVAL GATE — sirf explicit call par: chat kholo, text
        verify, phir bhejjo. Safety-fail ho to KUCH nahi jata."""
        en = self.engine
        drafts = load_drafts()
        entry = next((d for d in drafts if str(d.get("id")) == str(draft_id)),
                     None)
        if not entry:
            return f"❌ Draft {draft_id} nahi mila — 'wa drafts' dekho"
        outbox = load_outbox()
        allowed, count, cap = can_send(outbox)
        if not allowed:
            return (f"🛑 DAILY CAP ({count}/{cap}) — aaj ka send limit "
                    f"khatam. Kal try karo (safety)")
        with en.lock:
            ok, r = self._open_locked(entry.get("chat_index", 0))
            if not ok:
                return r
            try:
                self._page.wait_for_selector(
                    "#main div[contenteditable=\"true\"]", timeout=8000)
            except Exception as e:
                return f"❌ Compose box nahi mila — {str(e)[:80]}"
            # ---- compose PRE-CLEAR (half-written text merge se safety) ----
            text = entry.get("text", "")
            try:
                self._page.evaluate(WA_COMPOSE_FIND_JS)
                pre = (self._page.evaluate(WA_COMPOSE_READ_JS) or "").strip()
                if pre:
                    self._page.keyboard.press("Control+a")
                    self._page.keyboard.press("Backspace")
                    self._page.wait_for_timeout(200)
            except Exception as e:
                return f"❌ Compose clear nahi hua — {str(e)[:80]}"
            try:
                self._page.evaluate(WA_COMPOSE_FIND_JS)
                self._page.keyboard.type(text, delay=10)
                self._page.wait_for_timeout(300)
            except Exception as e:
                return f"❌ Text type nahi hua — {str(e)[:80]}"
            # ---- VERIFY: compose ka text EXACT wahi hona chahiye ----
            comp_text = self._page.evaluate(WA_COMPOSE_READ_JS)
            if (comp_text or "").strip() != text.strip():
                return ("🛑 SAFETY ABORT — compose text draft se mila "
                        "naahi (fark hai). KUCH NAHI BHAJA. "
                        "Compose khud clear karo aur dobara try.")
            # ---- SEND ----
            try:
                sent = self._page.evaluate(
                    """() => {
                      const btn = document.querySelector(
                        '#main [data-icon=\"send\"]');
                      if (btn) { btn.closest('[role=\"button\"], button,'
                        + 'span, div') || btn; btn.click(); return true; }
                      return false;
                    }""")
                if not sent:
                    self._page.keyboard.press("Enter")
                self._page.wait_for_timeout(700)
            except Exception as e:
                return f"❌ Send fail — {str(e)[:80]}"
            # ---- post-send verify: compose khali hona chahiye ----
            comp_after = self._page.evaluate(WA_COMPOSE_READ_JS)
            if (comp_after or "").strip():
                return ("⚠️ Send ho sakta hai nahi — compose khali nahi "
                        "hota. FAIL-SAFE: kuch bhja ho sakta hai nahi, "
                        "khud check karо")
            outbox, n, _allowed = record_outbox(
                outbox, text, entry.get("chat_name", ""))
            return (f"✅ SENT via draft {draft_id} — "
                    f"{n}/{WA_DAILY_CAP} aaj ke sends\n"
                    f"   Audit: {OUTBOX_KEEP}-entry log mein record")

    # ---- v1.1 unread badges + media list (browser-scan only, READ-only) ----
    UNREAD_JS = """() => {
      const side = document.querySelector('#side');
      if (!side) return {ok: false, reason: 'no-side'};
      const items = side.querySelectorAll('[role="listitem"]');
      const out = [];
      for (const el of items) {
        const nameEl = el.querySelector('span[title]');
        const name = nameEl ? nameEl.getAttribute('title') : '';
        if (!name) continue;
        let badge = el.querySelector(
          'span[aria-label*="unread" i], [data-icon="unread-badge"]');
        if (!badge) continue;
        const t = (badge.getAttribute('aria-label')
                   || badge.textContent || '').trim();
        const m = t.match(/(\\d+)/);
        const n = m ? parseInt(m[1], 10) : 1;
        if (n > 0) out.push({name: name, unread: n});
        if (out.length >= 40) break;
      }
      return {ok: true, count: out.length, unread: out};
    }"""

    MEDIA_JS = """() => {
      const main = document.querySelector('#main');
      if (!main) return {ok: false, reason: 'no-chat-open'};
      const kinds = {img: 0, audio: 0, video: 0, doc: 0};
      const last = [];
      main.querySelectorAll('[data-icon]').forEach(ic => {
        const k = (ic.getAttribute('data-icon') || '');
        if (k.includes('ptt') || k.includes('audio')) { kinds.audio++;
          if (last.length < 6) last.push('🎙 audio'); }
        else if (k.includes('image')) { kinds.img++;
          if (last.length < 6) last.push('🖼 image'); }
        else if (k.includes('video')) { kinds.video++;
          if (last.length < 6) last.push('🎬 video'); }
        else if (k.includes('doc')) { kinds.doc++;
          if (last.length < 6) last.push('📄 document'); }
      });
      return {ok: true, kinds: kinds, last: last};
    }"""

    def unread(self):
        """Unread chats — READ-only browser scan (koi click nahi, koi
        message read-mark nahi hota)."""
        en = self.engine
        with en.lock:
            if not self._setup_locked(create=False):
                return "❌ Browser/WhatsApp tab nahi — 'wa inbox' pehle"
            if self._qr_locked():
                return "💬 WhatsApp pehle login karo — 'wa status'"
            try:
                data = self._page.evaluate(self.UNREAD_JS)
            except Exception as e:
                return f"❌ Unread scan fail: {str(e)[:80]}"
            if not data or not data.get("ok"):
                return ("ℹ️ Unread badge scan nahi kar saka — WhatsApp layout "
                        "badal gaya hoga. 'wa inbox' direct dekho")
            items = data.get("unread", [])
            if not items:
                return "✅ Koi UNREAD nahi — sab parha hua"
            total = sum(int(x.get("unread", 0)) for x in items)
            lines = [f"🔵 UNREAD: {len(items)} chats, {total} messages"]
            for x in items[:25]:
                lines.append(f"  • {x['name']} — {x['unread']}")
            lines.append("→ 'wa inbox' + 'wa read <n>' — badge par "
                         "click nahi kiya (read-mark NAHI hota)")
            return "\n".join(lines)

    def media(self):
        """Kholte chat ke media ka summary (READ-only; khud download
        NAHI karta — safety)."""
        en = self.engine
        with en.lock:
            if not self._setup_locked(create=False):
                return "❌ Browser/WhatsApp tab nahi — chat khol ke aao"
            if self._qr_locked():
                return "💬 WhatsApp pehle login karo — 'wa status'"
            try:
                data = self._page.evaluate(self.MEDIA_JS)
            except Exception as e:
                return f"❌ Media scan fail: {str(e)[:80]}"
            if not data or not data.get("ok"):
                return ("ℹ️ Media info nahi mili — koi chat khula hai? "
                        "('wa open <n>' phir 'wa media')")
            k = data.get("kinds", {})
            total = int(k.get("img", 0)) + int(k.get("audio", 0)) + \
                int(k.get("video", 0)) + int(k.get("doc", 0))
            if not total:
                return "ℹ️ Is chat mein koi media icon nahi dikh raha"
            lines = [f"📎 MEDIA this chat: 🖼{k.get('img', 0)} "
                     f"🎙{k.get('audio', 0)} 🎬{k.get('video', 0)} "
                     f"📄{k.get('doc', 0)}"]
            last = data.get("last", [])
            if last:
                lines.append("  akhri: " + ", ".join(last))
            lines.append("(download apne aap nahi hota — chahiye to "
                         "'browser click <download>' bolo, "
                         "phir 'browser waitdownload')")
            return "\n".join(lines)

    # ---- diagnostic snapshot hook (from browser layer v1.1) ----
    def snapshot_hint(self):
        return ("Diagnose ke liye: 'browser snapshot' (engine active tab "
                "dikhata hai) — WA tab chahiye to 'browser tabnew "
                "https://web.whatsapp.com' phir snapshot")


def _get_browser_engine():
    from brain.browser_layer import browser_engine
    return browser_engine


wa_agent = WhatsAppAgent()
