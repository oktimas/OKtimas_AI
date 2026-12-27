"""
OKTIMAS WEB SEARCH v4.0 — TURBO RACE
5 engines PARALLEL fire (Serper x3 keys + Tavily + DDG) — jo sab se
pehle jawab de wahi winner. Serial fallback (v3) ka average 5-15s tha;
race me latency = sab se tez engine (aam taur par <2s).
"""
import os
import time
import requests
from concurrent.futures import ThreadPoolExecutor, FIRST_COMPLETED, wait

# Keep-alive session: pehli call TLS handshake karti hai, baaki calls
# connection reuse se ~2x tez (race latency ka aadha hissa handshake hota hai)

# --- silent-failure logging (auto-added) ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.silent")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _sf_log(file, lineno, exc):
    _sf_logger.warning("failure at %s:%s %s: %s", file, lineno, type(exc).__name__, exc)

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})


def _serper_keys():
    keys = []
    for name in ("SERPER_API_KEY", "SERPER_API_KEY_2", "SERPER_API_KEY_3"):
        k = os.getenv(name, "").strip()
        if k and len(k) > 5 and k not in keys:
            keys.append(k)
    return keys


def search_web(query, max_results=5):
    """RACE: saare engines parallel — first valid result turant return."""
    if not query:
        return "❌ Query khali hai"
    t0 = time.time()
    jobs = []
    for i, key in enumerate(_serper_keys(), 1):
        jobs.append((f"google-{i}", lambda k=key: _search_serper(query, k, max_results)))
    tk = os.getenv("TAVILY_API_KEY", "").strip()
    if tk and len(tk) > 5:
        jobs.append(("tavily", lambda: _search_tavily(query, tk, max_results)))
    jobs.append(("duckduckgo", lambda: _search_ddg(query, max_results)))

    winner = _race(jobs, timeout=8.0)
    dt = time.time() - t0
    if winner:
        name, result = winner
        return (result + f"\n\n⚡ RACE: {name} ne jeeta — {dt:.2f}s me "
                f"({len(jobs)} engines parallel)")
    return _search_wikipedia(query)


def search_web_all(query, max_results=8):
    """MERGE mode: saare engines ka result jodo + dedupe (deep research)."""
    if not query:
        return "❌ Query khali hai"
    t0 = time.time()
    jobs = [("google", lambda: _search_serper(query, _serper_keys()[0], max_results))]
    tk = os.getenv("TAVILY_API_KEY", "").strip()
    if tk and len(tk) > 5:
        jobs.append(("tavily", lambda: _search_tavily(query, tk, max_results)))
    jobs.append(("duckduckgo", lambda: _search_ddg(query, max_results)))

    with ThreadPoolExecutor(max_workers=len(jobs)) as ex:
        futs = {ex.submit(fn): name for name, fn in jobs}
        merged, seen = [], set()
        for f in futs:
            try:
                r = f.result()
            except Exception:
                r = None
            if not r:
                continue
            for line in r.split("\n"):
                s = line.strip()
                if s.startswith("📌") or s.startswith("✅") or s.startswith("📚"):
                    dedup = s[:70].lower()
                    if dedup not in seen:
                        seen.add(dedup)
                        merged.append(s)
    dt = time.time() - t0
    if merged:
        return (f"🔍 MERGED Search: {query}\n\n" + "\n\n".join(merged[:max_results])
                + f"\n\n⚡ {len(jobs)} engines merged in {dt:.2f}s")
    return _search_wikipedia(query)


def _race(jobs, timeout=8.0):
    """Parallel race — jo engine pehle valid result de, wahi winner."""
    if not jobs:
        return None
    with ThreadPoolExecutor(max_workers=len(jobs)) as ex:
        futs = {ex.submit(fn): name for name, fn in jobs}
        pending = set(futs)
        deadline = time.time() + timeout
        while pending:
            left = max(0.05, deadline - time.time())
            done, pending = wait(pending, timeout=left,
                                 return_when=FIRST_COMPLETED)
            for f in done:
                try:
                    r = f.result()
                except Exception:
                    r = None
                if r:
                    return (futs[f], r)
    return None


def _search_serper(query, api_key, max_results):
    try:
        url = "https://google.serper.dev/search"
        headers = {"X-API-KEY": api_key, "Content-Type": "application/json"}
        payload = {"q": query, "num": max_results}
        res = SESSION.post(url, headers=headers, json=payload, timeout=7)

        if res.status_code == 200:
            data = res.json()
            results = []

            if data.get("answerBox"):
                box = data["answerBox"]
                if box.get("answer"):
                    results.append(f"✅ {box['answer']}")
                elif box.get("snippet"):
                    results.append(f"✅ {box['snippet']}")

            if data.get("knowledgeGraph"):
                kg = data["knowledgeGraph"]
                title = kg.get("title", "")
                desc = kg.get("description", "")
                if title and desc:
                    results.append(f"📚 {title}: {desc[:200]}")

            for r in data.get("organic", [])[:max_results]:
                title = r.get("title", "")[:80]
                snippet = r.get("snippet", "")[:200]
                link = r.get("link", "")[:60]
                results.append(f"📌 {title}\n   {snippet}\n   🔗 {link}")

            if results:
                return f"🔍 Google Search: {query}\n\n" + "\n\n".join(results)

        elif res.status_code == 401:
            print("[Search] Serper key invalid")
        elif res.status_code == 429:
            print("[Search] Serper quota khatam")
        else:
            print(f"[Search] Serper error: {res.status_code}")

    except Exception as e:
        print(f"[Search] Serper exception: {str(e)[:80]}")
    return None


def _search_tavily(query, api_key, max_results):
    try:
        res = SESSION.post(
            "https://api.tavily.com/search",
            headers={"Authorization": f"Bearer {api_key}",
                     "Content-Type": "application/json"},
            json={"query": query, "max_results": max_results,
                  "search_depth": "basic", "include_answer": True},
            timeout=7)
        if res.status_code == 200:
            data = res.json()
            results = []
            if data.get("answer"):
                results.append(f"✅ {data['answer'][:300]}")
            for r in data.get("results", [])[:max_results]:
                title = r.get("title", "")[:80]
                content = r.get("content", "")[:200]
                link = r.get("url", "")[:60]
                results.append(f"📌 {title}\n   {content}\n   🔗 {link}")
            if results:
                return f"🔍 Tavily Search: {query}\n\n" + "\n\n".join(results)
        else:
            print(f"[Search] Tavily error: {res.status_code}")
    except Exception as e:
        print(f"[Search] Tavily exception: {str(e)[:80]}")
    return None


def _search_ddg(query, max_results):
    try:
        from ddgs import DDGS
        results = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=max_results):
                title = r.get("title", "")[:80]
                body = r.get("body", "")[:250]
                results.append(f"📌 {title}\n   {body}")
        if results:
            return f"🔍 Search: {query}\n\n" + "\n\n".join(results)
    except ImportError:
        pass
    except Exception as e:
        print(f"[Search] DDG error: {str(e)[:80]}")
    return None


def _search_wikipedia(query):
    try:
        clean = query.replace(" ", "_")
        url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{clean}"
        res = requests.get(url, timeout=8)
        if res.status_code == 200:
            d = res.json()
            return f"📚 {d.get('title', query)}\n{d.get('extract', '')[:500]}"
    except Exception as _e:
        if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
            _sf_log(__file__, 206, _e)
        pass

    try:
        url = "https://en.wikipedia.org/w/api.php"
        params = {"action": "query", "list": "search",
                  "srsearch": query, "format": "json", "srlimit": 3}
        res = requests.get(url, params=params, timeout=8)
        if res.status_code == 200:
            hits = res.json().get("query", {}).get("search", [])
            if hits:
                lines = [f"📚 Wikipedia: {query}"]
                for h in hits:
                    title = h.get("title", "")
                    snippet = h.get("snippet", "").replace(
                        '<span class="searchmatch">', '').replace('</span>', '')[:150]
                    lines.append(f"   • {title}\n     {snippet}")
                return "\n".join(lines)
    except Exception as _e:
        if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
            _sf_log(__file__, 224, _e)
        pass

    return f"❌ '{query}' ke liye kuch nahi mila"


def search_news(query="world"):
    """News bhi race — Serper-news vs DDG-news parallel."""
    t0 = time.time()
    jobs = []
    keys = _serper_keys()
    if keys:
        jobs.append(("google-news",
                     lambda: _news_serper(query, keys[0])))
    jobs.append(("ddg-news", lambda: _news_ddg(query)))
    winner = _race(jobs, timeout=8.0)
    dt = time.time() - t0
    if winner:
        return winner[1] + f"\n⚡ {winner[0]} — {dt:.2f}s"
    return "❌ News nahi mili"


def _news_serper(query, api_key):
    try:
        url = "https://google.serper.dev/news"
        headers = {"X-API-KEY": api_key, "Content-Type": "application/json"}
        res = SESSION.post(url, headers=headers,
                            json={"q": query, "num": 5}, timeout=7)
        if res.status_code == 200:
            news = res.json().get("news", [])
            if news:
                lines = [f"📰 News: {query}"]
                for n in news[:5]:
                    title = n.get("title", "")[:100]
                    date = n.get("date", "")[:20]
                    lines.append(f"   • [{date}] {title}")
                return "\n".join(lines)
    except Exception as _e:
        if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
            _sf_log(__file__, 261, _e)
        pass
    return None


def _news_ddg(query):
    try:
        from ddgs import DDGS
        with DDGS() as ddgs:
            results = []
            for r in ddgs.news(query, max_results=5):
                title = r.get("title", "")[:100]
                date = r.get("date", "")[:10]
                results.append(f"   • [{date}] {title}")
            if results:
                return f"📰 News: {query}\n" + "\n".join(results)
    except Exception as _e:
        if not isinstance(_e, (SystemExit, KeyboardInterrupt)):
            _sf_log(__file__, 277, _e)
        pass
    return None
