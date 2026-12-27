#!/usr/bin/env python
"""
Web Navigator — safe page reading, contact extraction, deep search.

- read_page:           HTML -> clean text (scripts/styles/nav/header/footer stripped)
- extract_contacts:    emails + social profile links from a page
- deep_search:         Serper.dev search (SERPER_API_KEY), graceful without key
"""
import os
import re
from html.parser import HTMLParser

import requests

HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                   "AppleWebKit/537.36 (KHTML, like Gecko) "
                   "Chrome/124.0 Safari/537.36"),
    "Accept-Language": "en-US,en;q=0.8",
}

MAX_TEXT_CHARS = 12000

_SKIP_TAGS = {"script", "style", "noscript", "header", "footer", "nav",
              "svg", "iframe", "template", "form"}
_SOCIAL_RE = re.compile(
    r'href=["\'](https?://(?:www\.)?'
    r'(?:github|linkedin|twitter|x|facebook|instagram|youtube|tiktok)\.com'
    r'/[^"\'#\s]+)',
    re.I,
)
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


class _PageTextParser(HTMLParser):
    """Extract <title> and visible body text, skipping scripts/nav/footer."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self._in_title = False
        self._in_body = False
        self._skip_depth = 0
        self.texts = []

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag == "title":
            self._in_title = True
        if tag in _SKIP_TAGS:
            self._skip_depth += 1
        elif tag == "body":
            self._in_body = True

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag == "title":
            self._in_title = False
        if tag in _SKIP_TAGS and self._skip_depth > 0:
            self._skip_depth -= 1
        elif tag == "body":
            self._in_body = False

    def handle_data(self, data):
        text = " ".join(data.split())
        if not text:
            return
        if self._in_title:
            self.title = (self.title + " " + text).strip()
        elif self._in_body and self._skip_depth == 0:
            self.texts.append(text)


def _fetch(url, timeout=20):
    return requests.get(url, headers=HEADERS, timeout=timeout)


def read_page(url, timeout=20):
    """Fetch a page and return clean text: TITLE / URL / body."""
    try:
        resp = _fetch(url, timeout=timeout)
    except Exception as e:
        return "❌ Page read nahi hua: %s" % e
    if getattr(resp, "status_code", 0) != 200:
        return "❌ Page read fail — HTTP %s: %s" % (
            getattr(resp, "status_code", "?"), url)

    parser = _PageTextParser()
    try:
        parser.feed(resp.text or "")
    except Exception as e:
        return "❌ Page parse fail: %s" % e

    seen = set()
    lines = []
    for t in parser.texts:
        if t in seen:
            continue
        seen.add(t)
        lines.append(t)
    body = "\n".join(lines)
    if len(body) > MAX_TEXT_CHARS:
        body = body[:MAX_TEXT_CHARS] + "\n…(truncated)"

    title = parser.title or "(no title)"
    return "TITLE: %s\nURL: %s\n\n%s" % (title, url, body)


def extract_contacts(url, timeout=20):
    """Return list of emails + social profile links found on the page."""
    try:
        resp = _fetch(url, timeout=timeout)
    except Exception:
        return []
    if getattr(resp, "status_code", 0) != 200:
        return []
    html = resp.text or ""
    contacts = []
    for email in sorted(set(_EMAIL_RE.findall(html))):
        contacts.append(email)
    for link in sorted(set(_SOCIAL_RE.findall(html))):
        contacts.append(link.rstrip("/"))
    return contacts


def deep_search_raw(query, max_results=8, timeout=25):
    """Raw organic results list — b2b_empire / deep_research adapters ke liye.

    SERPER_API_KEY na ho to khali list (callers graceful handle karte hain).
    Har item: {"title", "url", "snippet"}.
    """
    key = os.environ.get("SERPER_API_KEY", "").strip()
    if not key:
        return []
    payload = {"q": query, "num": max(1, min(20, int(max_results)))}
    try:
        resp = requests.post(
            "https://google.serper.dev/search",
            headers={"X-API-KEY": key, "Content-Type": "application/json"},
            json=payload,
            timeout=timeout,
        )
        organic = (resp.json() or {}).get("organic") or []
    except Exception:
        return []
    return [
        {"title": str(x.get("title") or ""),
         "url": str(x.get("link") or ""),
         "snippet": str(x.get("snippet") or "")}
        for x in organic if isinstance(x, dict)
    ]


def deep_search(query, num_results=8, timeout=25):
    """Serper.dev search. Returns formatted results or a clear error string."""
    key = os.environ.get("SERPER_API_KEY", "").strip()
    if not key:
        return ("❌ SERPER_API_KEY nahi mila — deep search ke liye key set karo "
                "(environment variable).")
    payload = {"q": query, "num": max(1, min(20, int(num_results)))}
    try:
        resp = requests.post(
            "https://google.serper.dev/search",
            headers={"X-API-KEY": key, "Content-Type": "application/json"},
            json=payload,
            timeout=timeout,
        )
        data = resp.json()
    except Exception as e:
        return "❌ Deep search fail: %s" % e

    organic = data.get("organic") or []
    if not organic:
        return "🔎 '%s' ke liye koi result nahi mila." % query

    lines = ["🔎 Deep search: %s" % query, ""]
    for i, item in enumerate(organic, 1):
        title = (item.get("title") or "").strip()
        snippet = (item.get("snippet") or "").strip()
        link = (item.get("link") or "").strip()
        lines.append("%d. %s" % (i, title))
        if snippet:
            lines.append("   %s" % snippet)
        if link:
            lines.append("   %s" % link)
        lines.append("")
    return "\n".join(lines).rstrip()


if __name__ == "__main__":
    print("read_page/ extract_contacts/ deep_search module ready.")
