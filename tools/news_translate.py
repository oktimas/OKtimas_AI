# File: tools/news_translate.py
"""OKTIMAS News Connectors (52/57/58) + Translation agent (53) — Tier 1.

RSS headline puller (stdlib-only, offline-parse, graceful when offline),
dedupe digest into daily_life.news_summarize, and a phrasebook translator
(deterministic EN<->Roman-Urdu core vocab + passthrough, no cloud).
"""
from __future__ import annotations

import html
import json
import re
import time
import urllib.request
import xml.etree.ElementTree as ET

from brain import memory_layer as ml

_NS = "news-translate"
_FEEDS = [
    "https://feeds.bbci.co.uk/news/technology/rss.xml",
    "https://www.dawn.com/feeds/home",
    "https://techcrunch.com/feed/",
]

_UROM_MAP = {  # tiny phrasebook (extend freely)
    "hello": "salam", "good morning": "salam bhai", "how are you": "kya haal hai",
    "thank you": "shukriya", "yes": "haan", "no": "nahi", "friend": "dost",
    "work": "kaam", "money": "paisa", "study": "parhai", "water": "pani",
    "food": "khana", "help": "madad", "later": "baad mein", "now": "abhi",
}
_EN_MAP = {v: k for k, v in _UROM_MAP.items()}


def rss_fetch(feed_url: str = "", timeout: int = 10, limit: int = 8) -> str:
    """Pull headlines (stdlib XML — no extra deps)."""
    url = feed_url or _FEEDS[0]
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "OKTIMAS/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = resp.read()
        root = ET.fromstring(data)
        items = []
        for item in root.iter("item"):
            title = html.unescape((item.findtext("title") or "").strip())
            link = (item.findtext("link") or "").strip()
            if title:
                items.append({"title": title[:110], "source": "rss",
                              "confidence": "high", "link": link})
            if len(items) >= limit:
                break
        if not items:
            return "📭 feed ne items nahi diye (format alag ho sakta)"
        # reuse daily_life digest for consistent formatting + memory
        from tools.daily_life import news_summarize
        out = news_summarize(items, max_items=limit)
        ml.mem_add(f"rss {url} → {len(items)} items", ns=_NS)
        return out
    except Exception as e:  # noqa: BLE001
        return f"🌐 offline/unreachable: {str(e)[:110]} — try again later"


def translate(text: str, direction: str = "auto") -> str:
    """Phrasebook translation EN<->Roman-Urdu (longest-match first)."""
    low = text.lower()
    pairs = sorted(_UROM_MAP.items(), key=lambda kv: -len(kv[0]))
    if direction == "en2ur":
        hits = [(k, v) for k, v in pairs if k in low]
    elif direction == "ur2en":
        hits = [(k, v) for k, v in sorted(_EN_MAP.items(),
                                          key=lambda kv: -len(kv[0])) if k in low]
    else:  # auto: english source if english words dominate
        en_words = len(re.findall(r"\b[a-z]{4,}\b", low))
        hits = [(k, v) for k, v in pairs if k in low] if en_words else \
            [(v, k) for k, v in pairs if v in low]
    if not hits:
        return (f"🈯 phrasebook: koi match nahi. Vocabulary "
                f"({len(_UROM_MAP)} phrases): {', '.join(list(_UROM_MAP)[:8])}...")
    out = text
    for src, dst in hits:
        out = re.sub(re.escape(src), dst, out, flags=re.I)
    ml.mem_add(f"translate {direction}: {text[:60]}", ns=_NS)
    return (f"🈯 TRANSLATION ({direction}):\n  in: {text}\n  out: {out}\n"
            f"  matched: {len(hits)} phrase(s) — word-by-word se behtar "
            f"phrase-level hai")


def translate_batch(texts: list[str], direction: str = "auto") -> list[str]:
    return [translate(t, direction).split("out:")[-1].strip().split("\n")[0]
            for t in texts]


def news_translate_command(text: str = "") -> str:
    t = (text or "").strip()
    if t.startswith("news"):
        m = re.fullmatch(r"news(?:\s+(https?://\S+))?", t)
        return rss_fetch(m.group(1) if m else "")
    if t.startswith("translate "):
        m = re.fullmatch(r"translate\s+(en2ur|ur2en|auto)\s+(.+)", t)
        if not m:
            return "Usage: news translate <en2ur|ur2en|auto> <text>"
        return translate(m.group(2), m.group(1))
    return ("📰 NEWS + TRANSLATE\n"
            " news [feed-url]            — RSS digest (BBC/TechCrunch/Dawn)\n"
            " translate <dir> <text>     — phrasebook EN↔Roman-Urdu")


__all__ = ["rss_fetch", "translate", "translate_batch",
           "news_translate_command"]
