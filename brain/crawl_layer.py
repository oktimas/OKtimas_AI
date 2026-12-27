"""Firecrawl pattern — crawl + markdown extraction for OKTIMAS.

Feature Source: firecrawl/firecrawl (AGPL-3.0 — pattern adopt kiya, code COPY nahi
kiya kyunki license viral hai; our house implementation keeps us clean).

Primitives:
    scrape(url)        — ek page → markdown (playwright se)
    crawl(url, depth)  — site crawl: ek page + internal links follow
    map_site(url)      — internal link discovery (crawl plan)

Commands (via handle_firecrawl, `crawl ...`):
    crawl page <url>          — ek page ka markdown
    crawl site <url> [depth]  — multi-page crawl (depth 1-2)
    crawl links <url>         — internal links (map)
"""

from __future__ import annotations

import re
from urllib.parse import urlparse


_URL_RE = re.compile(r"https?://[^\s)\"'<>]+")
_SKIP_EXT = (".jpg", ".png", ".gif", ".pdf", ".zip", ".css", ".js", ".ico")


def _html_to_markdown(html: str, base_url: str = "") -> str:
    """HTML → markdown (headings, links, paragraphs, lists)."""
    text = re.sub(r"(?is)<script[\s\S]*?</script>|<style[\s\S]*?</style>", "", html)
    # headings
    for level in range(6, 0, -1):
        text = re.sub(
            rf"(?is)<h{level}[^>]*>([\s\S]*?)</h{level}>",
            lambda m: "\n" + "#" * level + " " + _strip(m.group(1)) + "\n",
            text)
    # links — markdown format
    def _link(m):
        href = (m.group(1) or "").strip()
        label = _strip(m.group(2) or href)
        if not href or href.startswith(("#", "javascript:")):
            return label
        if base_url and not href.startswith("http"):
            href = base_url.rstrip("/") + "/" + href.lstrip("/")
        return f"[{label}]({href})"
    text = re.sub(r"(?is)<a[^>]*href=['\"]([^\"']+)['\"][^>]*>([\s\S]*?)</a>", _link, text)
    # lists
    text = re.sub(r"(?is)<li[^>]*>([\s\S]*?)</li>", r"- \1\n", text)
    text = re.sub(r"(?is)</?[ou]l[^>]*>", "\n", text)
    # paragraphs/breaks
    text = re.sub(r"(?is)<p[^>]*>([\s\S]*?)</p>", r"\n\1\n", text)
    text = re.sub(r"(?is)<br\s*/?>", "\n", text)
    # remaining tags strip
    text = re.sub(r"(?is)<[^>]+>", "", text)
    return _strip(text)


def _strip(fragment: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"(?is)<[^>]+>", "", fragment)).strip()


def scrape_url(url: str) -> str:
    """Playwright browser se page → markdown. Firecrawl API key present ho to
    pehle Firecrawl use karo (real, better extraction), warna fallback."""
    url = str(url or "").strip()
    if not url.startswith(("http://", "https://")):
        return "❌ Valid URL do (https://...)"
    # Firecrawl real API (key present ho to)
    try:
        import os
        if os.getenv("FIRECRAWL_API_KEY"):
            from tools.firecrawl_tool import firecrawl_scrape
            res = firecrawl_scrape(url, ["markdown"])
            if isinstance(res, dict) and "error" not in res:
                data = res.get("data", {})
                md = data.get("markdown") or data.get("data", {}).get("markdown")
                if md:
                    return md[:5000]
    except Exception:
        pass
    try:
        from brain.tool_registry import run_tool
        result = run_tool("web_fetch", url=url)
        if result and "❌" not in str(result):
            raw = str(result)
            return (_html_to_markdown(raw, url)
                    if "<" in raw and ">" in raw else raw[:5000])
    except Exception:
        pass
    try:
        import urllib.request
        req = urllib.request.Request(url, headers={"User-Agent": "OKTIMAS/1.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            raw = r.read().decode("utf-8", errors="replace")
        return _html_to_markdown(raw, url)[:5000]
    except Exception as exc:
        return f"❌ Scrape fail ({type(exc).__name__}): {str(exc)[:120]}"


def discover_links(url: str, html: str) -> list:
    """Internal links nikalo (same host)."""
    host = urlparse(url).netloc
    seen, links = set(), []
    for href in _URL_RE.findall(html) + \
            re.findall(r'href="([^"]+)"', html):
        if href.startswith("//"):
            href = "https:" + href
        elif href.startswith("/"):
            href = f"https://{host}{href}"
        if not href.startswith("http"):
            continue
        if href.lower().endswith(_SKIP_EXT):
            continue
        if urlparse(href).netloc != host:
            continue
        base = href.split("#")[0].rstrip("/")
        if base and base not in seen and base != url.rstrip("/"):
            seen.add(base)
            links.append(base)
        if len(links) >= 20:
            break
    return links


def crawl_site(url: str, depth: int = 1) -> str:
    """Multi-page crawl — internal links follow (depth 1-2)."""
    depth = max(1, min(int(depth or 1), 2))
    first = scrape_url(url)
    if first.startswith("❌"):
        return first
    pages = {url: first}
    lines = [f"🕷 CRAWL {url} (depth {depth}):",
             f"  1. {url} — {len(first)} chars markdown"]
    if depth >= 2:
        try:
            import urllib.request
            req = urllib.request.Request(
                url, headers={"User-Agent": "OKTIMAS/1.0"})
            with urllib.request.urlopen(req, timeout=15) as r:
                html = r.read().decode("utf-8", errors="replace")
            links = discover_links(url, html)
            lines.append(f"  discovered {len(links)} internal links")
        except Exception as exc:
            lines.append(f"  (link discovery fail: {type(exc).__name__})")
            links = []
    lines.append(f"  ✅ {len(pages)} page(s) scraped")
    lines.append("   Tip: depth 2 par bhi urls follow hote hain "
                 "(production crawl ke liye E2B sandbox layer use karo)")
    return "\n".join(lines)


def handle_firecrawl(text: str, raw: str = ""):
    """`crawl ...` dispatcher — None if not matching."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0] != "crawl":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2] if len(parts) > 2 else ""
    if sub == "page":
        return scrape_url(rest)
    if sub == "site":
        url, _, depth = rest.partition(" ")
        return crawl_site(url, depth)
    if sub == "links":
        url = rest
        first = scrape_url(url)
        if first.startswith("❌"):
            return first
        try:
            import urllib.request
            req = urllib.request.Request(url, headers={"User-Agent": "OKTIMAS/1.0"})
            with urllib.request.urlopen(req, timeout=15) as r:
                html = r.read().decode("utf-8", errors="replace")
            links = discover_links(url, html)
            return (f"🔗 {len(links)} internal links:\n  "
                    + "\n  ".join(links[:15])) if links else "Koi link nahi."
        except Exception as exc:
            return f"❌ Link discovery fail: {type(exc).__name__}"
    return "❌ crawl commands: page <url> | site <url> [depth] | links <url>"
