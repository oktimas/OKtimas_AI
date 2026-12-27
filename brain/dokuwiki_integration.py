"""DokuWiki — wiki markup converter, native OKTIMAS integration (repo #194).

Upstream: https://github.com/splitbrain/dokuwiki
License: **GPL-2.0** (verified via GitHub API 2026-12-10). No upstream code is
copied; this module is an independent converter for DokuWiki's public markup
subset (headers, emphasis, lists, links, code blocks).

Ops (offline, deterministic)
    to_html(text)        DokuWiki markup -> HTML (escaped, bounded)
    plain_text(text)     markup -> readable plain text
    info()

Safety
    * Fully offline; no PHP/wiki server needed.
    * Input caps (500 KB); errors -> {"ok": False}.
"""

from __future__ import annotations

import html
import re
from typing import Any, Dict, List

REPO = "https://github.com/splitbrain/dokuwiki"
LICENSE = "GPL-2.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == GPL-2.0 (2026-12-10); code not copied"
MAX_TEXT = 500_000


def _text(value: Any, limit: int = MAX_TEXT) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s[:limit]


def _inline(line: str) -> str:
    """Convert inline DokuWiki markup to escaped HTML."""
    out = html.escape(line, quote=False)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"//(.+?)//", r"<em>\1</em>", out)
    out = re.sub(r"__(.+?)__", r"<u>\1</u>", out)
    out = re.sub(r"''(.+?)''", r"<code>\1</code>", out)

    def link(match: "re.Match[str]") -> str:
        target = match.group(1).strip()
        label = (match.group(2) or target).strip()
        if target.startswith(("http://", "https://")):
            return f'<a href="{html.escape(target, quote=True)}">{label}</a>'
        return f'<a href="#{html.escape(target, quote=True)}">{label}</a>'

    out = re.sub(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]", link, out)
    out = re.sub(r"\\\\\s*$", "<br/>", out)
    return out


def to_html(payload: str) -> Dict[str, Any]:
    """Convert DokuWiki markup to HTML (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    if len(payload) > MAX_TEXT:
        return {"ok": False, "error": f"payload too large (> {MAX_TEXT} bytes)"}
    lines = _text(payload).replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out: List[str] = []
    in_code = False
    in_list: str = ""
    for raw in lines:
        line = raw.rstrip()
        if line.strip().lower() == "<code>":
            in_code = True
            out.append("<pre><code>")
            continue
        if line.strip().lower() == "</code>":
            in_code = False
            out.append("</code></pre>")
            continue
        if in_code:
            out.append(html.escape(raw, quote=False))
            continue
        header = re.match(r"^\s*(={2,6})\s*(.+?)\s*\1\s*$", line)
        if header:
            level = max(1, 7 - len(header.group(1)))
            if in_list:
                out.append(f"</{in_list}>")
                in_list = ""
            out.append(f"<h{level}>{_inline(header.group(2))}</h{level}>")
            continue
        bullet = re.match(r"^(\s*)[*-]\s+(.*)$", line)
        if bullet:
            kind = "ul" if line[bullet.end(1)] == "*" else "ol"
            if in_list != kind:
                if in_list:
                    out.append(f"</{in_list}>")
                out.append(f"<{kind}>")
                in_list = kind
            out.append(f"<li>{_inline(bullet.group(2))}</li>")
            continue
        if in_list:
            out.append(f"</{in_list}>")
            in_list = ""
        if not line.strip():
            out.append("")
        else:
            out.append(f"<p>{_inline(line)}</p>")
    if in_list:
        out.append(f"</{in_list}>")
    if in_code:
        out.append("</code></pre>")
    return {"ok": True, "html": "\n".join(out)}


def plain_text(payload: str) -> Dict[str, Any]:
    """Strip DokuWiki markup to readable plain text (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    text = _text(payload)
    text = re.sub(r"<code>|</code>", "", text, flags=re.I)
    text = re.sub(r"={2,6}\s*(.+?)\s*={2,6}", r"\1", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"//(.+?)//", r"\1", text)
    text = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", r"\1", text)
    text = re.sub(r"^\s*[*-]\s+", "- ", text, flags=re.M)
    return {"ok": True, "text": text.strip()}


def info() -> Dict[str, Any]:
    return {
        "number": 194,
        "name": "DokuWiki",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["to_html", "plain_text", "info"],
        "native_tools": ["doku_html", "doku_text", "doku_info"],
        "note": "independent markup converter; GPL-2.0 code not copied",
    }


def tool_html(payload: str) -> Dict[str, Any]:
    return to_html(payload)


def tool_text(payload: str) -> Dict[str, Any]:
    return plain_text(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "to_html", "plain_text", "info",
           "tool_html", "tool_text", "tool_info"]
