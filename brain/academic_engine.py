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
OKTIMAS ACADEMIC RESEARCH ENGINE v1.0 — roadmap item #34.

Real papers, real citations — 100% free APIs (koi key nahi):
  - arXiv  (export.arxiv.org/api/query — Atom XML)
  - Crossref (api.crossref.org/works — JSON, DOI backbone)
  - Semantic Scholar (graph API — citations count, optional)

Offline core: parse/cite/cache — network ho ya na ho, kaam chalta hai.
Cache: brain/academic_cache.json (dedup by id, 500 cap).
Zero-LLM. _NOW injectable. Har network call graceful (crash nahi).
"""
import json
import os
import re
import tempfile
import xml.etree.ElementTree as ET
from datetime import datetime

BRAIN_DIR = os.path.dirname(os.path.abspath(__file__))
CACHE_FILE = os.path.join(BRAIN_DIR, "academic_cache.json")
CACHE_CAP = 500
UA = {"User-Agent": "OKTIMAS-Research/1.0 (personal research assistant)"}
_NOW = datetime.now

_ARXIV_NS = {"a": "http://www.w3.org/2005/Atom",
             "arxiv": "http://arxiv.org/schemas/atom"}

HELP = (
    "📚 ACADEMIC RESEARCH commands (arXiv + Crossref — free, no key):\n"
    "  academic search <query> [n 5]   — live search (net fail par cache se)\n"
    "  academic find <title>           — exact title khojo (arXiv)\n"
    "  academic cite <id> [apa|mla|ieee|bibtex]  — citation banao\n"
    "  academic cache [query]          — cache dekho / cache me khojo\n"
    "  academic status                 — cache + sources ka haal\n"
    "  academic help                   — yehi list"
)


# ============================================================
# PARSERS (offline — fixture-testable)
# ============================================================
def _clean(s):
    return re.sub(r"\s+", " ", str(s or "")).strip()


def _year_of(published):
    m = re.search(r"(\d{4})", str(published or ""))
    return m.group(1) if m else ""


def parse_arxiv(xml_text):
    """arXiv Atom XML → paper list (offline)."""
    papers = []
    try:
        root = ET.fromstring(xml_text)
    except Exception as _e:
        return papers
    for e in root.findall("a:entry", _ARXIV_NS):
        aid = _clean(e.findtext("a:id", "", _ARXIV_NS))
        m = re.search(r"abs/([\d.]+v?\d*)", aid)
        short = m.group(1) if m else aid
        authors = [_clean(a.findtext("a:name", "", _ARXIV_NS))
                   for a in e.findall("a:author", _ARXIV_NS)]
        cats = [c.get("term", "") for c in e.findall("a:category", _ARXIV_NS)]
        published = _clean(e.findtext("a:published", "", _ARXIV_NS))
        papers.append({
            "src": "arxiv", "id": "arxiv:" + short,
            "title": _clean(e.findtext("a:title", "", _ARXIV_NS)),
            "authors": [a for a in authors if a],
            "year": _year_of(published), "published": published[:10],
            "summary": _clean(e.findtext("a:summary", "", _ARXIV_NS))[:400],
            "url": "https://arxiv.org/abs/" + short,
            "cats": cats[:4],
        })
    return papers


def parse_crossref(json_obj):
    """Crossref JSON → paper list (offline)."""
    papers = []
    try:
        items = (json_obj or {}).get("message", {}).get("items", [])
    except Exception as _e:
        return papers
    for it in items:
        title = _clean((it.get("title") or [""])[0])
        if not title:
            continue
        authors = []
        for a in it.get("author", [])[:10]:
            nm = _clean("%s %s" % (a.get("given", ""), a.get("family", "")))
            if nm:
                authors.append(nm)
        date = (it.get("published-print") or it.get("published-online")
                or it.get("issued") or {}).get("date-parts", [[None]])[0]
        year = str(date[0]) if date and date[0] else ""
        doi = _clean(it.get("DOI", ""))
        venue = _clean((it.get("container-title") or [""])[0])
        papers.append({
            "src": "crossref", "id": "doi:" + doi if doi else "doi:?",
            "title": title, "authors": authors, "year": year,
            "venue": venue, "url": "https://doi.org/" + doi if doi else "",
            "cited": int(it.get("is-referenced-by-count", 0) or 0),
        })
    return papers


def parse_s2(json_obj):
    """Semantic Scholar JSON → paper list (offline)."""
    papers = []
    try:
        for it in (json_obj or {}).get("data", []):
            title = _clean(it.get("title", ""))
            if not title:
                continue
            authors = [_clean(a.get("name", ""))
                       for a in (it.get("authors") or [])[:10]]
            papers.append({
                "src": "s2", "id": "s2:" + _clean(it.get("paperId", "")),
                "title": title, "authors": [a for a in authors if a],
                "year": str(it.get("year", "") or ""),
                "venue": _clean(it.get("venue", "")),
                "url": it.get("url", "") or "",
                "cited": int(it.get("citationCount", 0) or 0),
                "summary": _clean(it.get("abstract", ""))[:400],
            })
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return papers


def _norm_title(t):
    return re.sub(r"[^a-z0-9]+", "", str(t or "").lower())


def dedup(papers):
    """Same title ek hi dafa (pehla jeeta — source priority jaisa aaya)."""
    seen, out = set(), []
    for p in papers:
        k = _norm_title(p.get("title"))
        if not k or k in seen:
            continue
        seen.add(k)
        out.append(p)
    return out


# ============================================================
# NETWORK (graceful — koi crash nahi)
# ============================================================
def _http_get(url, timeout=15):
    import requests
    r = requests.get(url, headers=UA, timeout=timeout)
    r.raise_for_status()
    return r.text


def arxiv_search(query, n=5, mode="all"):
    q = str(query or "").strip()
    if mode == "title":
        q = 'ti:"%s"' % q
    url = ("http://export.arxiv.org/api/query?search_query=%s&start=0&max_results=%d"
           "&sortBy=relevance" % (q.replace(" ", "+"), max(1, min(int(n), 20))))
    return parse_arxiv(_http_get(url))


def crossref_search(query, n=5):
    url = ("https://api.crossref.org/works?query=%s&rows=%d"
           "&select=title,author,DOI,issued,container-title,is-referenced-by-count,URL"
           % (str(query or "").replace(" ", "+"), max(1, min(int(n), 20))))
    return parse_crossref(json.loads(_http_get(url)))


def live_search(query, n=6):
    """arXiv + Crossref — (papers, errors). Ek fail ho to doosra chalta hai."""
    papers, errors = [], []
    try:
        papers += arxiv_search(query, n=n)
    except Exception as e:
        errors.append("arXiv: %s" % str(e)[:60])
    try:
        papers += crossref_search(query, n=n)
    except Exception as e:
        errors.append("Crossref: %s" % str(e)[:60])
    return dedup(papers), errors


# ============================================================
# CACHE
# ============================================================
def _load():
    try:
        with open(CACHE_FILE, encoding="utf-8") as f:
            d = json.load(f)
            if isinstance(d, dict):
                d.setdefault("papers", {})
                d.setdefault("queries", [])
                return d
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    return {"papers": {}, "queries": []}


def _save(d):
    try:
        fd, tmp = tempfile.mkstemp(dir=BRAIN_DIR, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
        os.replace(tmp, CACHE_FILE)
    except Exception as _e:
        _sf_log(__file__, 0, _e)


def cache_add(papers, query=""):
    d = _load()
    added = 0
    for p in papers:
        pid = p.get("id")
        if not pid or pid == "doi:?":
            continue
        if pid not in d["papers"]:
            p = dict(p)
            p["added"] = _NOW().strftime("%Y-%m-%d %H:%M")
            d["papers"][pid] = p
            added += 1
    if query:
        d["queries"].append({"q": query, "ts": _NOW().strftime("%Y-%m-%d %H:%M"),
                             "n": len(papers)})
        d["queries"] = d["queries"][-100:]
    if len(d["papers"]) > CACHE_CAP:  # purane pehle out
        keys = list(d["papers"].keys())
        for k in keys[:len(d["papers"]) - CACHE_CAP]:
            d["papers"].pop(k, None)
    _save(d)
    return added


def cache_search(query, n=8):
    """Cache ke andar fuzzy-ish token search (offline)."""
    d = _load()
    toks = [t for t in re.split(r"\W+", str(query).lower()) if len(t) > 2]
    if not toks:
        return []
    scored = []
    for p in d["papers"].values():
        hay = ("%s %s %s" % (p.get("title", ""),
                             " ".join(p.get("authors", [])),
                             p.get("summary", ""))).lower()
        score = sum(3 * (t in p.get("title", "").lower()) + (t in hay) for t in toks)
        if score:
            scored.append((score, p))
    scored.sort(key=lambda x: -x[0])
    return [p for _, p in scored[:n]]


def find(query):
    """Cache me exact-ish lookup: id ya title."""
    q = str(query or "").strip().lower()
    d = _load()
    if q in d["papers"]:
        return d["papers"][q]
    for pid, p in d["papers"].items():
        if q and (q == _norm_title(p.get("title")) or q in p.get("title", "").lower()):
            return p
    for pid, p in d["papers"].items():
        if q and q.split(":")[-1] in pid.lower():
            return p
    return None


# ============================================================
# CITATION (4 styles)
# ============================================================
def _authors_apa(authors):
    if not authors:
        return "Anon."
    if len(authors) == 1:
        return authors[0]
    if len(authors) <= 7:
        return ", ".join(authors[:-1]) + ", & " + authors[-1]
    return ", ".join(authors[:6]) + ", ... " + authors[-1]


def cite(paper, style="apa"):
    """paper dict → citation string (4 styles, offline)."""
    a = _authors_apa(paper.get("authors", []))
    y = paper.get("year") or "n.d."
    t = paper.get("title", "Untitled")
    v = paper.get("venue", "")
    u = paper.get("url", "")
    st = str(style or "apa").lower()
    if st in ("bibtex", "bib"):
        key = re.sub(r"\W+", "", (paper.get("authors", ["anon"])[0].split() or ["anon"])[-1]).lower()
        key = "%s%s" % (key or "anon", y)
        return ("@misc{%s,\n  title={%s},\n  author={%s},\n  year={%s}%s%s\n}"
                % (key, t, " and ".join(paper.get("authors", [])) or "Anon",
                   y, ",\n  howpublished={%s}" % v if v else "",
                   ",\n  url={%s}" % u if u else ""))
    if st == "mla":
        return '"%s." %s%s, %s%s.' % (t, v + ", " if v else "", a, y,
                                      ", " + u if u else "")
    if st == "ieee":
        return '[1] %s, "%s," %s%s, %s%s.' % (a, t, v + ", " if v else "",
                                              u, y, "")
    # APA default
    return "%s (%s). %s.%s%s" % (a, y, t, " " + v + "." if v else "",
                                 " " + u if u else "")


# ============================================================
# RENDER
# ============================================================
def _fmt_paper(p, idx=None):
    head = "%s%s" % ("%d. " % idx if idx else "", p.get("title", "?"))
    meta = []
    if p.get("authors"):
        au = p["authors"]
        meta.append(au[0] + (" et al." if len(au) > 1 else ""))
    if p.get("year"):
        meta.append(p["year"])
    if p.get("venue"):
        meta.append(p["venue"])
    if p.get("cited"):
        meta.append("%d citations" % p["cited"])
    meta.append(p.get("src", "?"))
    lines = [head, "   " + " | ".join(meta)]
    if p.get("summary"):
        lines.append("   📝 " + p["summary"][:180] + "...")
    lines.append("   🔗 %s   id: %s" % (p.get("url", "?"), p.get("id", "?")))
    return "\n".join(lines)


def _render(papers, title, errors=None, extra=""):
    if not papers:
        out = "❌ Kuch nahi mila."
        if errors:
            out += "\n   ⚠️ " + "; ".join(errors)
        return out
    lines = ["📚 %s — %d results" % (title, len(papers)), "─" * 58]
    for i, p in enumerate(papers, 1):
        lines.append(_fmt_paper(p, i))
    if errors:
        lines.append("⚠️ Partial: " + "; ".join(errors))
    if extra:
        lines.append(extra)
    return "\n".join(lines)


# ============================================================
# ROUTER
# ============================================================
_CMD_RE = re.compile(r"^(?:academic|papers|scholar)\b", re.I)


def academic_command(text=""):
    raw = str(text or "").strip()
    m = _CMD_RE.match(raw)
    if not m:
        return None
    rest = raw[m.end():].strip()
    low = rest.lower()

    if low in ("", "help", "?"):
        return HELP
    if low in ("status", "cache stats"):
        d = _load()
        return ("📚 ACADEMIC STATUS\n   Cached papers: %d (cap %d)\n"
                "   Queries logged: %d\n   Sources: arXiv ✅ Crossref ✅ "
                "(free — koi key nahi)\n   Last query: %s"
                % (len(d["papers"]), CACHE_CAP, len(d["queries"]),
                   d["queries"][-1]["q"] if d["queries"] else "—"))

    mm = re.match(r"^find\s+(.+)$", rest, re.I | re.S)
    if mm:
        q = mm.group(1).strip()
        try:
            papers = dedup(arxiv_search(q, n=4, mode="title"))
            if papers:
                cache_add(papers, q)
                return _render(papers, 'arXiv title: "%s"' % q[:60])
            return "❌ arXiv par ye title nahi mila: %s" % q[:80]
        except Exception as e:
            hit = cache_search(q)
            if hit:
                return _render(hit, 'offline cache: "%s"' % q[:50],
                               errors=["net: %s" % str(e)[:50]])
            return "❌ Net nahi chala aur cache khali: %s" % str(e)[:100]

    mm = re.match(r"^cite\s+(.+)$", rest, re.I | re.S)
    if mm:
        body = mm.group(1).strip()
        parts = body.split()
        style = "apa"
        cand = parts[0]
        if len(parts) > 1 and parts[-1].lower() in ("apa", "mla", "ieee", "bibtex", "bib"):
            style = parts[-1].lower()
            cand = " ".join(parts[:-1])
        else:
            cand = " ".join(parts)
        p = find(cand)
        if not p:
            # cache me nahi — arXiv se live
            try:
                got = dedup(arxiv_search(cand, n=3, mode="title"))
                if got:
                    cache_add(got, cand)
                    p = got[0]
            except Exception as _e:
                _sf_log(__file__, 0, _e)
        if not p:
            return ("❌ Paper nahi mila: %s\n   Pehle: academic search <query>, "
                    "phir id se cite karo." % cand[:70])
        return ("📖 CITATION (%s)\n%s\n\n   ↳ %s"
                % (style.upper(), cite(p, style), p.get("title", "")[:90]))

    mm = re.match(r"^cache(?:\s+(.+))?$", rest, re.I | re.S)
    if mm:
        q = (mm.group(1) or "").strip()
        if not q:
            d = _load()
            papers = list(d["papers"].values())[-8:]
            papers.reverse()
            return _render(papers, "cache (latest 8 / %d total)" % len(d["papers"]),
                           extra="💡 Khojne ke liye: academic cache <query>")
        hit = cache_search(q)
        return _render(hit, 'cache search: "%s"' % q[:50])

    mm = re.match(r"^search\s+(.+)$", rest, re.I | re.S)
    if mm:
        body = mm.group(1).strip()
        n = 6
        m2 = re.search(r"\bn\s*(\d{1,2})$", body, re.I)
        if m2:
            n = max(1, min(int(m2.group(1)), 20))
            body = body[:m2.start()].strip()
        if not body:
            return "❌ Query likho: academic search <query>"
        papers, errors = live_search(body, n=n)
        cache_add(papers, body)
        extra = "💡 Cite: academic cite %s [apa|mla|ieee|bibtex]" % (
            papers[0]["id"] if papers else "<id>")
        if not papers and errors:
            hit = cache_search(body)
            if hit:
                return _render(hit, 'offline cache: "%s"' % body[:50], errors=errors)
        return _render(papers, 'search: "%s"' % body[:60], errors=errors, extra=extra)

    return ("❌ Samjha nahi.\n" + HELP)


# ============================================================
# SELF-TEST (offline suite — network ko monkeypatch raise karta hai)
# ============================================================
_ARXIV_FIXTURE = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry>
    <id>http://arxiv.org/abs/1706.03762v7</id>
    <title>Attention Is All You Need</title>
    <summary>The dominant sequence transduction models are based on complex
    recurrent or convolutional neural networks.</summary>
    <published>2017-06-12T17:57:34Z</published>
    <author><name>Ashish Vaswani</name></author>
    <author><name>Noam Shazeer</name></author>
    <category term="cs.CL"/>
  </entry>
  <entry>
    <id>http://arxiv.org/abs/2303.08774v6</id>
    <title>GPT-4 Technical Report</title>
    <summary>We report the development of GPT-4.</summary>
    <published>2023-03-15T00:00:00Z</published>
    <author><name>OpenAI</name></author>
    <category term="cs.CL"/>
  </entry>
</feed>"""

_CROSSREF_FIXTURE = {
    "message": {"items": [
        {"title": ["Deep Learning"], "DOI": "10.1038/nature14539",
         "author": [{"given": "Yann", "family": "LeCun"},
                    {"given": "Yoshua", "family": "Bengio"}],
         "issued": {"date-parts": [[2015, 5, 27]]},
         "container-title": ["Nature"], "is-referenced-by-count": 90000},
        {"title": ["Attention Is All You Need"], "DOI": "10.5555/3295222",
         "author": [{"given": "Ashish", "family": "Vaswani"}],
         "issued": {"date-parts": [[2017]]},
         "container-title": ["NeurIPS"], "is-referenced-by-count": 100000},
    ]}
}

_S2_FIXTURE = {"data": [{"paperId": "abc123", "title": "Neural Machine Translation",
                         "authors": [{"name": "Dzmitry Bahdanau"}],
                         "year": 2014, "venue": "ICLR",
                         "citationCount": 30000, "url": "https://s2.org/abc123"}]}


def self_test():
    td = os.path.join(tempfile.gettempdir(), "okt_academic_selftest")
    try:
        os.makedirs(td, exist_ok=True)
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    old_cache, old_now, old_http = CACHE_FILE, _NOW, _http_get
    globals()["CACHE_FILE"] = os.path.join(td, "academic_cache.json")
    globals()["_NOW"] = lambda: datetime(2026, 10, 11, 12, 0, 0)

    def _dead(url, timeout=15):
        raise RuntimeError("offline (self-test)")
    globals()["_http_get"] = _dead
    results = []

    def check(name, cond, detail=""):
        results.append((name, bool(cond), str(detail)[:80]))

    try:
        # 1. arXiv parse
        pa = parse_arxiv(_ARXIV_FIXTURE)
        check("parse-arxiv", len(pa) == 2 and pa[0]["title"] == "Attention Is All You Need"
              and pa[0]["id"] == "arxiv:1706.03762v7" and pa[0]["year"] == "2017"
              and pa[0]["authors"][0] == "Ashish Vaswani", "%d papers" % len(pa))
        # 2. Crossref parse
        pc = parse_crossref(_CROSSREF_FIXTURE)
        check("parse-crossref", len(pc) == 2 and pc[0]["venue"] == "Nature"
              and pc[0]["cited"] == 90000 and pc[0]["id"] == "doi:10.1038/nature14539")
        # 3. S2 parse
        ps = parse_s2(_S2_FIXTURE)
        check("parse-s2", len(ps) == 1 and ps[0]["cited"] == 30000
              and ps[0]["authors"][0] == "Dzmitry Bahdanau")
        # 4. dedup
        merged = dedup(pa + pc + ps)
        check("dedup", len(merged) == 4, "%d unique (5 se)" % len(merged))
        # 5. cite styles
        c1 = cite(pa[0], "apa")
        c2 = cite(pa[0], "bibtex")
        c3 = cite(pa[0], "mla")
        c4 = cite(pa[0], "ieee")
        check("cite-apa", "Vaswani" in c1 and "2017" in c1 and "Attention" in c1)
        check("cite-bibtex", c2.startswith("@misc{") and "title={" in c2)
        check("cite-mla-ieee", "Vaswani" in c3 and "Vaswani" in c4 and "[1]" in c4)
        # 6. cache add + persist
        n = cache_add(merged, "attention")
        with open(CACHE_FILE, encoding="utf-8") as f:
            saved = json.load(f)
        check("cache-add", n == 4 and len(saved["papers"]) == 4
              and saved["queries"][-1]["q"] == "attention")
        # 7. cache search offline
        hit = cache_search("attention transformers")
        check("cache-search", hit and hit[0]["id"].startswith("arxiv:1706"))
        # 8. find by id + title
        check("find-id", (find("arxiv:1706.03762v7") or {}).get("year") == "2017")
        check("find-title", (find("deep learning") or {}).get("src") == "crossref")
        # 9. router: search (offline → cache fallback)
        r = academic_command("academic search attention mechanism")
        check("router-search-offline", "offline cache" in r and "Attention" in r)
        # 10. router: cite from cache
        r2 = academic_command("academic cite arxiv:1706.03762v7 bibtex")
        check("router-cite", "BIBTEX" in r2 and "@misc{" in r2)
        # 11. router: cache list + status + help + miss
        check("router-cache", "cache" in academic_command("academic cache").lower())
        check("router-status", "Cached papers: 4" in academic_command("academic status"))
        check("router-help", "ACADEMIC RESEARCH" in academic_command("academic help"))
        check("router-miss", academic_command("aaj mausam kaisa hai") is None
              and "ACADEMIC RESEARCH" in academic_command("academic"))
        # 12. render + empty
        rr = _render(merged[:2], "test")
        check("render", "1." in rr and "arxiv:" in rr and "—" in rr.replace("─", "—"))
        # 13. cache cap
        d = _load()
        d["papers"] = {("x%03d" % i): {"title": "t%d" % i} for i in range(CACHE_CAP + 20)}
        _save(d)
        cache_add([], "cap")
        check("cache-cap", len(_load()["papers"]) <= CACHE_CAP,
              "%d" % len(_load()["papers"]))
    finally:
        globals()["CACHE_FILE"], globals()["_NOW"], globals()["_http_get"] = \
            old_cache, old_now, old_http
        try:
            import shutil
            shutil.rmtree(td, ignore_errors=True)
        except Exception as _e:
            _sf_log(__file__, 0, _e)

    passed = sum(1 for _, ok, _ in results if ok)
    lines = [f"📚 ACADEMIC ENGINE SELF-TEST — {passed}/{len(results)} PASS"]
    for name, ok, detail in results:
        lines.append(f"   {'✅' if ok else '❌'} {name}" + (f" — {detail}" if detail else ""))
    return {"passed": passed, "total": len(results), "checks": results,
            "text": "\n".join(lines)}
