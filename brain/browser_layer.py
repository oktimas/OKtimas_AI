"""
OKTIMAS BROWSER LAYER v1.1 — Playwright (system Chrome, persistent login)
=========================================================================
Blueprint #1 — Browser layer:
- PERSISTENT LOGIN: browser_profile/ user_data_dir → har site mein EK BAAR
  login kaafi (cookies/sessions hamesha bache rehte hain)
- MULTI-TAB: tabs list + switch + naya tab (tabnew)
- FORMS: fill(field, text) — PEHLE Playwright locator (label/placeholder/
  textbox, auto-wait built-in), phir snapshot coordinate fallback
- AUTO-WAIT: locator actions Playwright ke built-in auto-wait use karte
  hain — fixed sleeps sirf fallback path mein
- DOWNLOAD: accept_downloads + auto-save browser_profile/downloads/
- SCRAPING: text() (page ka main text), snapshot() (DOM elements tree)
- PRICE TRACKING: track_price() — price record + change alert
- SMART ELEMENTS: DOM snapshot exact naam + center coords deta hai
  (site redesign par bhi naam se click — coordinate fallback)
- CAPTCHA/2FA ALERT: har action ke baad detect → beep + alert message
- HEADLESS MODE: 'browser start headless' (ya OKTIMAS_BROWSER_HEADLESS=1)
  — background/speed kaam ke liye
- COOKIES I/O: 'browser cookies save|list|load <name>' — login export/
  import local JSON (browser_profile/cookies/, path-traversal safe,
  shape-validated Playwright storage-state)
- CLICK BY INDEX: 'browser click 12' — snapshot list ka nth element
- WAIT-FOR-TEXT: 'browser wait <text> [secs]' — slow sites ka wait
- SCREENSHOT: 'browser shot [name]' — browser_profile/screenshots/

Sync API — sab public calls self.lock se guzarte hain (thread-safe).
=========================================================================
"""
import os
import re
import json
import time
import uuid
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


PROFILE_DIR = "browser_profile"
DOWNLOAD_DIR = os.path.join(PROFILE_DIR, "downloads")
PRICES_FILE = "brain/browser_prices.json"

CAPTCHA_HINTS = ("captcha", "verify you are human", "are you a robot",
                 "i'm not a robot", "recaptcha", "cloudflare",
                 "security check", "verification code", "enter otp",
                 "2-step verification", "two-factor", "confirm it's you",
                 "prove you are human")

TABLE_JS = """() => {
  const out = [];
  document.querySelectorAll('table').forEach(tb => {
    const rows = [];
    tb.querySelectorAll('tr').forEach(tr => {
      const cells = [];
      tr.querySelectorAll('th,td').forEach(c =>
        cells.push((c.textContent || '').trim().slice(0, 80)));
      if (cells.some(c => c !== '')) rows.push(cells.slice(0, 12));
    });
    if (rows.length) out.push(rows.slice(0, 40));
  });
  return out.slice(0, 5);
}"""

SNAPSHOT_JS = """() => {
  const out = [];
  const els = document.querySelectorAll(
    'a,button,input,select,textarea,[role="button"],[role="link"],[onclick]');
  for (const e of els) {
    const r = e.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) continue;
    if (r.top < 0 || r.top > window.innerHeight) continue;
    const name = (e.innerText || e.value || e.getAttribute('placeholder') ||
      e.getAttribute('aria-label') || e.getAttribute('name') || '')
      .trim().replace(/\\s+/g, ' ').slice(0, 60);
    out.push({tag: e.tagName.toLowerCase(),
              type: e.getAttribute('type') || '',
              name: name,
              x: Math.round(r.left + r.width / 2),
              y: Math.round(r.top + r.height / 2)});
    if (out.length >= 60) break;
  }
  return {title: document.title, url: location.href,
          elements: out,
          text: (document.body.innerText || '').slice(0, 1200)};
}"""


# ---------------- price tracking (module-level — testable) ----------------
def _load_json(path, default):
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    return default


def _save_json(path, data):
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def extract_price(text):
    """Text mein se pehla price nikalta hai: 'Rs 1,299', '$49.99', 'PKR 5000'."""
    t = (text or "").lower().replace("\xa0", " ")
    m = re.search(r'(?:rs\.?|pkr|₨|\$|usd|eur|£)\s*([0-9][0-9,]*(?:\.[0-9]{1,2})?)',
                  t)
    if m:
        return float(m.group(1).replace(",", ""))
    m = re.search(r'([0-9][0-9,]*(?:\.[0-9]{1,2})?)\s*(?:rs|pkr|usd)\b', t)
    if m:
        return float(m.group(1).replace(",", ""))
    return None


def record_price(label, price, path=PRICES_FILE, limit=20):
    """Price store karo, purana price wapas do (None agar pehli dafa)."""
    data = _load_json(path, {})
    old = data.get(label, {}).get("price")
    hist = data.get(label, {}).get("history", [])
    hist.append({"p": price, "t": time.strftime("%Y-%m-%d %H:%M")})
    data[label] = {"price": price, "prev": old,
                   "ts": time.strftime("%Y-%m-%d %H:%M"),
                   "history": hist[-limit:]}
    _save_json(path, data)
    return old


def detect_challenge(text):
    """Captcha/2FA hints detect karo — list of hits (khali = theek)."""
    t = (text or "").lower()
    return [h for h in CAPTCHA_HINTS if h in t]


# ---------------- v1.1 helpers (module-level — testable) ----------------
COOKIES_DIR = os.path.join(PROFILE_DIR, "cookies")
SHOTS_DIR = os.path.join(PROFILE_DIR, "screenshots")
MAX_COOKIES = 500

# ---------------- v1.2 SAFETY: sensitive navigation HOLD ----------------
# Blueprint #11: "browser mein bhi approval (login/payment pages par)".
# Ye URLs sensitive hain — navigation turant NahiN hoti, HOLD hota hai.
# Hassan ya approval flow 'browser confirm <token>' se jari karta hai.
# Order matters: pehle payment, phir bank, phir login.
SENSITIVE_URL_PATTERNS = {
    "payment": ("checkout", "payment", "billing", "cart", "purchase",
                "order-confirm", "/pay", "subscriptions"),
    "bank": ("bank", "transfer", "wallet", "withdraw", "payout", "upi",
             "swift", "iban"),
    "login": ("login", "log-in", "signin", "sign-in", "sign_in", "auth",
              "password", "2fa", "otp", "verify"),
}
HOLD_TTL = 300  # confirm token 5 min tak valid


def classify_sensitive_url(url):
    """URL → 'payment'/'bank'/'login' ya '' (sensitive nahi).

    Offline-testable pure function. http(s) hi check hota hai — file/
    about/data URLs par sensitive label nahi lagta.
    """
    u = str(url or "").lower().strip()
    if not u.startswith(("http://", "https://")):
        return ""
    for cat, keys in SENSITIVE_URL_PATTERNS.items():
        for k in keys:
            if k in u:
                return cat
    return ""


# ---------------- v1.3 per-site selector memory (module-level — offline test) ---
SITE_SELECTORS_FILE = os.path.join(PROFILE_DIR, "site_selectors.json")
MAX_SITE_FIELDS = 60


def _site_key(host):
    """Host URL/name ka tumhe normalise kar diya gaya hai — aam gardan: 'www.' aur port remove."""
    h = str(host or "").strip().lower()
    h = h.split("://")[-1].split(":")[0].split("/")[0]
    if h.startswith("www."):
        h = h[4:]
    return h


def _load_site_map():
    d = _load_json(SITE_SELECTORS_FILE, None)
    return d if isinstance(d, dict) else {}


def _save_site_map(m):
    try:
        os.makedirs(PROFILE_DIR, exist_ok=True)
        with open(SITE_SELECTORS_FILE, "w", encoding="utf-8") as f:
            json.dump(m, f, ensure_ascii=False, indent=1)
    except Exception as e:
        _sf_log(__file__, 0, e)


def site_selector_of(site_map, host, field):
    """Pure: (map, host, field) → css selector ya None (safety-filtered).

    Safety: sirf plain css-ish selectors (<=200 chars, javascript:/data:
    aur newline/;/{/} reject) — koi script injection selector nahi.
    """
    site = (site_map or {}).get(_site_key(host), {})
    sel = str(site.get(str(field or "").strip().lower(), "")).strip()
    if not sel or len(sel) > 200:
        return None
    low = sel.lower()
    if low.startswith(("javascript:", "data:", "http://", "https://")):
        return None
    if any(ch in sel for ch in "\n\r;>{}"):
        return None
    return sel


def _parse_secs(val, default=15.0, max_s=90.0):
    """'20' / 20 / None / jhooth → bounded float seconds (0 < s <= max)."""
    try:
        s = float(val) if str(val).strip() != "" else float(default)
    except (TypeError, ValueError):
        s = float(default)
    if s <= 0:
        s = float(default)
    return min(s, float(max_s))


def score_match(want, name):
    """Snapshot fallback ke liye 0–100 match score (case-insensitive).

    exact = 100, startswith = 80, contains = 60, khali/koi match = 0.
    """
    w, n = (want or "").lower().strip(), (name or "").lower().strip()
    if not n or not w:
        return 0
    if w == n:
        return 100
    if n.startswith(w):
        return 80
    if w in n:
        return 60
    return 0


def cookie_path(name):
    """Cookies file ka SAFE path — sirf [A-Za-z0-9_-] (traversal-proof)."""
    clean = re.sub(r"[^A-Za-z0-9_-]", "_", (name or "").strip())[:64]
    if not clean:
        clean = "default"
    return os.path.join(COOKIES_DIR, clean + ".json")


def cookie_ok(data):
    """Playwright storage-state shape check (offline validator).

    Valid: {"cookies": [{domain, name, ...}, ...], "origins": [..]} —
    cookies compulsory (0..MAX_COOKIES), har cookie mein domain + name.
    """
    if not isinstance(data, dict):
        return False
    cookies = data.get("cookies")
    if not isinstance(cookies, list) or len(cookies) > MAX_COOKIES:
        return False
    for c in cookies:
        if not isinstance(c, dict):
            return False
        if not c.get("domain") or c.get("name") is None:
            return False
    if not isinstance(data.get("origins", []), list):
        return False
    return True


def _locator_strategies(name):
    """Playwright auto-wait click strategies (strongest pehle).

    Har entry (kind, value) — engine inhe Playwright API se chalata hai
    (auto-wait built-in); offline golden tests yahan shape check karte
    hain taake engine ke faisle testable rahe.
    """
    tag = (name or "").strip()
    low = tag.lower()
    strat = [("role-button-exact", tag), ("role-link-exact", tag)]
    if low and low != tag:
        strat.append(("role-text-lower-exact", low))
    strat += [("role-tab-exact", tag), ("any-text", tag), ("section-head", tag)]
    return strat


# ---------------- engine ----------------
class BrowserEngine:
    _inst = None
    _inst_lock = threading.Lock()

    @classmethod
    def get(cls):
        with cls._inst_lock:
            if cls._inst is None:
                cls._inst = BrowserEngine()
            return cls._inst

    def __init__(self):
        self._pw = None
        self._ctx = None
        self._page = None
        self._last_download = None
        self._last_alert = None
        self._headless = False
        # RLock: composed layers (WhatsApp etc.) engine method ka nested
        # call sahi tareeqe se kar sake — same-thread re-entrance is needed.
        self.lock = threading.RLock()
        # v1.2 safety HOLD state (sensitive URLs)
        self._holds = {}       # token -> [url, category, ts]
        self._confirmed = {}   # url -> ts (confirmation TTL ke sath)

    # ---- v1.2 sensitive-URL HOLD helpers (offline-testable) ----
    def make_hold(self, url, category, now=None):
        """Naya CONFIRM token banao (5 min expiry). Returns token."""
        tok = uuid.uuid4().hex[:8]
        self._holds[tok] = [str(url), str(category),
                            time.time() if now is None else now]
        return tok

    def hold_confirm_ok(self, token, now=None):
        """Token valid + not expired → URL mark confirmed, (url | None)."""
        t = self._holds.pop(str(token or ""), None)
        if not t:
            return None
        url, _cat, ts = t
        ts2 = time.time() if now is None else now
        if ts2 - ts > HOLD_TTL:
            return None
        self._confirmed[url] = ts2
        return url

    def url_confirmed(self, url, now=None):
        """Ye URL abhi-touch confirm kiya hua hai? (HOLD skip ke liye)."""
        ts = self._confirmed.get(str(url or ""))
        if not ts:
            return False
        ts2 = time.time() if now is None else now
        if ts2 - ts > HOLD_TTL:
            try:
                self._confirmed.pop(url, None)
            except Exception as _e:
                _sf_log(__file__, 0, _e)
            return False
        return True

    def confirm_goto(self, token):
        """'browser confirm <tok>' — HOLD khola, phir navigation ki."""
        with self.lock:
            url = self.hold_confirm_ok(token)
            if not url:
                return ("❌ Token galat/expired — naya 'browser goto "
                        "<url>' try karo (HOLD 5 min)")
            return self._goto_locked(url)

    # ---- lifecycle ----
    def _ensure(self):
        if self._page is not None:
            return True
        try:
            from playwright.sync_api import sync_playwright
        except Exception:
            return False
        try:
            os.makedirs(PROFILE_DIR, exist_ok=True)
            os.makedirs(DOWNLOAD_DIR, exist_ok=True)
            self._pw = sync_playwright().start()
            self._ctx = self._pw.chromium.launch_persistent_context(
                user_data_dir=os.path.abspath(PROFILE_DIR),
                channel="chrome", headless=bool(self._headless),
                accept_downloads=True,
                viewport={"width": 1366, "height": 820})
            self._ctx.set_default_timeout(20000)
            pages = self._ctx.pages
            self._page = pages[0] if pages else self._ctx.new_page()
            self._page.on("download", self._on_download)
            return True
        except Exception as e:
            self._hard_close()
            raise RuntimeError(f"Browser launch fail: {str(e)[:120]}")

    def _hard_close(self):
        try:
            if self._ctx:
                self._ctx.close()
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        try:
            if self._pw:
                self._pw.stop()
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        self._ctx = None
        self._pw = None
        self._page = None

    def _on_download(self, download):
        try:
            os.makedirs(DOWNLOAD_DIR, exist_ok=True)
            path = os.path.join(DOWNLOAD_DIR, download.suggested_filename)
            download.save_as(path)
            self._last_download = path
        except Exception as e:
            self._last_download = f"❌ download fail: {e}"

    # ---- captcha / 2FA guard ----
    def _guard(self):
        """Har action ke baad: captcha/2FA check. Alert mile to beep + note."""
        try:
            html = self._page.content()[:300000]
        except Exception as _e:
            return ""
        hits = detect_challenge(html)
        if hits:
            self._last_alert = ", ".join(hits[:3])
            try:
                import winsound
                winsound.Beep(880, 400)
                winsound.Beep(660, 400)
            except Exception as _e:
                _sf_log(__file__, 0, _e)
            return (f"🚨 CAPTCHA/2FA ALERT — page par yeh mile: {self._last_alert}."
                    f" Main khud solve nahi karta (safety) — tum solve karo, "
                    f"phir bolo 'browser continue'.")
        return ""

    # ---- public API ----
    def start(self, mode=""):
        with self.lock:
            want_headless = str(mode or "").strip().lower() in ("headless", "bg", "background")
            try:
                if os.getenv("OKTIMAS_BROWSER_HEADLESS", "").strip()[:1].lower() in ("1", "t", "y"):
                    want_headless = True
            except Exception as _e:
                _sf_log(__file__, 0, _e)
            if self._page is not None and want_headless != bool(self._headless):
                # Mode tabdeel — naya context chahiye (restart safe)
                self._hard_close()
            self._headless = want_headless
            try:
                if not self._ensure():
                    return ("❌ playwright nahi mila — pip install playwright "
                            "(Chrome system ka use hota hai, download nahi)")
            except RuntimeError as e:
                return f"❌ {e}"
            how = "HEADLESS (window nahi dikhegi)" if self._headless else "window ke sath"
            return (f"🌐 BROWSER LIVE — system Chrome, {how}, persistent "
                    "profile (browser_profile/)\n"
                    "   Login EK BAAR karo — hamesha yaad rahega. "
                    "Commands: browser goto/snapshot/click/fill/text/tabs/track/"
                    "wait/shot/tabnew/cookies")

    def stop(self):
        with self.lock:
            self._hard_close()
            return "🌐 Browser band ho gaya (profile saved — login bache ga)"

    def status(self):
        with self.lock:
            if not self._page:
                return "🌐 Browser: band (browser start karo)"
            try:
                n = len(self._ctx.pages)
                url = self._page.url
            except Exception as _e:
                n, url = 0, "?"
            prof = 0
            for _, _, files in os.walk(PROFILE_DIR):
                for f in files:
                    try:
                        prof += os.path.getsize(os.path.join(_, f))
                    except Exception as _e:
                        _sf_log(__file__, 0, _e)
            try:
                sets = len([f for f in os.listdir(COOKIES_DIR)
                            if f.endswith(".json")])
            except Exception as _e:
                sets = 0
            mode = "headless" if self._headless else "window"
            return (f"🌐 Browser: LIVE ({mode}) | tabs: {n} | page: {url[:70]}\n"
                    f"   Profile: {prof // 1024}KB (is mein logins saved) | "
                    f"cookie-sets: {sets}\n"
                    f"   Last download: {self._last_download or 'koi nahi'}\n"
                    f"   Last alert: {self._last_alert or 'koi nahi'}")

    def goto(self, url):
        with self.lock:
            return self._goto_locked(url)

    def _goto_locked(self, url):
        """goto ka internal version — lock pehle se held ho (no re-lock)."""
        if not self._ensure():
            return "❌ Browser start nahi hua — pehle 'browser start'"
        url = (url or "").strip()
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        # v1.2 SAFETY: sensitive page (login/payment/bank) → HOLD, khabardar
        try:
            # agar is URL pehle confirm ho chuka (TTL), seedha jao
            if self.url_confirmed(url):
                url = url  # pass — navigation neeche hoti hai
            else:
                raw = url if url.startswith(("http://", "https://")) else (
                    "https://" + url)
                cat = classify_sensitive_url(raw)
                if cat:
                    tok = self.make_hold(raw, cat)
                    return (f"🛑 SENSITIVE PAGE HOLD ({cat.upper()}) — "
                            f"navigation NahiN hui.\n   {raw[:90]}\n"
                            f"   Approval chahiye: 'browser confirm {tok}' "
                            f"(5 min valid)\n   Khabardaar: is page par "
                            f"password/bank details apne aap fill NahiN "
                            f"karunga (safety rule)")
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        try:
            self._page.goto(url, timeout=30000, wait_until="domcontentloaded")
            self._page.wait_for_timeout(1200)
        except Exception as e:
            return f"❌ goto fail: {str(e)[:100]}"
        alert = self._guard()
        title = self._safe(lambda: self._page.title(), "?")
        return f"✅ {self._page.url[:80]} — '{title[:50]}'" + (f"\n{alert}" if alert else "")

    def snapshot(self):
        with self.lock:
            if not self._page:
                return "❌ Browser band hai"
            data = self._safe(lambda: self._page.evaluate(SNAPSHOT_JS))
            if not data:
                return "❌ snapshot fail"
            lines = [f"🌐 {data.get('title', '?')[:60]} — {data.get('url', '')[:70]}"]
            for i, e in enumerate(data.get("elements", []), 1):
                nm = e.get("name") or "(no name)"
                lines.append(f"  {i}. [{e.get('tag')}{':' + e.get('type') if e.get('type') else ''}] "
                             f"{nm[:55]!r} @ ({e.get('x')},{e.get('y')})")
            body = (data.get("text") or "").strip()
            if body:
                lines.append("— page text (shuruat) —")
                lines.append(body[:500])
            alert = self._guard()
            if alert:
                lines.append(alert)
            return "\n".join(lines)

    def _elements_locked(self):
        """Snapshot elements nikalo — lock held hona chahiye."""
        return self._safe(lambda: self._page.evaluate(SNAPSHOT_JS))

    def element_map(self):
        """browser-use pattern — LLM-friendly interactive element map.

        Har interactive element ko numbered structured format mein:
        [1] <input type=email placeholder='Email'>
        [2] <button>Sign in</button>
        Agent ko sirf number se action dena hota hai (click 2).
        """
        with self.lock:
            if not self._page:
                return "❌ Browser band hai"
            data = self._elements_locked()
            if not data:
                return "❌ snapshot fail"
            els = data.get("elements", [])
            lines = [f"🌐 {data.get('title', '?')[:60]} — "
                     f"{len(els)} interactive elements:"]
            for i, e in enumerate(els, 1):
                tag = e.get("tag", "?")
                attrs = []
                if e.get("type"):
                    attrs.append(f"type={e['type']}")
                nm = e.get("name", "")
                if nm:
                    attrs.append(f"name={nm[:40]!r}")
                lines.append(f"  [{i}] <{tag}"
                             + (" " + " ".join(attrs) if attrs else "")
                             + f"> @ ({e.get('x')},{e.get('y')})")
            lines.append("   Action: browser click <number> | "
                         "browser fill <number> <text>")
            return "\n".join(lines)

    def _locator_click_locked(self, name, timeout_ms=4000):
        """Playwright auto-wait locator click — strongest strategy pehle.

        Returns None agar koi strategy kaam na kare (coordinate fallback).
        Har element pe pehli matched strategy click kar deti hai.
        """
        nm = (name or "").strip()
        if not nm:
            return None
        attempts = [
            lambda: self._page.get_by_role("button", name=nm, exact=True),
            lambda: self._page.get_by_role("link", name=nm, exact=True),
            lambda: self._page.get_by_role("tab", name=nm, exact=True),
            lambda: self._page.get_by_role("menuitem", name=nm, exact=True),
            lambda: self._page.get_by_text(nm, exact=True),
            lambda: self._page.get_by_text(nm),
            lambda: self._page.get_by_placeholder(nm),
            lambda: self._page.get_by_label(nm),
        ]
        for a in attempts:
            try:
                el = a().first
                el.click(timeout=timeout_ms)
                return el
            except Exception as _e:
                continue
        return None

    def click_text(self, name):
        with self.lock:
            if not self._page:
                return "❌ Browser band hai"
            want = str(name or "").strip()
            if not want:
                return "❌ Kya click karna hai? 'browser click <naam|index>'"
            # ---- 1) INDEX MODE — 'browser click 12' = snapshot ka #12 element
            if want.isdigit():
                data = self._elements_locked()
                if not data:
                    return "❌ snapshot fail"
                els = data.get("elements", [])
                i = int(want) - 1
                if not (0 <= i < len(els)):
                    return (f"❌ Element #{want} nahi (total {len(els)}) — "
                            f"'browser snapshot' dekho")
                best = els[i]
            else:
                # ---- 2) LOCATOR MODE — Playwright auto-wait (exact pehle)
                el = self._locator_click_locked(want)
                if el is not None:
                    self._page.wait_for_timeout(500)
                    alert = self._guard()
                    return (f"✅ Clicked {want[:50]!r} (auto-wait locator)"
                            + (f"\n{alert}" if alert else ""))
                # ---- 3) SNAPSHOT MODE — score match + coordinate fallback
                data = self._elements_locked()
                if not data:
                    return "❌ snapshot fail"
                best, best_s = None, 0
                for e in data.get("elements", []):
                    s = score_match(want, e.get("name"))
                    if s > best_s:
                        best, best_s = e, s
            if not best:
                return (f"❌ '{want}' page par nahi mila — "
                        f"'browser snapshot' se naam/index dekho")
            try:
                self._page.mouse.click(best["x"], best["y"])
                self._page.wait_for_timeout(800)
            except Exception as ex:
                return f"❌ click fail: {str(ex)[:80]}"
            alert = self._guard()
            return (f"✅ Clicked {best.get('name', want)[:50]!r} "
                    f"@ ({best['x']},{best['y']})" + (f"\n{alert}" if alert else ""))

    def _locator_fill_locked(self, field, text, timeout_ms=4000):
        """Playwright auto-wait fill — placeholder/label/textbox/name CSS.

        Returns None agar koi strategy kaam na kare (snapshot fallback).
        CSS selector mein quotes escape hote hain (injection-proof).
        """
        fd = (field or "").strip()
        if not fd:
            return None
        # v1.3: per-site remembered selector FIRST (site redesign se pehle yahi milega)
        try:
            spill = site_selector_of(_load_site_map(), self._page.url or "", fd)
            if spill:
                el = self._page.locator(spill).first
                el.fill(str(text), timeout=timeout_ms)
                return el
        except Exception as _e:
            pass  # generic attempts neeche hi chalega
        safe = json.dumps(fd)
        attempts = [
            lambda: self._page.get_by_placeholder(fd, exact=True).first,
            lambda: self._page.get_by_label(fd, exact=True).first,
            lambda: self._page.get_by_role("textbox", name=fd, exact=True).first,
            lambda: self._page.get_by_placeholder(fd).first,
            lambda: self._page.get_by_label(fd).first,
            lambda: self._page.locator(f"input[name={safe}]").first,
            lambda: self._page.locator(f"textarea[name={safe}]").first,
        ]
        for a in attempts:
            try:
                el = a()
                el.fill(str(text), timeout=timeout_ms)
                return el
            except Exception as _e:
                continue
        return None

    def fill(self, field, text):
        with self.lock:
            if not self._page:
                return "❌ Browser band hai"
            # ---- 1) LOCATOR MODE — Playwright auto-wait fill (best path)
            el = self._locator_fill_locked(field, text)
            if el is not None:
                self._page.wait_for_timeout(200)
                alert = self._guard()
                return (f"✅ Filled {str(field)[:40]!r} ← {str(text)[:40]!r} "
                        f"(auto-wait locator)" + (f"\n{alert}" if alert else ""))
            # ---- 2) SNAPSHOT MODE — score match + coordinate fallback
            data = self._elements_locked()
            if not data:
                return "❌ snapshot fail"
            want = (field or "").lower().strip()
            target, best_s = None, 0
            for e in data.get("elements", []):
                if e.get("tag") not in ("input", "textarea", "select"):
                    continue
                s = score_match(want, e.get("name"))
                if s > best_s:
                    target, best_s = e, s
            if not target:
                return (f"❌ Field nahi mila: {str(field)[:40]!r} — "
                        f"'browser snapshot' mein placeholder dekho")
            try:
                self._page.mouse.click(target["x"], target["y"])
                self._page.wait_for_timeout(250)
                self._page.keyboard.press("Control+a")
                self._page.keyboard.type(str(text), delay=12)
                self._page.wait_for_timeout(200)
            except Exception as ex:
                return f"❌ fill fail: {str(ex)[:80]}"
            alert = self._guard()
            return (f"✅ Filled {target.get('name', field)[:40]!r} ← {str(text)[:40]!r}"
                    + (f"\n{alert}" if alert else ""))

    def text(self):
        with self.lock:
            if not self._page:
                return "❌ Browser band hai"
            body = self._safe(lambda: self._page.evaluate(
                "() => (document.body.innerText || '').slice(0, 4000)"))
            if not body:
                return "❌ text extract fail"
            alert = self._guard()
            return body + (f"\n\n{alert}" if alert else "")

    def tabs(self, switch=None):
        with self.lock:
            if not self._ctx:
                return "❌ Browser band hai"
            pages = list(self._ctx.pages)
            if switch is not None:
                try:
                    i = int(switch) - 1
                    if 0 <= i < len(pages):
                        self._page = pages[i]
                        self._page.bring_to_front()
                        return f"✅ Tab {i + 1} par switch — {self._page.url[:60]}"
                    return f"❌ Tab {switch} nahi (total {len(pages)})"
                except Exception as e:
                    return f"❌ {e}"
            lines = [f"🗂️ Tabs: {len(pages)}"]
            for i, p in enumerate(pages, 1):
                t = self._safe(lambda p=p: p.title(), "?")
                mark = " ←" if p is self._page else ""
                lines.append(f"  {i}. {str(t)[:40]!r} — {p.url[:55]}{mark}")
            return "\n".join(lines)

    # ---- v1.1 additions ----
    def wait_for(self, text, secs=15):
        """Text page par aane ka wait — slow sites ke liye (bounded 0–90s)."""
        with self.lock:
            if not self._page:
                return "❌ Browser band hai"
            want = str(text or "").strip()
            if not want:
                return "❌ Kya wait karna hai? 'browser wait <text> [secs]'"
            secs_f = _parse_secs(secs)
            deadline = time.time() + secs_f
            while time.time() < deadline:
                body = self._safe(lambda: self._page.evaluate(
                    "() => document.body.innerText || ''"), "") or ""
                if want.lower() in body.lower():
                    alert = self._guard()
                    return (f"✅ Text mil gaya: {want[:50]!r} "
                            f"({max(0.0, deadline - time.time()):.0f}s bache)"
                            + (f"\n{alert}" if alert else ""))
                self._page.wait_for_timeout(500)
            return (f"⏳ {secs_f:.0f}s mein '{want[:50]!r}' nahi mila — "
                    f"page slow hai ya text alag hai ('browser text' se dekho)")

    def screenshot(self, name=""):
        """Page ka PNG screenshot — browser_profile/screenshots/."""
        with self.lock:
            if not self._page:
                return "❌ Browser band hai"
            ts = time.strftime("%Y%m%d_%H%M%S")
            clean = re.sub(r"[^A-Za-z0-9_-]", "_", (name or "").strip())[:40] or "shot"
            path = os.path.join(SHOTS_DIR, f"okt_{clean}_{ts}.png")
            try:
                os.makedirs(SHOTS_DIR, exist_ok=True)
                self._page.screenshot(path=path)
            except Exception as e:
                _sf_log(__file__, 0, e)
                return f"❌ screenshot fail: {str(e)[:80]}"
            return f"📸 Screenshot saved: {path}"

    def tab_new(self, url=""):
        """Naya tab kholo (optional URL), auto-switch ho jata hai."""
        with self.lock:
            if not self._ensure():
                return "❌ Browser start nahi hua — pehle 'browser start'"
            try:
                self._page = self._ctx.new_page()
                self._page.on("download", self._on_download)
            except Exception as e:
                return f"❌ new tab fail: {str(e)[:80]}"
            r = self._goto_locked(url) if str(url or "").strip() else ""
            n = len(self._ctx.pages)
            out = f"🗂️ Naya tab khul gaya — tab {n} active"
            if r:
                out += f"\n{r}"
            return out

    def ensure_tab(self, match, url=None, timeout_ms=45000):
        """Find tab ya naya banao (create-only). Threads thread-safe."""
        with self.lock:
            page = self.find_tab(match)
            if page:
                return page
            if not self._ensure():
                return None
            try:
                page = self._ctx.new_page()
                page.on("download", self._on_download)
                if url:
                    page.goto(url, timeout=timeout_ms,
                              wait_until="domcontentloaded")
                return page
            except Exception as e:
                _sf_log(__file__, 0, e)
                return None

    def find_tab(self, match):
        """Kisi bhi khule tab mein URL-substring match — NO create."""
        with self.lock:
            if not self._ensure():
                return None
            for p in list(self._ctx.pages):
                try:
                    if match in (p.url or ""):
                        return p
                except Exception as _e:
                    _sf_log(__file__, 0, _e)
            return None

    def cookies_command(self, command=""):
        """Cookie-set manager: 'save <name>' | 'list' | 'load <name>'.

        Save: Playwright storage_state (cookies + localStorage origins).
        Load: shape-validated cookies context mein add (safe path only).
        """
        with self.lock:
            cmd = str(command or "list").strip()
            op, _, rest = cmd.partition(" ")
            op, rest = op.lower().strip(), rest.strip()
            if op == "list":
                return self._cookies_list()
            if not self._ctx:
                return "❌ Browser band hai — pehle 'browser start'"
            if op == "save":
                return self._cookies_save(rest)
            if op == "load":
                return self._cookies_load(rest)
            return ("❌ Samajh nahi aya. Sahi tareeqa:\n"
                    "  browser cookies save <name>\n"
                    "  browser cookies list\n"
                    "  browser cookies load <name>")

    def _cookies_save(self, name):
        if not (name or "").strip():
            return "❌ Naam do: 'browser cookies save daraz'"
        path = cookie_path(name)
        try:
            os.makedirs(COOKIES_DIR, exist_ok=True)
            self._ctx.storage_state(path=path)
        except Exception as e:
            return f"❌ cookies save fail: {str(e)[:80]}"
        ok = cookie_ok(_load_json(path, None))
        how_many = len(self._safe(self._ctx.cookies, []) or [])
        return (f"🍪 Cookie-set '{os.path.basename(path)[:-5]}' saved — "
                f"{how_many} cookies ({os.path.basename(path)})"
                + (" ✅ verified" if ok else " ⚠️ file verify fail"))

    def _cookies_load(self, name):
        if not (name or "").strip():
            return "❌ Naam do: 'browser cookies load daraz'"
        path = cookie_path(name)
        data = _load_json(path, None)
        if data is None:
            return f"❌ Cookie-set nahi mila: '{name}' ('browser cookies list' dekho)"
        if not cookie_ok(data):
            return "❌ File ka shape galat hai — Playwright storage-state expected"
        try:
            self._ctx.add_cookies(data.get("cookies", []))
        except Exception as e:
            return f"❌ cookies load fail: {str(e)[:80]}"
        return (f"🍪 {len(data.get('cookies', []))} cookies load ho gayi — "
                f"'browser goto <site>' se login check karo")

    def _cookies_list(self):
        os.makedirs(COOKIES_DIR, exist_ok=True)
        files = sorted(f for f in os.listdir(COOKIES_DIR) if f.endswith(".json"))
        if not files:
            return ("🍪 Koi saved cookie-set nahi — pehle site mein login karo, "
                    "phir 'browser cookies save <name>'")
        lines = [f"🍪 Saved cookie-sets: {len(files)}"]
        for f in files:
            d = _load_json(os.path.join(COOKIES_DIR, f), {})
            n = len(d.get("cookies", [])) if isinstance(d, dict) else 0
            lines.append(f"  • {f[:-5]} — {n} cookies")
        return "\n".join(lines)

    def track_price(self, label, url, find_text=""):
        with self.lock:
            r = self.goto(url)
            if "❌" in r:
                return r
            data = self._safe(lambda: self._page.evaluate(SNAPSHOT_JS))
            hay = data.get("text", "") if data else ""
            if find_text:
                # find_text ke ird-gird ka text prefer karo
                idx = hay.lower().find(find_text.lower())
                if idx >= 0:
                    hay = hay[max(0, idx - 200): idx + 300]
            price = extract_price(hay)
            if price is None:
                return (f"❌ Price nahi mila — page text mein koi bhi price "
                        f"pattern nahi. 'browser text' se dekho kya likha hai.")
            old = record_price(label.strip(), price)
            if old is None:
                return f"✅ '{label}': pehli price record — {price:g} (ab se compare hoga)"
            diff = price - old
            arrow = "📉" if diff < 0 else ("📈" if diff > 0 else "➡️")
            return (f"{arrow} '{label}': {old:g} → {price:g} "
                    f"({'+' if diff > 0 else ''}{diff:g}) — record saved")

    # ---- v1.3 uploads / download-wait / tables / site-memory ----
    def upload(self, field, path):
        """File ko page ke file-input mein do (submit NAHI — safety).

        field: input<label/name/id> hint (jab 1+ inputs hoon), path: local
        file. 50MB+ reject. Submit karna Hassan ke click se (browser click).
        """
        with self.lock:
            if not self._ensure():
                return "❌ Browser start nahi hua — pehle 'browser start'"
            p = str(path or "").strip().strip('"').strip("'")
            if not os.path.exists(p):
                return f"❌ File nahi mili: {p}"
            try:
                size = os.path.getsize(p)
            except OSError as e:
                return f"❌ File padh nahi saka: {e}"
            if size > 50 * 1024 * 1024:
                return "🛑 50MB+ upload block (safety) — chhoti file do"
            try:
                inputs = self._page.locator("input[type=file]")
                n = inputs.count()
                if n == 0:
                    return ("❌ Is page par koi file-input nahi — 'browser "
                            "snapshot' se check karo sahi page hai")
                target = inputs.first
                want = str(field or "").strip().lower()
                if n > 1 and want:
                    for i in range(min(n, 8)):
                        el = inputs.nth(i)
                        hint = " ".join([(el.get_attribute("name") or ""),
                                         (el.get_attribute("aria-label") or ""),
                                         (el.get_attribute("id") or "")]).lower()
                        if want in hint:
                            target = el
                            break
                target.set_input_files(p, timeout=15000)
            except Exception as e:
                return f"❌ upload fail: {str(e)[:100]}"
            alert = self._guard()
            return (f"✅ File chuni: {os.path.basename(p)} ({size // 1024} KB)"
                    f" — submit NAHI kiya. 'browser click <submit-btn>' se jao."
                    + (f"\n{alert}" if alert else ""))

    def wait_download(self, secs=30):
        """Download file ready hone ka wait (DOWNLOAD_DIR pr new file poll)."""
        with self.lock:
            if not self._ensure():
                return "❌ Browser band hai — pehle 'browser start'"
            secs = _parse_secs(str(secs), default=30.0, max_s=180.0)
            started = set()
            try:
                os.makedirs(DOWNLOAD_DIR, exist_ok=True)
                started = {f for f in os.listdir(DOWNLOAD_DIR)}
            except Exception as e:
                _sf_log(__file__, 0, e)
            deadline = time.time() + secs
            while time.time() < deadline:
                last = self._last_download
                if last and isinstance(last, str) and os.path.isabs(last) \
                        and os.path.exists(last):
                    return (f"✅ Download ready: {last} "
                            f"({os.path.getsize(last):,} bytes)")
                try:
                    new = {f for f in os.listdir(DOWNLOAD_DIR)} - started
                    if new:
                        p = os.path.join(DOWNLOAD_DIR, sorted(new)[0])
                        return (f"✅ Download ready: {p} "
                                f"({os.path.getsize(p):,} bytes)")
                except Exception as e:
                    _sf_log(__file__, 0, e)
                for _ in range(5):
                    time.sleep(0.2)
                    if time.time() >= deadline:
                        break
            return (f"⏳ {int(secs)}s mein koi nai download nahi aayi — "
                    f"'browser waitdownload 60' dobara ya "
                    f"'browser click <download-btn>'")

    def table_extract(self):
        """Visible tables → TSV-ish text (max 5 table × 40 row × 12 col)."""
        with self.lock:
            if not self._page:
                return "❌ Browser band hai"
            tables = self._safe(lambda: self._page.evaluate(TABLE_JS), [])
            if not tables:
                return "ℹ️ Is page par koi table nahi mili"
            lines = []
            for i, rows in enumerate(tables, 1):
                lines.append(f"📊 TABLE {i} ({len(rows)} rows)")
                for r in rows[:25]:
                    lines.append("  " + " | ".join(str(c) for c in r))
            lines.append("(TSV-ish format: pipe '|' se split)")
            return "\n".join(lines[:130])

    def site_command(self, command="list"):
        """Per-site selector memory:
        'list' | 'show <site>' | 'save <site> <field> | <css>' |
        'rm <site> <field>|all'"""
        cmd = str(command or "list").strip()
        op, _, rest = cmd.partition(" ")
        op = op.lower().strip()
        rest = rest.strip()
        m = _load_site_map()
        if op in ("", "list"):
            if not m:
                return ("🕸 Koi site-memory nahi — 'browser site save <site> "
                        "<field> | <css-selector>' se banao (fill pehle yahi "
                        "use hoga)")
            lines = [f"🕸 SITE SELECTOR MEMORY — {len(m)} sites:"]
            for site, fields in sorted(m.items()):
                lines.append(f"  • {site}: {len(fields)} fields "
                             f"({', '.join(sorted(fields))[:70]})")
            return "\n".join(lines)
        if op == "show":
            site = _site_key(rest)
            fields = m.get(site)
            if not fields:
                return f"🕸 '{site}' ka record nahi"
            out = [f"🕸 {site} — {len(fields)} fields:"]
            for fld, sel in sorted(fields.items()):
                out.append(f"  • {fld} = {sel[:80]}")
            return "\n".join(out)
        if op == "save":
            if "|" not in rest:
                return "❌ Format: browser site save <site> <field> | <css-selector>"
            left, sel = rest.split("|", 1)
            sel = sel.strip()
            bits = [b for b in left.strip().split() if b]
            if len(bits) != 2:
                return "❌ Format: browser site save <site> <field> | <css-selector>"
            site, field = _site_key(bits[0]), bits[1].strip().lower()
            if any(ch in sel for ch in "\n\r") or "{" in sel or "}" in sel:
                return "🛑 Selector reject (safety: plain css only)"
            d = m.setdefault(site, {})
            if len(d) >= MAX_SITE_FIELDS:
                return f"🛑 '{site}' fields full ({MAX_SITE_FIELDS}) — kuch 'rm' karo"
            d[field] = sel
            _save_site_map(m)
            return f"🕸 Saved: {site} :: {field} = '{sel[:60]}' — ab fill isse pehle try karega"
        if op == "rm":
            bits = [b for b in rest.split() if b]
            if len(bits) != 2:
                return "❌ Format: browser site rm <site> <field|all>"
            site, field = _site_key(bits[0]), bits[1].lower()
            if field == "all":
                popped = m.pop(site, None)
                _save_site_map(m)
                return (f"🕸 '{site}' poora hata diya" if popped
                        else "ℹ️ Kuch nahi tha")
            if field in m.get(site, {}):
                m[site].pop(field, None)
                _save_site_map(m)
                return f"🕸 Removed: {site} :: {field}"
            return "ℹ️ Field nahi mila — 'browser site show <site>'"
        return ("❌ Commands: 'browser site list' | 'show <site>' | "
                "'save <site> <field> | <css>' | 'rm <site> <field>'")

    def _safe(self, fn, default=None):
        try:
            return fn()
        except Exception as _e:
            return default


browser_engine = BrowserEngine.get()
