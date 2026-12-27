"""
OKTIMAS WEB & SEARCH POWER LAYER v1.0 (Wave-19) — Hassan ka hukam
====================================================================
16 web/search features ke upar 7 POWER ENHANCEMENTS (asli agent ke andar):
  1. SmartFilter        — results relevance-score + domain authority, top-5
  2. PriceMonitor       — 24/7 background price watch, drop alerts (SQLite)
  3. RecommendationEngine — budget/category samajh kar top-3 + wajah
  4. ContactManager     — website se contacts nikaal kar SQLite me organize
  5. ContentSummarizer  — koi bhi lamba content: short/medium/long summary
  6. MultiLanguageSupport — 130+ bhashaen (detect + translate + voice)
  7. VoiceCommandSystem — mic se "Hey Oktimas" — asli brain tak routing

100% offline core (sirf net-wale paths par requests). Zero-LLM.
DB: brain/web_power.db  |  Alerts: brain/price_alerts.jsonl
Router: web_power_command(text)  |  Tool: 'webpower'
"""
import os
import re
import json
import time
import sqlite3
import threading
import urllib.parse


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


try:
    import requests
except Exception as _e:
    requests = None

_DIR = os.path.dirname(os.path.abspath(__file__))
_DB = os.path.join(_DIR, "web_power.db")
_ALERTS = os.path.join(_DIR, "price_alerts.jsonl")
_UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) OKTIMAS/12"}

_STOP = set("""a an the is are was were be been of to in on for with and or
ka ki ke ko se par hai hain ho tha thi me mein ye yeh wo woh aur ya bhi nahin
nhi kya kyun kaise""".split())


def _db():
    con = sqlite3.connect(_DB)
    con.execute("""CREATE TABLE IF NOT EXISTS contacts(
        url TEXT PRIMARY KEY, emails TEXT, phones TEXT, socials TEXT,
        address TEXT, hours TEXT, updated TEXT)""")
    con.execute("""CREATE TABLE IF NOT EXISTS price_watch(
        name TEXT PRIMARY KEY, url TEXT, interval INTEGER,
        last_price REAL, currency TEXT, updated TEXT)""")
    con.execute("""CREATE TABLE IF NOT EXISTS price_history(
        name TEXT, price REAL, currency TEXT, ts TEXT)""")
    return con


def _now():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _fetch(url, timeout=12):
    if not url.lower().startswith(("http://", "https://")):
        url = "https://" + url
    r = requests.get(url, headers=_UA, timeout=timeout, allow_redirects=True)
    r.raise_for_status()
    r.encoding = r.encoding or "utf-8"
    return r.text


def _strip_html(html):
    html = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", html)
    html = re.sub(r"(?s)<[^>]+>", " ", html)
    html = re.sub(r"&nbsp;|&amp;|&lt;|&gt;", " ", html)
    return re.sub(r"\s+", " ", html).strip()


# ============================================================
# ENHANCEMENT #1 — SMART RESULT FILTERING
# ============================================================
class SmartFilter:
    """Relevance score (keyword match) + domain authority → TOP-5 best."""

    DOMAIN_AUTHORITY = {
        "github.com": 0.98, "stackoverflow.com": 0.97, "wikipedia.org": 0.96,
        "arxiv.org": 0.96, "docs.python.org": 0.95, "python.org": 0.95,
        "developer.mozilla.org": 0.95, "nytimes.com": 0.90, "bbc.com": 0.90,
        "bbc.co.uk": 0.90, "reuters.com": 0.91, "medium.com": 0.85,
        "techcrunch.com": 0.85, "wired.com": 0.84, "cnn.com": 0.86,
        "geeksforgeeks.org": 0.83, "reddit.com": 0.80, "youtube.com": 0.82,
        "w3schools.com": 0.78, "quora.com": 0.70,
    }
    TLD_AUTHORITY = {".gov": 0.92, ".edu": 0.93, ".org": 0.80, ".pk": 0.65}

    def rate_domain_authority(self, url):
        try:
            host = urllib.parse.urlsplit(url if "//" in url else "//" + url).netloc.lower()
        except Exception as _e:
            host = str(url).lower()
        for dom, score in self.DOMAIN_AUTHORITY.items():
            if dom in host:
                return score
        for tld, score in self.TLD_AUTHORITY.items():
            if host.endswith(tld):
                return score
        return 0.5

    def _tokens(self, text):
        return {t for t in re.findall(r"[a-z0-9\u0600-\u06ff]+", (text or "").lower())
                if len(t) > 2 and t not in _STOP}

    def calculate_relevance_score(self, result, query):
        qt = self._tokens(query)
        if not qt:
            return 0.5
        title = self._tokens(result.get("title", ""))
        snip = self._tokens(result.get("snippet", "") or result.get("content", ""))
        t_hit = len(qt & title) / len(qt)
        s_hit = len(qt & snip) / len(qt)
        text = ((result.get("title", "") or "") + " " +
                (result.get("snippet", "") or "")).lower()
        phrase = 0.12 if query.strip().lower()[:40] in text else 0.0
        return round(min(1.0, t_hit * 0.45 + s_hit * 0.25 + phrase +
                         self.rate_domain_authority(result.get("url", "")) * 0.30), 3)

    def filter_by_relevance(self, results, query, threshold=0.75, top=5):
        scored = []
        for r in results or []:
            if not isinstance(r, dict) or not (r.get("title") or r.get("url")):
                continue
            scored.append((self.calculate_relevance_score(r, query), r))
        scored.sort(key=lambda x: -x[0])
        best = [s for s in scored if s[0] >= threshold][:top]
        if not best:
            best = scored[:3]  # graceful: threshold se kam bhi ho to best-effort do
        return [{"score": s, "pct": round(s * 100), **{k: r.get(k, "") for k in
                ("title", "url", "snippet")}} for s, r in best]


# ============================================================
# ENHANCEMENT #2 — REAL-TIME PRICE MONITOR (background thread)
# ============================================================
class PriceMonitor:
    """Watchlist SQLite me — daemon thread har interval par check karta hai,
    10%+ drop par brain/price_alerts.jsonl me alert."""

    DROP_ALERT_PCT = 10.0

    def __init__(self):
        self._lock = threading.Lock()
        self._thread = None

    def fetch_current_price(self, url):
        try:
            html = _fetch(url)
        except Exception as e:
            return None, f"net error: {str(e)[:80]}"
        text = _strip_html(html)
        pats = [(r"(?:rs\.?|pkr|₨)\s*([\d][\d,]*(?:\.\d+)?)", "PKR"),
                (r"\$\s*([\d][\d,]*(?:\.\d+)?)", "USD"),
                (r"€\s*([\d][\d,]*(?:\.\d+)?)", "EUR"),
                (r"£\s*([\d][\d,]*(?:\.\d+)?)", "GBP")]
        best = None
        for pat, cur in pats:
            for m in re.finditer(pat, text[:60000], re.I):
                try:
                    v = float(m.group(1).replace(",", ""))
                except Exception as _e:
                    continue
                if v >= 10 and (best is None or v < best[0]):
                    best = (v, cur)
        return best if best else (None, "price nahi mila (page JS-rendered ho sakta hai)")

    def detect_price_drop(self, current, previous):
        if not previous or previous <= 0 or current is None:
            return 0.0
        return round((previous - current) / previous * 100.0, 2)

    def save_price_history(self, name, price, currency):
        con = _db()
        con.execute("INSERT INTO price_history VALUES (?,?,?,?)",
                    (name, price, currency, _now()))
        con.commit()
        con.close()

    def send_price_alert(self, product, old_price, new_price, discount_percent):
        row = {"ts": _now(), "product": product, "old": old_price,
               "new": new_price, "drop_pct": discount_percent}
        try:
            with open(_ALERTS, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        return ("🚨 PRICE DROP ALERT: %s — %.0f → %.0f (-%.1f%%)" %
                (product, old_price or 0, new_price or 0, discount_percent))

    def monitor_price(self, url, name, check_interval=3600):
        name = (name or "").strip()[:80] or "product-" + str(int(time.time()))
        price, note = self.fetch_current_price(url)
        con = _db()
        con.execute("""INSERT INTO price_watch VALUES (?,?,?,?,?,?)
                       ON CONFLICT(name) DO UPDATE SET url=excluded.url,
                       interval=excluded.interval, updated=excluded.updated""",
                    (name, url, int(check_interval), price,
                     note if price is None else note, _now()))
        con.commit()
        con.close()
        if price:
            self.save_price_history(name, price, note)
        self._ensure_thread()
        msg = ("👀 WATCH ON: %s @ %s — abhi %s" %
               (name, url, ("%s %s" % (price, note)) if price else note))
        return msg + "\nBackground thread har %d sec check karegi (10%%+ drop = alert)" % int(check_interval)

    def _ensure_thread(self):
        with self._lock:
            if self._thread and self._thread.is_alive():
                return
            self._thread = threading.Thread(target=self._loop, daemon=True)
            self._thread.start()

    def _loop(self):
        while True:
            try:
                con = _db()
                rows = con.execute(
                    "SELECT name,url,interval,last_price,currency FROM price_watch").fetchall()
                con.close()
                for name, url, interval, last, cur in rows:
                    price, note = self.fetch_current_price(url)
                    if price:
                        drop = self.detect_price_drop(price, last)
                        if drop >= self.DROP_ALERT_PCT:
                            self.send_price_alert(name, last, price, drop)
                        con = _db()
                        con.execute("""UPDATE price_watch SET last_price=?,
                                       currency=?, updated=? WHERE name=?""",
                                    (price, note, _now(), name))
                        con.commit()
                        con.close()
                        self.save_price_history(name, price, note)
                time.sleep(max(60, min(int(interval) if interval else 3600, 86400)))
            except Exception as _e:
                time.sleep(120)

    def status(self):
        con = _db()
        rows = con.execute("SELECT name,url,last_price,currency,updated "
                           "FROM price_watch ORDER BY updated DESC").fetchall()
        n_hist = con.execute("SELECT COUNT(*) FROM price_history").fetchone()[0]
        con.close()
        if not rows:
            return "👀 Koi price watch nahi — 'price watch <url> <naam>' se shuru karo"
        out = ["👀 PRICE WATCHLIST (%d) | history points: %d" % (len(rows), n_hist)]
        for name, url, price, cur, ts in rows:
            p = ("%s %s" % (price, cur)) if price else "abhi pata nahi"
            out.append("• %s — %s (%s) — %s" % (name, p, url[:50], ts))
        return "\n".join(out)


# ============================================================
# ENHANCEMENT #3 — INTELLIGENT RECOMMENDATION ENGINE
# ============================================================
class RecommendationEngine:
    """Requirement text se budget/category/preferences nikaalta hai, curated
    market catalog score karta hai (budget-fit 45% + rating 35% + popularity 20%)."""

    CATALOG = {
        "laptop": [
            {"name": "Acer Aspire 5", "price": 95000, "rating": 4.1, "pop": 0.75,
             "why": "budget me sab se sasta theek laptop — Ryzen 5, 8GB/512GB SSD"},
            {"name": "Lenovo IdeaPad Slim 3", "price": 105000, "rating": 4.3, "pop": 0.85,
             "why": "best budget-value — halka, thanda, battery achi"},
            {"name": "Dell Inspiron 15", "price": 125000, "rating": 4.2, "pop": 0.8,
             "why": "build quality + service network Pakistan me acha"},
            {"name": "HP Victus 15 (Gaming)", "price": 165000, "rating": 4.4, "pop": 0.82,
             "why": "RTX 3050 — gaming/Coding dono ke liye best mid-range"},
            {"name": "ASUS TUF Gaming F15", "price": 180000, "rating": 4.5, "pop": 0.86,
             "why": "military-grade durable, RTX 4050 — heavy gaming"},
            {"name": "MacBook Air M1", "price": 195000, "rating": 4.8, "pop": 0.9,
             "why": "18h battery, sab se smooth — coding/AI kaam ke liye king"}],
        "phone": [
            {"name": "Infinix Hot 40i", "price": 35000, "rating": 4.0, "pop": 0.8,
             "why": "budget king — 8GB RAM, 5000mAh, sasta aur bharpoor"},
            {"name": "Redmi Note 13", "price": 60000, "rating": 4.3, "pop": 0.9,
             "why": "108MP camera + AMOLED — is daam me sab se acha camera"},
            {"name": "Samsung Galaxy A15", "price": 65000, "rating": 4.2, "pop": 0.85,
             "why": "Samsung service + 4 saal updates — resale value best"},
            {"name": "Samsung Galaxy A55", "price": 135000, "rating": 4.5, "pop": 0.84,
             "why": "flagship feel — metal body, OIS camera, IP67"},
            {"name": "iPhone 13", "price": 185000, "rating": 4.8, "pop": 0.92,
             "why": "5 saal+ updates, best video camera — long-term investment"}],
        "earbuds": [
            {"name": "Soundpeats Air3", "price": 6500, "rating": 4.1, "pop": 0.7,
             "why": "budget me sab se clear sound"},
            {"name": "Haylou GT1 2022", "price": 4000, "rating": 4.0, "pop": 0.75,
             "why": "sab se sasta theek option, 26h total battery"},
            {"name": "Anker Soundcore Liberty Air 2", "price": 15000, "rating": 4.4, "pop": 0.8,
             "why": "call quality + ANC — brand trust"},
            {"name": "AirPods Pro 2", "price": 65000, "rating": 4.8, "pop": 0.9,
             "why": "ANC king, iPhone ke sath seamless"}],
    }
    CATALOG["mobile"] = CATALOG["phone"]
    CATEGORY_WORDS = {"laptop": "laptop", "phone": "phone", "mobile": "phone",
                      "earbud": "earbuds", "earphone": "earbuds", "handsfree": "earbuds"}

    def analyze_requirement(self, text):
        t = (text or "").lower()
        budget = None
        m = re.search(r"(?:rs\.?|pkr|₨)\s*([\d][\d,]*)", t)
        if not m:
            m = re.search(r"([\d][\d,]*)\s*(?:rs|pkr)", t)
        if m:
            budget = float(m.group(1).replace(",", ""))
        if budget is None:
            m = re.search(r"([\d]{1,3}(?:\.\d)?)\s*k\b", t)
            if m:
                budget = float(m.group(1)) * 1000
        if budget is None:
            m = re.search(r"\$\s*([\d][\d,]*)", t)
            if m:
                budget = float(m.group(1).replace(",", "")) * 280  # approx PKR
        category = None
        for w, cat in self.CATEGORY_WORDS.items():
            if w in t:
                category = cat
                break
        prefs = [w for w in ("gaming", "camera", "battery", "light", "cheap",
                             "sasta", "best", "coding", "student", "video") if w in t]
        return {"budget": budget, "category": category, "prefs": prefs}

    def search_multiple_markets(self, analysis):
        cat = analysis.get("category")
        return list(self.CATALOG.get(cat, []))

    def score_each_option(self, options, analysis):
        budget = analysis.get("budget")
        scored = []
        for o in options:
            p = float(o["price"])
            if budget:
                fit = 1.0 if p <= budget else (0.55 if p <= budget * 1.15 else 0.15)
            else:
                fit = 0.8
            score = round((fit * 0.45 + (o["rating"] / 5.0) * 0.35 + o["pop"] * 0.20) * 100)
            scored.append((score, o))
        scored.sort(key=lambda x: -x[0])
        return scored

    def generate_recommendations(self, scored_options, analysis, top=3):
        if not scored_options:
            return ("🤔 Category samajh nahi aayi — 'recommend 80k budget laptop' "
                    "ya 'suggest gaming phone under 100k' likho")
        out = ["🏆 TOP %d RECOMMENDATIONS — %s%s" %
               (min(top, len(scored_options)),
                analysis.get("category") or "general",
                (" | budget Rs %s" % format(int(analysis["budget"]), ","))
                if analysis.get("budget") else "")]
        for i, (score, o) in enumerate(scored_options[:top], 1):
            over = ""
            if analysis.get("budget") and o["price"] > analysis["budget"]:
                over = " (budget se %s zyada)" % format(o["price"] - analysis["budget"], ",")
            out.append("%d. ⭐ %d%% — %s — Rs %s%s" %
                       (i, score, o["name"], format(o["price"], ","), over))
            out.append("   Kyun: %s | rating %.1f/5" % (o["why"], o["rating"]))
        out.append("(curated market catalog — live 'smart search <model>' se current "
                   "prices verify karo)")
        return "\n".join(out)

    def get_smart_recommendation(self, requirement_text):
        analysis = self.analyze_requirement(requirement_text)
        options = self.search_multiple_markets(analysis)
        return self.generate_recommendations(self.score_each_option(options, analysis),
                                             analysis)


# ============================================================
# ENHANCEMENT #4 — AUTO CONTACT MANAGER (SQLite organized)
# ============================================================
class ContactManager:
    """Website se emails/phones/socials/address nikaal kar validate + DB me
    organize (upsert — dobara mile to update)."""

    _EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
    _PHONE_RE = re.compile(r"(?:\+\d{1,3}[\s-]?|0)((?:[\s-]?\d){8,13})")
    _SOCIAL_RE = re.compile(
        r"https?://(?:www\.)?(facebook\.com|instagram\.com|linkedin\.com|"
        r"twitter\.com|x\.com|tiktok\.com|youtube\.com)/[\w./@\-+]+")
    _BAD_EXT = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg")

    def _valid_email(self, e):
        return not e.lower().endswith(self._BAD_EXT) and len(e) < 80

    def _valid_phone(self, p):
        digits = re.sub(r"\D", "", p)
        return 9 <= len(digits) <= 15

    def extract_emails(self, html):
        seen, out = set(), []
        for e in self._EMAIL_RE.findall(html or ""):
            e = e.strip().lower().rstrip(".")
            if e not in seen and self._valid_email(e):
                seen.add(e)
                out.append(e)
        return out

    def extract_phone_numbers(self, html):
        seen, out = set(), []
        for m in self._PHONE_RE.finditer(html or ""):
            raw = m.group(0)
            digits = re.sub(r"\D", "", raw)
            p = ("+" + digits) if raw.lstrip().startswith("+") else digits
            if p not in seen and self._valid_phone(p):
                seen.add(p)
                out.append(p)
        return out

    def extract_social_media_profiles(self, html):
        seen, out = set(), []
        for m in re.finditer(r"(https?://)?(?:www\.)?(?:facebook|instagram|linkedin|twitter|x|tiktok|youtube)\.com/[\w./@\-+]+", html or ""):
            u = m.group(0).rstrip(").,;'\"")
            if not u.startswith("http"):
                u = "https://" + u
            if u not in seen:
                seen.add(u)
                out.append(u)
        return out

    def extract_business_info(self, html):
        address = hours = ""
        m = re.search(r'"streetAddress"\s*:\s*"([^"]{5,120})"', html or "")
        if m:
            address = m.group(1)
        if not address:
            m = re.search(r"(?:Address|پتہ)\s*[:：]\s*([^<\n]{8,120})", html or "")
            if m:
                address = m.group(1).strip()
        m = re.search(r'"openingHours"\s*:\s*"([^"]{5,80})"', html or "")
        if m:
            hours = m.group(1)
        if not hours:
            m = re.search(r"((?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)[^\n<]{2,50}?"
                      r"\d{1,2}(?::\d{2})?\s*(?:am|pm)?[^\n<]{0,20})",
                      html or "", re.I)
            if m:
                hours = m.group(1).strip()
        return address, hours

    def save_to_database(self, url, contact_dict):
        con = _db()
        row = con.execute("SELECT emails,phones,socials,address,hours FROM contacts "
                          "WHERE url=?", (url,)).fetchone()
        if row:
            old = [set((row[i] or "").split("|")) - {""} for i in range(5)]
            new = [contact_dict.get(k) or [] for k in
                   ("emails", "phones", "socials", "address", "hours")]
            merged = []
            for o, n in zip(old, new):
                nl = n if isinstance(n, list) else ([n] if n else [])
                merged.append("|".join(sorted(o | set(nl))))
            vals = merged
        else:
            vals = ["|".join(contact_dict.get(k) or []) for k in
                    ("emails", "phones", "socials", "address", "hours")]
        con.execute("""INSERT OR REPLACE INTO contacts VALUES (?,?,?,?,?,?,?)""",
                    (url, vals[0], vals[1], vals[2], vals[3], vals[4], _now()))
        con.commit()
        con.close()

    def extract_and_organize(self, website_url):
        if requests is None:
            return "❌ requests module nahi"
        try:
            html = _fetch(website_url)
        except Exception as e:
            return "❌ Website nahi khuli: %s" % str(e)[:100]
        pages = [html]
        m = re.search(r'href="([^"]*contact[^"]*)"', html[:80000], re.I)
        if m:
            link = urllib.parse.urljoin(website_url + "/", m.group(1))
            try:
                pages.append(_fetch(link, timeout=10))
            except Exception as _e:
                _sf_log(__file__, 0, _e)
        all_html = "\n".join(pages)
        d = {"emails": self.extract_emails(all_html),
             "phones": self.extract_phone_numbers(all_html),
             "socials": self.extract_social_media_profiles(all_html)}
        d["address"], d["hours"] = self.extract_business_info(all_html)
        self.save_to_database(website_url, d)
        return self._fmt(url=website_url, **d)

    def _fmt(self, url="", emails=None, phones=None, socials=None,
             address="", hours=""):
        out = ["📇 CONTACTS — %s (SQLite me save ✅)" % url[:70]]
        out.append("📧 Emails: %s" % (", ".join(emails[:8]) or "—"))
        out.append("📞 Phones: %s" % (", ".join(phones[:8]) or "—"))
        out.append("🌐 Social: %s" % (", ".join(s[:60] for s in socials[:5]) or "—"))
        out.append("📍 Address: %s" % (address or "—"))
        out.append("🕐 Hours: %s" % (hours or "—"))
        return "\n".join(out)

    def query(self, url=None, n=10):
        con = _db()
        if url:
            rows = con.execute("SELECT * FROM contacts WHERE url LIKE ?",
                               ("%" + url + "%",)).fetchall()
        else:
            rows = con.execute("SELECT * FROM contacts ORDER BY updated DESC "
                               "LIMIT ?", (int(n),)).fetchall()
        con.close()
        if not rows:
            return "📇 DB khaali — 'contact save <url>' se pehla contact dalo"
        return "\n\n".join(self._fmt(url=r[0], emails=(r[1] or "").split("|"),
                                     phones=(r[2] or "").split("|"),
                                     socials=(r[3] or "").split("|"),
                                     address=r[4] or "", hours=r[5] or "")
                           for r in rows)


# ============================================================
# ENHANCEMENT #5 — INTELLIGENT CONTENT SUMMARIZER
# ============================================================
class ContentSummarizer:
    """Extractive summary — sentence scoring (word-freq + position bonus),
    3 sizes: short 50 / medium 150 / long 300 words. 100% offline."""

    TARGET = {"short": 50, "medium": 150, "long": 300}

    def extract_key_sentences(self, text):
        sents = re.split(r"(?<=[.!?۔])\s+", text or "")
        return [s.strip() for s in sents if len(s.strip().split()) >= 4][:400]

    def score_sentences(self, sentences):
        freq = {}
        for s in sentences:
            for w in re.findall(r"[a-z\u0600-\u06ff]{3,}", s.lower()):
                if w not in _STOP:
                    freq[w] = freq.get(w, 0) + 1
        top = sorted(freq.values(), reverse=True)[:40]
        denom = (top[0] if top else 1)
        scored = []
        for i, s in enumerate(sentences):
            words = [w for w in re.findall(r"[a-z\u0600-\u06ff]{3,}", s.lower())
                     if w not in _STOP]
            if not words:
                continue
            base = sum(freq.get(w, 0) for w in words) / len(words) / denom
            bonus = 0.25 if i < 2 else 0.0
            if len(words) > 45:
                base *= 0.75
            scored.append((base + bonus, i, s))
        return scored

    def reorder_sentences_logically(self, picked):
        return [s for _, _, s in sorted(picked, key=lambda x: x[1])]

    def summarize(self, content, length="medium"):
        sents = self.extract_key_sentences(content)
        if not sents:
            return "🤔 Content khaali/chhota hai — summarize karne ke liye kuch nahi"
        target = self.TARGET.get(length, 150)
        scored = self.score_sentences(sents)
        picked, words = [], 0
        for score, i, s in sorted(scored, key=lambda x: -x[0]):
            picked.append((score, i, s))
            words += len(s.split())
            if words >= target:
                break
        out = self.reorder_sentences_logically(picked)
        if len(out) == 1 and len(content.split()) > target * 2:
            chunk = " ".join(sents)[:target * 7]
            return "📄 %s SUMMARY (%d words):\n%s…" % (length.upper(), target, chunk)
        return "📄 %s SUMMARY (%d sentences, ~%d words):\n%s" % (
            length.upper(), len(out), sum(len(s.split()) for s in out),
            " ".join(out))

    def summarize_url(self, url, length="medium"):
        try:
            html = _fetch(url)
        except Exception as e:
            return "❌ Page nahi khula: %s" % str(e)[:100]
        return self.summarize(_strip_html(html)[:40000], length)


# ============================================================
# ENHANCEMENT #6 — MULTI-LANGUAGE SUPPORT (130+ bhashaen)
# ============================================================
class MultiLanguageSupport:
    """Detect (script + Roman-Urdu heuristics) + translate (Google free
    endpoint) + neural voice (Edge-TTS). Offline detect, online translate."""

    LANGS = {
        "ur": "Urdu", "en": "English", "hi": "Hindi", "ar": "Arabic",
        "fa": "Persian", "ps": "Pashto", "sd": "Sindhi", "pa": "Punjabi",
        "tr": "Turkish", "zh": "Chinese", "ja": "Japanese", "ko": "Korean",
        "ru": "Russian", "fr": "French", "es": "Spanish", "de": "German",
        "it": "Italian", "pt": "Portuguese", "nl": "Dutch", "sv": "Swedish",
        "pl": "Polish", "uk": "Ukrainian", "he": "Hebrew", "th": "Thai",
        "vi": "Vietnamese", "id": "Indonesian", "ms": "Malay", "tl": "Filipino",
        "bn": "Bengali", "ta": "Tamil", "te": "Telugu", "ml": "Malayalam",
        "mr": "Marathi", "gu": "Gujarati", "kn": "Kannada", "ne": "Nepali",
        "si": "Sinhala", "my": "Burmese", "km": "Khmer", "lo": "Lao",
        "sw": "Swahili", "am": "Amharic", "ha": "Hausa", "yo": "Yoruba",
        "af": "Afrikaans", "el": "Greek", "hu": "Hungarian", "cs": "Czech",
        "ro": "Romanian", "fi": "Finnish", "da": "Danish", "no": "Norwegian",
        "bg": "Bulgarian", "hr": "Croatian", "sk": "Slovak", "sr": "Serbian",
        "ka": "Georgian", "hy": "Armenian", "az": "Azerbaijani", "kk": "Kazakh",
        "uz": "Uzbek", "ky": "Kyrgyz", "mn": "Mongolian", "la": "Latin",
        "eo": "Esperanto", "cy": "Welsh", "ga": "Irish", "is": "Icelandic",
        "et": "Estonian", "lv": "Latvian", "lt": "Lithuanian", "sl": "Slovenian",
    }
    URDU_ROMAN = {"hai", "hain", "kya", "karo", "karna", "nahi", "nahin", "bhai",
                  "mera", "aap", "tum", "acha", "theek", "kaam", "mujhe", "yeh",
                  "woh", "kaise", "kyun", "bohat", "bahut"}

    def supported_languages(self):
        return ("🌐 OKTIMAS %d+ bhashaen bolta hai (Google engine 130+ support "
                "karta hai). Major: %s … 'translate <text> to <lang-code>'" %
                (len(self.LANGS), ", ".join("%s=%s" % kv for kv in
                                            list(self.LANGS.items())[:14])))

    def detect_user_language(self, text):
        t = text or ""
        if re.search(r"[\u0600-\u06FF]", t):
            if any(c in t for c in "ٹڈڑںےھگی"):
                return "ur"
            return "ar"
        if re.search(r"[\u0900-\u097F]", t):
            return "hi"
        if re.search(r"[\u4E00-\u9FFF]", t):
            return "zh"
        if re.search(r"[\u3040-\u30FF]", t):
            return "ja"
        if re.search(r"[\uAC00-\uD7AF]", t):
            return "ko"
        if re.search(r"[\u0400-\u04FF]", t):
            return "ru"
        words = set(re.findall(r"[a-z']+", t.lower()))
        hits = len(words & self.URDU_ROMAN)
        if hits >= 2:
            return "ur"
        return "en"

    def translate_content(self, text, target_language, retries=2):
        if not (text or "").strip():
            return "❌ Translate karne ke liye text do"
        tl = (target_language or "en").strip().lower()
        tl = tl if tl in self.LANGS else {"urdu": "ur", "english": "en",
            "hindi": "hi", "arabic": "ar", "french": "fr", "spanish": "es",
            "chinese": "zh", "german": "de", "turkish": "tr"}.get(tl, tl[:5])
        if requests is None:
            return "❌ requests module nahi"
        delay = 1.0
        for attempt in range(retries + 1):
            try:
                r = requests.get(
                    "https://translate.googleapis.com/translate_a/single",
                    params={"client": "gtx", "sl": "auto", "tl": tl, "dt": "t",
                            "q": text[:4500]},
                    headers=_UA, timeout=12)
                data = r.json()
                out = "".join(part[0] for part in data[0] if part and part[0])
                src = data[2] if len(data) > 2 else "?"
                return ("🌍 [%s → %s]\n%s" % (
                    self.LANGS.get(src, src), self.LANGS.get(tl, tl), out))
            except Exception as e:
                if attempt == retries:
                    return ("❌ Translate fail: %s (offline fallback: brain "
                            "apni memory se chhota translate kar sakta hai)"
                            % str(e)[:80])
                time.sleep(delay)
                delay *= 2

    def generate_voice_response(self, text, language="ur"):
        """Neural voice MP3 (Edge-TTS — pehle se installed) + autoplay."""
        try:
            import asyncio
            import edge_tts

            async def _go():
                voices = {"ur": "ur-PK-AsadNeural", "hi": "hi-IN-MadhurNeural",
                          "ar": "ar-SA-HamedNeural"}
                v = voices.get(language, "en-US-ChristopherNeural")
                path = os.path.join(_DIR, "voice_out.mp3")
                await edge_tts.Communicate(text[:600], v).save(path)
                return path
            path = None
            try:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    import concurrent.futures
                    with concurrent.futures.ThreadPoolExecutor(1) as ex:
                        path = ex.submit(asyncio.run, _go()).result(timeout=30)
                else:
                    path = loop.run_until_complete(_go())
            except Exception as _e:
                path = asyncio.run(_go())
            if path and os.path.exists(path):
                try:
                    os.startfile(path)
                    return "🔊 Voice chal rahi hai (%s)" % language
                except Exception as _e:
                    return "🔊 MP3 ban gaya: %s" % path
            return "❌ Voice generate nahi hua"
        except Exception as e:
            return "❌ Voice engine: %s (dashboard ka 🔊 button bhi use kar sakte ho)" % str(e)[:80]


# ============================================================
# ENHANCEMENT #7 — VOICE COMMAND SYSTEM ("Hey Oktimas" — asli brain)
# ============================================================
class VoiceCommandSystem:
    """Mic → speech-to-text → ASLI MasterBrain → neural voice jawab.
    Dashboard me wake-word pehle se hai; ye CLI/mic wala full loop hai."""

    _brain = None

    def listen_for_command(self, language="ur-PK"):
        try:
            import speech_recognition as sr
        except Exception as _e:
            raise RuntimeError("speech_recognition install nahi — pip install "
                               "SpeechRecognition + PyAudio (ya dashboard ka 🎤 use karo)")
        r = sr.Recognizer()
        with sr.Microphone() as src:
            r.adjust_for_ambient_noise(src, duration=0.6)
            print("🎙 Sun raha hoon…")
            audio = r.listen(src, timeout=8, phrase_time_limit=12)
        return self.convert_speech_to_text(audio, language)

    def convert_speech_to_text(self, audio, language="ur-PK"):
        import speech_recognition as sr
        r = sr.Recognizer()
        try:
            return r.recognize_google(audio, language=language)
        except Exception as e:
            raise RuntimeError("Samajh nahi aaya: %s" % str(e)[:60])

    def _get_brain(self):
        if self._brain is None:
            from brain.master_brain import MasterBrain
            from brain.memory_engine import memory_engine
            self._brain = MasterBrain(memory_engine)
        return self._brain

    def understand_command(self, text):
        return (text or "").strip()

    def execute_voice_command(self, command):
        return self._get_brain().process(self.understand_command(command))

    def respond_with_voice(self, text, language="ur"):
        return MLS.generate_voice_response(text, language)

    def voice_mode(self, language="ur-PK"):
        print("🎤 OKTIMAS VOICE MODE — bolo 'band karo' ya Ctrl+C se niklo")
        while True:
            try:
                text = self.listen_for_command(language)
                print("🗣 Aap:", text)
                if any(w in text.lower() for w in ("band karo", "exit", "quit")):
                    self.respond_with_voice("Allah Hafiz!", "ur")
                    break
                reply = self.execute_voice_command(text)
                print("🤖 OKTIMAS:", str(reply)[:600])
                self.respond_with_voice(str(reply)[:400],
                                        MLS.detect_user_language(str(reply)))
            except KeyboardInterrupt:
                break
            except Exception as e:
                print("⚠", str(e)[:120])


# singletons (module-level — threads/DB shared)
SF, PM, REC, CM, CS, MLS, VS = (SmartFilter(), PriceMonitor(),
                                RecommendationEngine(), ContactManager(),
                                ContentSummarizer(), MultiLanguageSupport(),
                                VoiceCommandSystem())


# ============================================================
# ROUTER — web_power_command(text)
# ============================================================
def smart_search(query, raw=8, top=5):
    """Existing web search → SmartFilter se TOP-N best results."""
    results = []
    try:
        from tools.web_search import google_search
        fn = google_search
    except Exception as _e:
        try:
            from brain.web_search import google_search
            fn = google_search
        except Exception as _e:
            fn = None
    if fn:
        try:
            results = fn(query, num=raw) or []
        except TypeError:
            try:
                results = fn(query) or []
            except Exception as _e:
                results = []
        except Exception as _e:
            results = []
    if not results:  # graceful fallback: Wikipedia API (koi key nahi)
        try:
            r = requests.get("https://en.wikipedia.org/w/api.php",
                             params={"action": "query", "list": "search",
                                     "srsearch": query, "format": "json"},
                             headers=_UA, timeout=10)
            results = [{"title": x["title"], "url": "https://en.wikipedia.org/wiki/" +
                        x["title"].replace(" ", "_"),
                        "snippet": re.sub(r"<[^>]+>", "", x.get("snippet", ""))}
                       for x in r.json().get("query", {}).get("search", [])[:raw]]
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    if not results:
        return "❌ Search fail — net check karo ya Serper key dekho"
    best = SF.filter_by_relevance(results, query, top=top)
    lines = ["🧠 SMART SEARCH — '%s' — TOP %d (relevance-filtered)" % (query, len(best))]
    for i, b in enumerate(best, 1):
        lines.append("%d. ⭐ %d%% — %s\n   %s" % (i, b["pct"],
                     b["title"][:90], b["url"][:90]))
    return "\n".join(lines)


def web_power_command(text):
    """'WEB & SEARCH' power layer ka router (tool: webpower)."""
    t = (text or "").strip()
    low = t.lower()
    if low in ("webpower help", "webpower empire"):
        t, low = "empire", "empire"
    elif low.startswith("webpower "):
        t = t[len("webpower "):].strip()
        low = t.lower()
    elif low.startswith("web power "):
        t = t[len("web power "):].strip()
        low = t.lower()

    if low in ("webpower", "web power", "webpower help", "webpower empire", ""):
        return ("⚡ WEB & SEARCH POWER (Wave-19) — 7 Enhancements:\n"
                "1. smart search <query>        — AI relevance-filter, TOP-5 (⭐%)\n"
                "2. price watch <url> <naam>    — 24/7 background price monitor\n"
                "   price status | price check <url>\n"
                "3. recommend <requirement>     — budget samajh kar TOP-3 + wajah\n"
                "4. contact save <url>          — contacts SQLite me organize\n"
                "   contacts [list|<url>]\n"
                "5. summarize <url ya text> [short|medium|long]\n"
                "6. translate <text> to <lang> | languages — 130+ bhashaen\n"
                "7. voice mode                  — mic se asli brain (CLI)\n"
                "+ 16 EMPIRE powers (Wave-21): deep search | news | seo | links | extract |\n"
                "   compare | keyword | watch | library | uptime | myip | dns | archive |\n"
                "   images | videos")

    if low.startswith("smart search ") or low == "smart search":
        q = t[len("smart search"):].strip()
        if not q:
            return "🧠 Query bhi likho: smart search best python library 2026"
        return smart_search(q)

    if low.startswith("price watch"):
        m = re.match(r"price watch\s+(\S+)\s+(.+)", t, re.I)
        if not m:
            return "👀 Aise likho: price watch <url> <product naam>"
        return PM.monitor_price(m.group(1), m.group(2))
    if low.startswith("price check"):
        url = t[len("price check"):].strip()
        price, note = PM.fetch_current_price(url)
        return ("💰 %s → %s" % (url[:70],
                ("%s %s" % (price, note)) if price else note))
    if low.startswith("price status"):
        return PM.status()

    if low.startswith(("recommend ", "suggest ")):
        req = re.sub(r"^(recommend|suggest)\s+", "", t, flags=re.I)
        return REC.get_smart_recommendation(req)

    if low.startswith("contact save"):
        url = t[len("contact save"):].strip()
        if not url:
            return "📇 URL likho: contact save example.com"
        return CM.extract_and_organize(url)
    if low.startswith("contacts"):
        arg = t[len("contacts"):].strip()
        return CM.query(url=arg) if arg else CM.query()

    if low.startswith("summarize"):
        rest = t[len("summarize"):].strip()
        m = re.match(r"(.*?)(?:\s+(short|medium|long))?$", rest, re.I)
        body, length = m.group(1).strip(), (m.group(2) or "medium").lower()
        if not body:
            return "📄 URL ya text likho: summarize <url|text> [short|medium|long]"
        if body.startswith("http"):
            return CS.summarize_url(body, length)
        if len(body.split()) < 40:
            return ("📄 Text chhota hai (%d words) — summary ke liye kam se kam "
                    "~40 words ya URL do" % len(body.split()))
        return CS.summarize(body, length)

    if low.startswith("translate "):
        m = re.match(r"translate\s+(.*?)\s+to\s+(\S+)\s*$", t, re.I | re.S)
        if not m:
            return "🌍 Aise likho: translate <text> to urdu"
        return MLS.translate_content(m.group(1), m.group(2))
    if low in ("languages", "language list", "bhashaen"):
        return MLS.supported_languages()

    if low.startswith("voice mode"):
        return ("🎤 Voice mode CLI se chalao:\n"
                "    python -c \"from brain.web_power import VS; VS.voice_mode()\"\n"
                "(ya dashboard ka 🎤 / 👂 hands-free — wahi asli brain hai)")

    try:
        from brain.web_empire import empire_command
        _emp = empire_command(t)
        if _emp:
            return _emp
    except Exception as _e:
        _sf_log(__file__, 0, _e)

    # auto-detect: lamba URL diya → smart summary
    m = re.match(r"^(https?://\S+)\s*(short|medium|long)?$", t)
    if m:
        return CS.summarize_url(m.group(1), (m.group(2) or "medium").lower())

    return ("🤔 Samajh nahi aaya — 'webpower' likho — 7 power features ki list "
            "mil jaye gi")


if __name__ == "__main__":
    print(web_power_command("webpower"))
