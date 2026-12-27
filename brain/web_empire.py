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

"""
OKTIMAS WEB & SEARCH EMPIRE (Wave-21) — WEB & SEARCH ko mukammal karna
======================================================================
Wave-19 ke 7 enhancements ke UPAR ye 16 naye powers:
  deep | news | seo | links | extract | compare | keyword
  watch | library | uptime | myip | dns | archive | images | videos
100% offline core, net-wale paths par existing keys (Serper/Tavily). Zero-LLM.
"""
import re
import json
import time
import sqlite3
import threading
import hashlib
import socket
import subprocess
import urllib.parse
from pathlib import Path

import brain.web_power as WP

_DIR = Path(WP._DIR)
_ARCH = _DIR / "web_archive"
_ARCH.mkdir(exist_ok=True)
_WATCH_F = _DIR / "web_watch.jsonl"
_THREADS = {}


def _db():
    con = WP._db()
    con.execute("""CREATE TABLE IF NOT EXISTS web_watch(
        name TEXT PRIMARY KEY, url TEXT, last_hash TEXT, updated TEXT)""")
    con.execute("""CREATE TABLE IF NOT EXISTS library(
        url TEXT PRIMARY KEY, title TEXT, tags TEXT, summary TEXT, added TEXT)""")
    return con


def _now():
    return time.strftime("%Y-%m-%d %H:%M:%S")


# ---------------------------------------------------------------- deep search
def _deep(q):
    j = _serper_ep("search", q, 10)
    raw = (j or {}).get("organic") or []
    if raw:
        out = ["🔎 DEEP SEARCH — " + q, ""]
        for i, r in enumerate(raw[:7], 1):
            out.append("%d. %s" % (i, (r.get("title") or "")[:90]))
            out.append("   %s" % (r.get("link") or "")[:100])
            out.append("   %s" % (r.get("snippet") or "")[:130])
        return "\n".join(out)
    try:
        from brain.web_search import search_web_all
        s = search_web_all(q, 10)
        if s and not str(s).startswith("❌"):
            return "🔎 DEEP SEARCH — " + q + "\n\n" + str(s)
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return "🕳 Koi nateeja nahi mila: " + q


# ---------------------------------------------------------------- news
def _news(q):
    j = _serper_ep("news", q or "world", 8)
    items = (j or {}).get("news") or []
    if items:
        out = ["📰 NEWS — " + (q or "world"), ""]
        for i, n in enumerate(items[:8], 1):
            out.append("%d. %s" % (i, (n.get("title") or "")[:95]))
            if n.get("link"):
                out.append("   %s" % n["link"][:100])
        return "\n".join(out)
    try:
        from brain.web_search import search_news
        s = search_news(q or "world")
        if s and "❌" not in s:
            return s
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return "📰 Koi news nahi mili: " + (q or "world")


# ---------------------------------------------------------------- seo
def _seo(url):
    t0 = time.time()
    html = WP._fetch(url)
    ms = int((time.time() - t0) * 1000)
    low = html.lower()

    def _meta(name):
        m = re.search(r'(?i)<meta[^>]+name=["\']' + name + r'["\'][^>]+content=["\']([^"\']*)', html)
        return (m.group(1) or "").strip() if m else ""

    title = re.search(r"(?is)<title[^>]*>(.*?)</title>", html)
    title = title.group(1).strip()[:100] if title else ""
    h1s = re.findall(r"(?is)<h1[^>]*>(.*?)</h1>", html)
    h1s = [re.sub(r"<[^>]+>", "", h).strip() for h in h1s][:3]
    imgs = re.findall(r"(?is)<img[^>]*>", html)
    noalt = [i for i in imgs if "alt=" not in i.lower()]
    links = len(re.findall(r"(?is)<a\s", html))
    words = len(WP._strip_html(html).split())
    o = ["🔍 SEO AUDIT — " + url[:80],
         "⚡ Load: %dms | Size: %dKB" % (ms, len(html) // 1024),
         "🏷 Title (%d chars): %s" % (len(title), title or "— NAHIN —"),
         "📝 Description: %s" % ((_meta("description")[:100]) or "— NAHIN —"),
         "#️⃣ H1: %d %s" % (len(h1s), ("| " + " / ".join(h1s[:2])) if h1s else ""),
         "🖼 Images: %d (bina alt: %d)" % (len(imgs), len(noalt)),
         "🔗 Links: %d | Words: %d" % (links, words)]
    score = 0
    if title: score += 25
    if _meta("description"): score += 25
    if len(h1s) == 1: score += 20
    if imgs and len(noalt) < len(imgs) * 0.3: score += 15
    if words > 300: score += 15
    o.append("📊 SEO Score: %d/100" % score)
    return "\n".join(o)


# ---------------------------------------------------------------- links
def _links(url):
    html = WP._fetch(url)
    base = url if url.endswith("/") else url.rsplit("/", 1)[0] + "/"
    seen, same, ext = set(), [], []
    for m in re.finditer(r'(?is)<a[^>]+href=["\']([^"\']+)["\']', html):
        href = m.group(1).strip()
        if href.startswith("#") or href.lower().startswith(("javascript:", "mailto:", "tel:")):
            continue
        full = urllib.parse.urljoin(base if href.startswith("/") else url, href)
        full = full.split("#")[0]
        if not full or full in seen:
            continue
        seen.add(full)
        (same if urllib.parse.urlparse(full).netloc == urllib.parse.urlparse(url).netloc else ext).append(full)
    return ("🔗 %s\n📄 Internal: %d | 🌐 External: %d\n\nINTERNAL (top 15):\n" % (url[:70], len(same), len(ext))
            + "\n".join(same[:15]) + "\n\nEXTERNAL (top 10):\n" + "\n".join(ext[:10]))


# ---------------------------------------------------------------- extract
def _extract(url, save=False):
    html = WP._fetch(url)
    text = WP._strip_html(html)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    mins = max(1, len(text.split()) // 220)
    title = re.search(r"(?is)<title[^>]*>(.*?)</title>", html)
    title = title.group(1).strip() if title else url
    out = ["📄 %s" % title[:90], "🕒 Reading time: ~%d min | Words: %d" % (mins, len(text.split())), ""]
    out.append(text[:1800])
    if save:
        p = _ARCH / (re.sub(r"\W+", "_", url)[:60] + ".txt")
        p.write_text(title + "\n" + url + "\n\n" + text, encoding="utf-8")
        out.append("\n💾 Save: " + str(p))
    return "\n".join(out)


# ---------------------------------------------------------------- compare
def _compare(u1, u2):
    t1 = set(WP._strip_html(WP._fetch(u1)).lower().split())
    t2 = set(WP._strip_html(WP._fetch(u2)).lower().split())
    if not t1 or not t2:
        return "❌ Kisi aik page ka content nahi parha ja saka"
    j = len(t1 & t2) / max(1, len(t1 | t2))
    return ("⚖️ COMPARE\n%s (%d words)\n%s (%d words)\n📊 Similarity: %d%%"
            % (u1[:60], len(t1), u2[:60], len(t2), int(j * 100)))


# ---------------------------------------------------------------- keyword
def _keyword(topic):
    j = _serper_ep("search", topic, 10)
    raw = (j or {}).get("organic") or []
    if not raw:
        try:
            from brain.web_search import search_web_all
            raw = [{"title": ln.strip()[:70], "snippet": ln.strip()}
                   for ln in str(search_web_all(topic, 10)).splitlines()
                   if ln.strip()[:2] in ("📌", "✅", "📚")]
        except Exception as _e:
            raw = []
    blob = " ".join(((r.get("title") or "") + " " + (r.get("snippet") or "")) for r in raw).lower()
    if not blob.strip():
        return "🔑 Koi data nahi mila: " + topic
    words = [w for w in re.findall(r"[a-z]{3,}", blob) if w not in WP._STOP]
    freq = {}
    for w in words:
        freq[w] = freq.get(w, 0) + 1
    top = sorted(freq.items(), key=lambda x: -x[1])[:15]
    bigrams = {}
    for a, b in zip(words, words[1:]):
        bigrams[a + " " + b] = bigrams.get(a + " " + b, 0) + 1
    btop = sorted(bigrams.items(), key=lambda x: -x[1])[:8]
    return ("🔑 KEYWORDS — " + topic + "\n\nTop words:\n" +
            "\n".join("%2d. %-22s %d" % (i, w, c) for i, (w, c) in enumerate(top, 1)) +
            "\n\nPhrases:\n" + "\n".join("• %s (%d)" % (p, c) for p, c in btop))


# ---------------------------------------------------------------- watch
def _watch_list_items():
    con = _db()
    rows = con.execute("SELECT name,url,last_hash,updated FROM web_watch ORDER BY name").fetchall()
    con.close()
    return rows


def _watch_add(url, name):
    con = _db()
    h = hashlib.md5(WP._strip_html(WP._fetch(url)).encode("utf-8", "replace")).hexdigest()
    con.execute("INSERT OR REPLACE INTO web_watch VALUES(?,?,?,?)", (name, url, h, _now()))
    con.commit()
    con.close()
    _ensure_watch()
    return "👀 Watch ON: %s → %s (har 10 min check)" % (name, url[:60])


def _ensure_watch():
    if _THREADS.get("webwatch") and _THREADS["webwatch"].is_alive():
        return
    def _loop():
        while True:
            time.sleep(600)
            try:
                con = _db()
                for name, url, last, _u in con.execute("SELECT name,url,last_hash,updated FROM web_watch").fetchall():
                    try:
                        h = hashlib.md5(WP._strip_html(WP._fetch(url)).encode("utf-8", "replace")).hexdigest()
                        if h != last:
                            con.execute("UPDATE web_watch SET last_hash=?, updated=? WHERE name=?", (h, _now(), name))
                            con.commit()
                            with open(_WATCH_F, "a", encoding="utf-8") as f:
                                f.write(json.dumps({"ts": _now(), "name": name, "url": url, "event": "change"}) + "\n")
                            from brain.pc_auto_core import notify
                            notify("OKTIMAS Web Watch", name + " page change ho gaya")
                    except Exception as _e:
                        continue
                con.close()
            except Exception as _e:
                continue
    t = threading.Thread(target=_loop, daemon=True)
    t.start()
    _THREADS["webwatch"] = t


def _watch(arg):
    if not arg or arg == "list":
        rows = _watch_list_items()
        if not rows:
            return "👀 Koi watch nahi — aise lagao: webpower watch <url> <naam>"
        return "👀 Watches:\n" + "\n".join("• %s → %s (%s)" % (n, u[:55], up) for n, u, h, up in rows)
    if arg.startswith("stop "):
        name = arg[5:].strip()
        con = _db()
        con.execute("DELETE FROM web_watch WHERE name=?", (name,))
        con.commit()
        con.close()
        return "🛑 Watch band: " + name
    m = re.match(r"(\S+)\s+(.+)", arg)
    if not m:
        return "👀 Aise likho: webpower watch <url> <naam> | watch list | watch stop <naam>"
    return _watch_add(m.group(1), m.group(2))


# ---------------------------------------------------------------- library
def _library(arg):
    con = _db()
    if arg.startswith("save "):
        m = re.match(r"save\s+(\S+)(?:\s+(.*))?$", arg)
        if not m:
            con.close()
            return "📚 Aise likho: webpower library save <url> [tags]"
        url, tags = m.group(1), (m.group(2) or "untagged")
        try:
            html = WP._fetch(url)
            title = re.search(r"(?is)<title[^>]*>(.*?)</title>", html)
            title = (title.group(1).strip()[:100] if title else url)
            summ = WP._strip_html(html)[:400]
        except Exception as e:
            title, summ = url, "(fetch fail: %s)" % e
        con.execute("INSERT OR REPLACE INTO library VALUES(?,?,?,?,?)", (url, title, tags, summ, _now()))
        con.commit()
        con.close()
        return "📚 Library me save: " + title[:70]
    if arg.startswith("find "):
        q = "%" + arg[5:].strip().lower() + "%"
        rows = con.execute("SELECT url,title,tags,added FROM library WHERE lower(title) LIKE ? OR lower(tags) LIKE ? OR lower(summary) LIKE ? LIMIT 10", (q, q, q)).fetchall()
        con.close()
        if not rows:
            return "📚 Kuch nahi mila: " + arg[5:]
        return "📚 Mila:\n" + "\n".join("• %s\n  %s [%s] %s" % (t, u[:70], g, a) for u, t, g, a in rows)
    rows = con.execute("SELECT url,title,tags,added FROM library ORDER BY added DESC LIMIT 15").fetchall()
    con.close()
    if not rows:
        return "📚 Library khali — aise bharo: webpower library save <url> [tags]"
    return "📚 Library (%d):\n" % len(rows) + "\n".join("• %s [%s]" % (t[:70], g) for u, t, g, a in rows)


# ---------------------------------------------------------------- uptime
def _uptime(url):
    if not url.lower().startswith(("http://", "https://")):
        url = "https://" + url
    t0 = time.time()
    try:
        html = WP._fetch(url, timeout=10)
        ms = int((time.time() - t0) * 1000)
        return "💓 UP ✅ %s — %dms, %dKB" % (url[:60], ms, len(html) // 1024)
    except Exception as e:
        return "💔 DOWN ❌ %s — %s" % (url[:60], str(e)[:80])


# ---------------------------------------------------------------- myip / dns
def _myip():
    import urllib.request
    for ep in ("https://api.ipify.org", "https://ifconfig.me/ip"):
        try:
            req = urllib.request.Request(ep, headers=WP._UA)
            ip = urllib.request.urlopen(req, timeout=8).read().decode().strip()
            if ip:
                return "🌍 Public IP: " + ip
        except Exception as _e:
            continue
    return "❌ Public IP nahi mila (net check karo)"


def _dns(domain):
    domain = domain.strip().split("/")[0]
    try:
        ip = socket.gethostbyname(domain)
    except Exception as e:
        return "❌ DNS fail: %s — %s" % (domain, e)
    out = ["🧭 DNS — " + domain, "A: " + ip]
    try:
        r = subprocess.run(["nslookup", "-type=MX", domain], capture_output=True, text=True, timeout=10)
        mx = [l.split()[-1] for l in (r.stdout or "").splitlines() if "mail exchanger" in l.lower()][:3]
        if mx:
            out.append("MX: " + ", ".join(mx))
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return "\n".join(out)


# ---------------------------------------------------------------- archive
def _archive(url):
    html = WP._fetch(url)
    p = _ARCH / (re.sub(r"\W+", "_", url)[:60] + "_" + time.strftime("%Y%m%d_%H%M%S") + ".html")
    p.write_text(html, encoding="utf-8")
    return "🗄 Archive: %s (%dKB)" % (str(p), len(html) // 1024)


# ---------------------------------------------------------------- images / videos
def _serper_ep(ep, q, n=8):
    try:
        from brain.web_search import _serper_keys
        keys = _serper_keys()
    except Exception as _e:
        keys = []
    if not keys:
        return None
    try:
        import requests
        r = requests.post("https://google.serper.dev/" + ep,
                          json={"q": q, "num": n},
                          headers={"X-API-KEY": keys[0], "Content-Type": "application/json"}, timeout=10)
        r.raise_for_status()
        return r.json()
    except Exception as _e:
        return None


def _images(q):
    j = _serper_ep("images", q)
    if j and j.get("images"):
        out = ["🖼 IMAGES — " + q, ""]
        for i, im in enumerate(j["images"][:8], 1):
            out.append("%d. %s" % (i, (im.get("title") or "")[:70]))
            out.append("   %s" % (im.get("imageUrl") or "")[:100])
        return "\n".join(out)
    try:
        from brain.web_search import search_web_all
        s = search_web_all(q + " images", 6)
        if s and not str(s).startswith("❌"):
            return "🖼 IMAGES (links) — " + q + "\n" + str(s)
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return "🖼 Koi image nahi mili: " + q


def _videos(q):
    j = _serper_ep("videos", q)
    if j and j.get("videos"):
        out = ["🎬 VIDEOS — " + q, ""]
        for i, v in enumerate(j["videos"][:8], 1):
            out.append("%d. %s" % (i, (v.get("title") or "")[:75]))
            out.append("   %s" % (v.get("link") or "")[:100])
        return "\n".join(out)
    try:
        from brain.web_search import search_web_all
        s = search_web_all(q + " video youtube", 6)
        if s and not str(s).startswith("❌"):
            return "🎬 VIDEOS (links) — " + q + "\n" + str(s)
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return "🎬 Koi video nahi mili: " + q


# ---------------------------------------------------------------- router
def empire_command(t):
    """web_power_command ke liye — Wave-21 empire commands. None agar match na ho."""
    low = (t or "").strip().lower()
    if low in ("empire", "web empire", "empire help"):
        return EMPIRE_HELP
    if low.startswith("deep search ") or low.startswith("deep "):
        q = re.sub(r"^(deep search|deep)\s+", "", t, flags=re.I).strip()
        if not q:
            return "🔎 Query likho: webpower deep search best laptop 2026"
        return _deep(q)
    if low.startswith("news"):
        return _news(t[4:].strip() if low != "news" else "")
    if low.startswith("seo "):
        return _seo(t[4:].strip())
    if low.startswith("links "):
        return _links(t[6:].strip())
    if low.startswith("extract "):
        rest = t[8:].strip()
        save = rest.endswith(" save")
        return _extract(rest[:-5].strip() if save else rest, save)
    if low.startswith("compare "):
        parts = [x.strip() for x in t[8:].split("|")]
        if len(parts) != 2:
            return "⚖️ Aise likho: webpower compare <url1> | <url2>"
        return _compare(parts[0], parts[1])
    if low.startswith("keyword "):
        return _keyword(t[8:].strip())
    if low.startswith("watch"):
        return _watch(t[5:].strip())
    if low.startswith("library"):
        return _library(t[7:].strip() or "")
    if low.startswith("uptime"):
        u = t[6:].strip()
        if not u:
            return "💓 URL likho: webpower uptime example.com"
        return _uptime(u)
    if low in ("myip", "my ip", "ip"):
        return _myip()
    if low.startswith("dns "):
        return _dns(t[4:])
    if low.startswith("archive "):
        return _archive(t[8:].strip())
    if low.startswith("images "):
        return _images(t[7:].strip())
    if low.startswith("videos ") or low.startswith("video "):
        return _videos(re.sub(r"^videos?\s+", "", t, flags=re.I).strip())
    return None


EMPIRE_HELP = (
    "🌐 WEB & SEARCH EMPIRE (Wave-21) — 16 naye powers:\n"
    "  deep search <q>      — multi-engine race + AI filter TOP-7\n"
    "  news [topic]         — live news search\n"
    "  seo <url>            — SEO audit + score /100\n"
    "  links <url>          — internal/external links\n"
    "  extract <url> [save] — article text + reading time\n"
    "  compare <url1> | <url2> — content similarity %\n"
    "  keyword <topic>      — keyword research (words + phrases)\n"
    "  watch <url> <naam>   — page-change monitor + alert\n"
    "  watch list | watch stop <naam>\n"
    "  library save <url> [tags] | library list | library find <q>\n"
    "  uptime <url>         — site zinda? + latency\n"
    "  myip                 — public IP\n"
    "  dns <domain>         — A/MX records\n"
    "  archive <url>        — poora HTML snapshot save\n"
    "  images <q> | videos <q> — image/video search\n"
    "(Wave-19 ke 7 powers bhi: smart search / price / recommend / contacts / summarize / translate / voice)")


if __name__ == "__main__":
    print(EMPIRE_HELP)
