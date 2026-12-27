"""
OKTIMAS CITATION CHECKER v1.0 — document links ka zinda/dead verify
====================================================================
Blueprint Batch F. Research reports / Markdown documents ke inline
citations (links) check karta hai:
- markdown `](url)` + bare http(s) links nikalta hai (dedupe + normalize)
- link LIVE hain? — HEAD (6s) fallback GET (8s), sirf headers, koi
  body download nahi — READ-ONLY, koi submit/upload nahi
- verdict: ok | moved | blocked(401/403) | missing(404/410) |
  error | timeout | unresolvable
- localhost/intranet/private host REJECT (SSRF-guard)
Pure helpers offline-testable: extract_links, _normalize, _safe_url,
classify_code. Max 8 links per run (speed guard).
Router: citation_check <file.md ya path>  |  check_text ho to text direct
"""
import os
import re

# --- silent-failure logging (project pattern) ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.silent")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(
        os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter(
        "%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _sf_log(file, lineno, exc):
    _sf_logger.warning("silent failure at %s:%s %s: %s",
                       file, lineno, type(exc).__name__, exc)


MAX_LINKS = 8
MAX_FILE = 400 * 1024
UA = {"User-Agent": "OKTIMAS-CiteCheck/1.0 (link rot verifier; contact: local user)"}

_MARKDOWN_LINK = re.compile(r"\]\(\s*(https?://[^)\s]+)\s*\)", re.I)
_BARE_URL = re.compile(r"(?<![(\[]\()https?://[^\s)>\]\"']+", re.I)
# markdown image/anchor dil - `![](u)` bhi link hi hai, theek hai
_TRAIL = ".,;:!)]}\"'"


def _normalize(url):
    """Trailing punctuation kaato (bewakoofi-friendly) + whitespace."""
    u = str(url or "").strip().strip("<>")
    while u and u[-1] in _TRAIL:
        u = u[:-1]
    return u.split("#", 1)[0] or u          # #fragment nikaal do (checker)


def _safe_url(url):
    """SSRF + scheme guard: http(s), public host. -> (safe, reason)"""
    u = str(url or "").strip().lower()
    if not u.startswith(("http://", "https://")):
        return False, "scheme-block"
    host = u.split("//", 1)[-1].split("/", 1)[0].split("@", 1)[-1]
    host = host.split(":")[0]
    if not host:
        return False, "no-host"
    if host in ("localhost",) or host.endswith(".local") \
            or host.endswith(".internal"):
        return False, "localhost"
    if re.fullmatch(r"127\.\d+\.\d+\.\d+|0\.0\.0\.0|::1", host):
        return False, "loopback"
    if re.fullmatch(r"10\.\d+\.\d+\.\d+|192\.168\.\d+\.\d+"
                    r"|169\.254\.\d+\.\d+|172\.(1[6-9]|2\d|3[01])\.\d+\.\d+",
                    host):
        return False, "private-range"
    return True, ""


def extract_links(text):
    """(markdown links + bare urls) -> dedupe, order-preserving list."""
    text = str(text or "")
    seen, out = set(), []
    for m in _MARKDOWN_LINK.findall(text) + _BARE_URL.findall(text):
        u = _normalize(m)
        if not u:
            continue
        key = u.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(u)
    return out


def classify_code(code):
    code = int(code or 0)
    if 200 <= code < 300:
        return "ok"
    if 300 <= code < 400:
        return "moved"
    if code in (401, 403, 429):
        return "blocked"
    if code in (404, 410):
        return "missing"
    if code >= 400:
        return "error"
    return "fail"


_VERDICT_ICON = {"ok": "✅", "moved": "🔁", "blocked": "⛔",
                 "missing": "❌", "error": "❌", "timeout": "⏳",
                 "fail": "❌", "unsafe": "🛑"}


def check_text(text, max_links=MAX_LINKS):
    """Website access (HEAD → GET) har link (readonly, max 8)."""
    links = extract_links(text)[:max(int(max_links), 1)]
    if not links:
        return "ℹ️ Koi citation/link nahi mila document mein"
    import requests
    ok = dead = 0
    records = []
    for u in links:
        good, why = _safe_url(u)
        if not good:
            records.append((u, "unsafe", why, 0))
            dead += 1
            continue
        verdict, code = "fail", 0
        try:
            rh = requests.head(u, headers=UA, timeout=6,
                               allow_redirects=True)
            verdict, code = classify_code(rh.status_code), rh.status_code
            if verdict in ("fail", "error"):
                raise ValueError("HEAD empty")
        except ValueError:
            pass
        except Exception as he:
            try:
                rg = requests.get(u, headers=UA, timeout=8, stream=True,
                                  allow_redirects=True)
                verdict, code = classify_code(rg.status_code), rg.status_code
                rg.close()
            except Exception as ge:
                _sf_log(__file__, 0, ge)
                if "timed out" in str(he).lower() or "timed out" in str(ge).lower():
                    verdict = "timeout"
                else:
                    verdict = "fail"
        if verdict in ("ok", "moved"):
            ok += 1
        else:
            dead += 1
        records.append((u, verdict, code, 0))
    lines = [f"🔎 CITATION CHECK — {len(links)} links | live {ok} | "
             f"dead/unreachable {dead}"]
    for u, verdict, code, _ in records:
        icon = _VERDICT_ICON.get(verdict, "❌")
        parts = u.split("//", 1)[-1]
        host = parts.split("/", 1)[0][:42]
        rest = "/".join(parts.split("/", 1)[1:])[:34]
        lines.append(f"  {icon} [{verdict}{f' {code}' if code else ''}] "
                     f"{host}" + (f"…{rest}" if rest else ""))
    lines.append("(Verified: HEAD 6s → GET 8s, sirf headers — Read-Only)")
    return "\n".join(lines)


def check_file(path, max_links=MAX_LINKS):
    p = str(path or "").strip().strip('"').strip("'")
    if not os.path.isabs(p) and not p:
        return "❌ File path do: 'citation_check reports/report.md'"
    if not os.path.exists(p):
        return f"❌ File nahi mili: {p}"
    try:
        with open(p, "r", encoding="utf-8", errors="ignore") as f:
            data = f.read(MAX_FILE)
    except Exception as e:
        return f"❌ File padh nahi saka: {str(e)[:70]}"
    r = check_text(data, max_links)
    return f"📄 {os.path.basename(p)}:\n{r}"


def command(text):
    t = str(text or "").strip()
    if not t or t.lower() in ("help", "citation help"):
        return ("🔎 CITATION CHECKER v1.0\n"
                "   citation_check <file.md>   — file ke links verify\n"
                "   (ya tool ko text direct do)\n"
                "   Max 8 links/run, HEAD→GET, readonly — kuch upload "
                "nahi hota")
    if os.path.exists(t):
        return check_file(t)
    if t.startswith("http"):
        return check_text(t, 1)
    return ("❌ File nahi mili: " + t[:80]
            .replace("\n", " ") + "\n   'citation_check help'")


if __name__ == "__main__":
    print(command("help"))
