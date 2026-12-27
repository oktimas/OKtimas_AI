"""Web extraction + feed monitoring implementations (house code, stdlib only).

Behind #399-#420 of Hassan's second list: lxml, selectolax, parsel, trafilatura,
readability, newspaper4k, jusText, goose3, extruct, htmldate, courlan, html2text,
turndown, defuddle (web extraction) and RSSHub, FreshRSS, Miniflux, feedparser,
Huginn, changedetection.io, ArchiveBox, SingleFile (feeds + monitoring).

No third-party parser and no network call: the standard-library HTML parser and
ElementTree are enough to do the real work (strip boilerplate, pull links, read
metadata, parse RSS/Atom, diff two pages, plan an archive).  Everything here is
deterministic and safe to run offline on text the agent already has.
"""
from __future__ import annotations

import html as _html
import re
from html.parser import HTMLParser
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urljoin, urlparse

from brain import repo_bridge as rb

_BLOCK_TAGS = {"p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6",
               "section", "article", "blockquote", "pre", "table", "td", "th", "ul", "ol"}
_SKIP_TAGS = {"script", "style", "noscript", "svg", "iframe", "template"}


def _text_of(value: Any) -> str:
    if isinstance(value, dict):
        return str(value.get("html") or value.get("text") or value.get("content") or "")
    return str(value or "")


class _Extractor(HTMLParser):
    """One pass over the document: text, links, metadata, structure counts."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: List[str] = []
        self.links: List[Dict[str, str]] = []
        self.meta: Dict[str, str] = {}
        self.title = ""
        self.headings: List[Dict[str, Any]] = []
        self.counts: Dict[str, int] = {}
        self.jsonld = 0
        self.handlers: List[str] = []
        self._skip_depth = 0
        self._in_title = False
        self._in_heading: Optional[str] = None
        self._href: Optional[str] = None
        self._anchor_text: List[str] = []
        self._script_type = ""

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        self.counts[tag] = self.counts.get(tag, 0) + 1
        table = {k.lower(): (v or "") for k, v in attrs}
        for key, value in table.items():
            if key.startswith("on"):
                self.handlers.append("%s=%s" % (key, value[:40]))
        if tag in _SKIP_TAGS:
            self._skip_depth += 1
        if tag == "title":
            self._in_title = True
        if tag in ("h1", "h2", "h3"):
            self._in_heading = tag
        if tag == "a" and "href" in table:
            self._href = table["href"]
            self._anchor_text = []
        if tag == "meta":
            name = (table.get("name") or table.get("property") or "").lower()
            content = table.get("content") or ""
            if name and content:
                self.meta[name] = content
        if tag == "link" and "canonical" in table.get("rel", "").lower():
            self.meta["canonical"] = table.get("href", "")
        if tag == "html" and table.get("lang"):
            self.meta["lang"] = table["lang"]
        if tag == "script":
            self._script_type = table.get("type", "").lower()
            if "ld+json" in self._script_type:
                self.jsonld += 1
        if tag in _BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in _SKIP_TAGS and self._skip_depth:
            self._skip_depth -= 1
        if tag == "title":
            self._in_title = False
        if tag == self._in_heading:
            self._in_heading = None
        if tag == "a" and self._href is not None:
            self.links.append({"href": self._href,
                               "text": " ".join("".join(self._anchor_text).split())[:120]})
            self._href = None
            self._anchor_text = []
        if tag in _BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if self._skip_depth:
            return
        if self._in_title:
            self.title += data
            return
        if self._in_heading:
            self.headings.append({"level": self._in_heading,
                                  "text": " ".join(data.split())[:160]})
        if self._href is not None:
            self._anchor_text.append(data)
        self.parts.append(data)

    def text(self) -> str:
        raw = "".join(self.parts)
        raw = re.sub(r"[ \t\r\f\v]+", " ", raw)
        raw = re.sub(r"\n\s*\n+", "\n\n", raw)
        return raw.strip()


def _parse(markup: str) -> _Extractor:
    parser = _Extractor()
    try:
        parser.feed(markup)
        parser.close()
    except Exception:
        pass
    return parser


# =========================================================================== #
# web-extract domain
# =========================================================================== #
def extract_text(markup: Any, min_line: int = 1, max_chars: int = 20000) -> Dict[str, Any]:
    """Boilerplate-aware main text extraction (trafilatura/readability style)."""
    raw = _text_of(markup)
    if not raw.strip():
        return {"ok": False, "error": "html text required"}
    parser = _parse(raw)
    text = parser.text()
    lines = [line.strip() for line in text.split("\n") if len(line.strip()) >= max(1, int(min_line or 1))]
    body = "\n".join(lines)
    if not body:
        return {"ok": True, "text": "", "chars": 0, "words": 0, "lines": 0,
                "note": "the document has no visible text after boilerplate removal",
                "verdict": "empty"}
    clipped = body[: max(100, int(max_chars or 20000))]
    words = re.findall(r"\S+", body)
    link_text = " ".join(l["text"] for l in parser.links)
    link_ratio = len(re.findall(r"\S+", link_text)) / max(1, len(words))
    return {"ok": True, "chars": len(body), "words": len(words), "lines": len(lines),
            "text": clipped, "truncated": len(body) > len(clipped),
            "link_density": round(link_ratio, 4),
            "headings": len(parser.headings),
            "verdict": ("content page" if link_ratio < 0.4 else "navigation/boilerplate heavy")}


def extract_links(markup: Any, base: str = "") -> Dict[str, Any]:
    """Anchor extraction with absolute URLs and internal/external classification."""
    raw = _text_of(markup)
    if not raw.strip():
        return {"ok": False, "error": "html text required"}
    parser = _parse(raw)
    root = rb.clean(base, 300)
    host = urlparse(root).netloc.lower() if root else ""
    seen, internal, external = set(), [], []
    for link in parser.links:
        href = rb.clean(link["href"], 500)
        if not href or href.startswith(("#", "javascript:", "mailto:", "tel:")):
            continue
        absolute = urljoin(root, href) if root else href
        if absolute in seen:
            continue
        seen.add(absolute)
        entry = {"url": absolute, "text": link["text"]}
        target_host = urlparse(absolute).netloc.lower()
        (internal if (host and target_host == host) or (not host and href.startswith("/")) else external).append(entry)
    return {"ok": True, "links": len(seen), "internal": internal[:100],
            "external": external[:100], "internal_count": len(internal),
            "external_count": len(external), "base": root or None,
            "verdict": "%d link(s) resolved" % len(seen)}


def page_metadata(markup: Any) -> Dict[str, Any]:
    """Title, description, OpenGraph, canonical, lang, JSON-LD and a date guess."""
    raw = _text_of(markup)
    if not raw.strip():
        return {"ok": False, "error": "html text required"}
    parser = _parse(raw)
    meta = parser.meta
    title = " ".join(parser.title.split()) or meta.get("og:title", "")
    description = meta.get("description") or meta.get("og:description", "")
    date_hint = ""
    for key in ("article:published_time", "datepublished", "publishdate", "dc.date",
                "date", "og:updated_time"):
        if meta.get(key):
            date_hint = meta[key]
            break
    if not date_hint:
        match = re.search(r'"datePublished"\s*:\s*"([^"]+)"', raw) or \
            re.search(r"(?i)\b(20\d{2}-\d{2}-\d{2})\b", raw)
        date_hint = match.group(1) if match else ""
    og = {k: v for k, v in meta.items() if k.startswith("og:")}
    return {"ok": True, "title": title[:200], "description": description[:400],
            "canonical": meta.get("canonical", ""), "lang": meta.get("lang", ""),
            "og": og, "jsonld_blocks": parser.jsonld, "date_hint": date_hint,
            "has_description": bool(description),
            "verdict": "metadata complete" if title and description else "metadata incomplete"}


def html_clean(markup: Any, mode: str = "minify") -> Dict[str, Any]:
    """Safe HTML normalisation: comments/whitespace cleanup + inline-handler warning."""
    raw = _text_of(markup)
    if not raw.strip():
        return {"ok": False, "error": "html text required"}
    parser = _parse(raw)
    # keep the pieces a caller must not lose; a full rewrite is left to the caller
    without_comments = re.sub(r"(?s)<!--.*?-->", "", raw)
    collapsed = re.sub(r">\s+<", "><", without_comments)
    collapsed = re.sub(r"[ \t]{2,}", " ", collapsed)
    # scripts/iframes are kept but reported: stripping them is a policy decision
    scripts = len(re.findall(r"(?is)<script\b", raw))
    iframes = len(re.findall(r"(?is)<iframe\b", raw))
    return {"ok": True, "mode": rb.clean(mode, 20) or "minify",
            "original_chars": len(raw), "cleaned_chars": len(collapsed),
            "saved_pct": round(100 * (1 - len(collapsed) / max(1, len(raw))), 2),
            "comments_removed": len(re.findall(r"(?s)<!--", raw)),
            "scripts": scripts, "iframes": iframes,
            "inline_handlers": parser.handlers[:20],
            "unsafe_inline_handlers": len(parser.handlers),
            "cleaned": collapsed[:20000],
            "verdict": ("clean" if not parser.handlers else
                        "%d inline handler(s) — strip before rendering"
                        % len(parser.handlers))}


# =========================================================================== #
# feed-monitor domain
# =========================================================================== #
_ITEM_RE = re.compile(r"(?is)<item\b[^>]*>(.*?)</item>|<entry\b[^>]*>(.*?)</entry>")


def _tag(block: str, name: str) -> str:
    match = re.search(r"(?is)<%s\b[^>]*>(.*?)</%s>" % (name, name), block)
    if not match:
        match = re.search(r"(?is)<%s\b[^>]*>(.*?)</%s>" % (name, name), block)
    if not match:
        return ""
    value = re.sub(r"(?s)<!\[CDATA\[(.*?)\]\]>", r"\1", match.group(1))
    return " ".join(_html.unescape(re.sub(r"<[^>]+>", " ", value)).split())


def _attr(block: str, name: str) -> str:
    match = re.search(r'(?is)<%s\b[^>]*href="([^"]+)"' % name, block)
    if match:
        return match.group(1)
    match = re.search(r'(?is)<link\b[^>]*href="([^"]+)"', block)
    return match.group(1) if match else ""


def feed_parse(feed_text: Any, limit: int = 50) -> Dict[str, Any]:
    """Parse RSS 2.0 / Atom into items with title, link, date and summary."""
    raw = _text_of(feed_text)
    if not raw.strip():
        return {"ok": False, "error": "feed xml required"}
    kind = "atom" if re.search(r"(?is)<entry\b", raw) else "rss"
    channel_title = _tag(raw, "title")
    items: List[Dict[str, Any]] = []
    for match in _ITEM_RE.finditer(raw):
        block = match.group(1) or match.group(2) or ""
        link = _attr(block, "link") or _tag(block, "link") or _tag(block, "guid")
        title = _tag(block, "title")
        published = (_tag(block, "pubdate") or _tag(block, "published")
                     or _tag(block, "updated") or _tag(block, "dc:date"))
        summary = _tag(block, "description") or _tag(block, "summary") or _tag(block, "content")
        if not (title or link):
            continue
        items.append({"title": title[:200], "link": link[:500],
                      "published": published[:40],
                      "summary": summary[:400],
                      "has_summary": bool(summary)})
    if not items:
        # fall back to anchors, some feeds are rendered HTML pages
        parser = _parse(raw)
        for link in parser.links[: max(1, int(limit or 50))]:
            items.append({"title": link["text"], "link": link["href"],
                          "published": "", "summary": "", "has_summary": False})
    cap = max(1, min(int(limit or 50), 500))
    items = items[:cap]
    with_dates = sum(1 for i in items if i["published"])
    return {"ok": True, "kind": kind, "feed_title": channel_title[:200],
            "items": items, "item_count": len(items), "with_dates": with_dates,
            "verdict": ("valid feed" if items else "no items found — check the URL/format")}


def watch_plan(sources: Any, interval_minutes: int = 60) -> Dict[str, Any]:
    """Monitoring plan: polling intervals, conditional requests, dedupe keys."""
    rows = []
    for item in _as_list(sources):
        if isinstance(item, dict):
            url = rb.clean(item.get("url") or item.get("source"), 400)
            priority = rb.clean(item.get("priority") or "normal", 20).lower()
            changes = float(item.get("changes_per_day") or 1.0)
        else:
            url, priority, changes = rb.clean(item, 400), "normal", 1.0
        if url:
            rows.append({"url": url, "priority": priority, "changes_per_day": changes})
    if not rows:
        return {"ok": False, "error": "sources required",
                "example": {"sources": [{"url": "https://example.com/feed", "priority": "high"}]}}
    base = max(5, int(interval_minutes or 60))
    plan = []
    for row in rows:
        factor = {"high": 0.25, "normal": 1.0, "low": 4.0}.get(row["priority"], 1.0)
        every = max(5, int(base * factor))
        plan.append({"url": row["url"], "priority": row["priority"],
                     "every_minutes": every,
                     "requests_per_day": round(1440 / every, 1),
                     "conditional": "If-None-Match / If-Modified-Since (saves bandwidth)",
                     "dedupe_key": "sha256(title + published + link)"})
    total = sum(p["requests_per_day"] for p in plan)
    return {"ok": True, "sources": len(plan), "plan": plan,
            "requests_per_day": round(total, 1),
            "backoff": "on 429/5xx double the interval up to 8x, then alert",
            "verdict": "%d source(s), %.0f request(s)/day" % (len(plan), total)}


def page_diff(old: Any, new: Any, max_items: int = 40) -> Dict[str, Any]:
    """Content diff between two page snapshots (changedetection.io style)."""
    before = _text_of(old)
    after = _text_of(new)
    if not before.strip() and not after.strip():
        return {"ok": False, "error": "both snapshots are empty"}
    if "<" in before and ">" in before:
        before = _parse(before).text()
    if "<" in after and ">" in after:
        after = _parse(after).text()
    b_lines = [l.strip() for l in before.splitlines() if l.strip()]
    a_lines = [l.strip() for l in after.splitlines() if l.strip()]
    b_set, a_set = set(b_lines), set(a_lines)
    added = [l for l in a_lines if l not in b_set]
    removed = [l for l in b_lines if l not in a_set]
    sim = rb.jaccard(before, after)
    cap = max(1, min(int(max_items or 40), 200))
    return {"ok": True, "changed": bool(added or removed),
            "similarity": round(sim, 4),
            "added": added[:cap], "removed": removed[:cap],
            "added_count": len(added), "removed_count": len(removed),
            "old_lines": len(b_lines), "new_lines": len(a_lines),
            "verdict": ("changed: +%d/-%d line(s)" % (len(added), len(removed)))
                       if (added or removed) else "no change"}


def archive_plan(pages: Any, retention_days: int = 365) -> Dict[str, Any]:
    """Storage/dedupe plan for archiving pages (ArchiveBox / SingleFile style)."""
    rows = []
    for item in _as_list(pages):
        if isinstance(item, dict):
            url = rb.clean(item.get("url"), 500)
            size = float(item.get("size_kb") or 0.0)
            assets = int(item.get("assets") or 0)
        else:
            url, size, assets = rb.clean(item, 500), 0.0, 0
        if url:
            rows.append({"url": url, "size_kb": size or 250.0, "assets": assets})
    if not rows:
        return {"ok": False, "error": "pages required",
                "example": {"pages": [{"url": "https://example.com", "size_kb": 300}]}}
    total_mb = sum(r["size_kb"] for r in rows) / 1024.0
    per_day = 1.0 if not retention_days else max(1.0, retention_days)
    growth_mb_year = total_mb * (365 / per_day)
    return {"ok": True, "pages": len(rows), "total_mb": round(total_mb, 2),
            "avg_kb": round(sum(r["size_kb"] for r in rows) / len(rows), 1),
            "retention_days": int(retention_days or 365),
            "growth_mb_per_year": round(growth_mb_year, 1),
            "formats": ["WARC (full fidelity, dedupe-friendly)",
                        "SingleFile HTML (one file per page, portable)",
                        "PDF (reading copy, loses interactivity)"],
            "dedupe": "content hash of the readability text + WARC digest",
            "verdict": ("%d page(s), %.1f MB now" % (len(rows), total_mb))}


def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    return [value]


__all__ = ["extract_text", "extract_links", "page_metadata", "html_clean",
           "feed_parse", "watch_plan", "page_diff", "archive_plan"]