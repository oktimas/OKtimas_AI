"""Live adapters — real HTTP actions, hard-gated, secret-safe.

Keys aate hi ye adapters chalenge. Rules:
  * default DRY-RUN — no network unless confirm=yes AND OKTIMAS_LIVE_ACTION=1
  * credentials: env first, then optional local vault file (~/.oktimas/vault.json)
  * never write a secret to code/state/logs; audit masks to first 4 chars
  * every live call is recorded (method, URL, status) in append-only audit

Supported: github, anthropic, stripe, alpaca (paper), telegram, slack.
"""
from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, Optional

VERSION = "1.0.0-oktimas-port"
_DATA_DIR = Path(__file__).resolve().parent / "data"
_AUDIT = _DATA_DIR / "live_adapters_audit.jsonl"
_VAULT = Path.home() / ".oktimas" / "vault.json"

ENDPOINTS = {
    "github": "https://api.github.com",
    "anthropic": "https://api.anthropic.com/v1",
    "stripe": "https://api.stripe.com/v1",
    "alpaca": "https://paper-api.alpaca.markets/v2",
    "telegram": "https://api.telegram.org",
    "slack": "https://slack.com/api",
}
ENV_KEYS = {
    "github": "GITHUB_TOKEN", "anthropic": "ANTHROPIC_API_KEY",
    "stripe": "STRIPE_API_KEY", "alpaca": "ALPACA_API_KEY",
    "telegram": "TELEGRAM_BOT_TOKEN", "slack": "SLACK_BOT_TOKEN",
}

_USAGE = ("live: check | services | key <service> | probe <service> | "
          "github_issue <owner/repo> <title> [body] | anthropic_chat <prompt> | "
          "stripe_payment <amount> <currency> | alpaca_order <symbol> <qty> | "
          "telegram_send <chat_id> <text> | slack_post <channel> <text> | "
          "audit [n]")


def audit(row: Dict[str, Any]) -> None:
    try:
        _AUDIT.parent.mkdir(parents=True, exist_ok=True)
        row.setdefault("ts", time.time())
        with _AUDIT.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
    except Exception:
        pass


def mask(v: str) -> str:
    return (v[:4] + "…") if v and len(v) > 4 else ("…" if v else "")


def get_key(service: str) -> Optional[str]:
    """Env first, then optional vault.json. Never logs the value."""
    s = str(service or "").casefold()
    env = ENV_KEYS.get(s)
    val = os.environ.get(env or "", "")
    if val:
        return val
    if _VAULT.exists():
        try:
            data = json.loads(_VAULT.read_text(encoding="utf-8"))
            val = str(data.get(env or s, ""))
            return val or None
        except Exception:
            return None
    return None


def gate(confirm: str) -> bool:
    return (os.environ.get("OKTIMAS_LIVE_ACTION") == "1" and
            str(confirm).casefold() == "yes")


def http(method: str, url: str, key: Optional[str] = None,
         body: Optional[Dict[str, Any]] = None,
         headers: Optional[Dict[str, str]] = None,
         confirm: str = "") -> Dict[str, Any]:
    """Single HTTP primitive. DRY-RUN by default."""
    if not gate(confirm):
        return {"ok": False, "dry_run": True, "method": method, "url": url,
                "body": body, "hint": "confirm=yes + OKTIMAS_LIVE_ACTION=1"}
    h = {"User-Agent": "OKTIMAS/1.0", "Content-Type": "application/json"}
    if key:
        h["Authorization"] = "Bearer " + key
    if headers:
        h.update(headers)
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            payload = resp.read().decode("utf-8", errors="ignore")[:20000]
            result = {"ok": True, "status": resp.status, "response": payload}
    except urllib.error.HTTPError as exc:
        result = {"ok": False, "status": exc.code,
                  "error": exc.read().decode("utf-8", errors="ignore")[:500]}
    except Exception as exc:
        result = {"ok": False, "error": type(exc).__name__ + ": " + str(exc)[:200]}
    safe_url = re.sub(r"/bot[^/]+/", "/bot***/", url)  # telegram token redaction
    audit({"op": "http", "method": method, "url": safe_url,
           "status": result.get("status"), "key": mask(key or "")})
    return result


# ── concrete adapters ───────────────────────────────────────────────────────
def github_issue(repo: str, title: str, body: str = "",
                 confirm: str = "") -> Dict[str, Any]:
    key = get_key("github")
    if not key:
        return {"ok": False, "error": "GITHUB_TOKEN/vault key missing"}
    if "/" not in repo:
        return {"ok": False, "error": "repo must be owner/name"}
    return http("POST", ENDPOINTS["github"] + "/repos/" + repo + "/issues",
                key, {"title": title, "body": body}, confirm=confirm)


def github_probe(confirm: str = "") -> Dict[str, Any]:
    key = get_key("github")
    if not key:
        return {"ok": False, "error": "key missing"}
    return http("GET", ENDPOINTS["github"] + "/user", key,
                confirm=confirm)


def anthropic_chat(prompt: str, model: str = "claude-3-5-sonnet-latest",
                   confirm: str = "") -> Dict[str, Any]:
    key = get_key("anthropic")
    if not key:
        return {"ok": False, "error": "ANTHROPIC_API_KEY/vault key missing"}
    return http("POST", ENDPOINTS["anthropic"] + "/messages", key,
                {"model": model, "max_tokens": 1024,
                 "messages": [{"role": "user", "content": prompt}]},
                headers={"x-api-key": key, "anthropic-version": "2023-06-01"},
                confirm=confirm)


def stripe_payment(amount: int, currency: str = "usd",
                   confirm: str = "") -> Dict[str, Any]:
    key = get_key("stripe")
    if not key:
        return {"ok": False, "error": "STRIPE_API_KEY/vault key missing"}
    if amount <= 0:
        return {"ok": False, "error": "amount must be positive"}
    return http("POST", ENDPOINTS["stripe"] + "/payment_intents", key,
                {"amount": int(amount), "currency": currency},
                confirm=confirm)


def alpaca_order(symbol: str, qty: int, side: str = "buy",
                 confirm: str = "") -> Dict[str, Any]:
    key = get_key("alpaca")
    if not key:
        return {"ok": False, "error": "ALPACA_API_KEY/vault key missing"}
    return http("POST", ENDPOINTS["alpaca"] + "/orders", key,
                {"symbol": symbol.upper(), "qty": int(qty), "side": side,
                 "type": "market", "time_in_force": "day"}, confirm=confirm)


def telegram_send(chat_id: str, text: str, confirm: str = "") -> Dict[str, Any]:
    key = get_key("telegram")
    if not key:
        return {"ok": False, "error": "TELEGRAM_BOT_TOKEN/vault key missing"}
    return http("POST", ENDPOINTS["telegram"] + "/bot" + key +
                "/sendMessage", None,
                {"chat_id": chat_id, "text": text}, confirm=confirm)


def slack_post(channel: str, text: str, confirm: str = "") -> Dict[str, Any]:
    key = get_key("slack")
    if not key:
        return {"ok": False, "error": "SLACK_BOT_TOKEN/vault key missing"}
    return http("POST", ENDPOINTS["slack"] + "/chat.postMessage", key,
                {"channel": channel, "text": text}, confirm=confirm)


def probe(service: str) -> Dict[str, Any]:
    s = str(service or "").casefold()
    key = get_key(s)
    return {"ok": bool(key), "service": s, "key": mask(key or ""),
            "mode": "READY" if key else "NO KEY",
            "endpoint": ENDPOINTS.get(s, "")}


def key_status(service: str = "") -> Dict[str, Any]:
    if service:
        return probe(service)
    return {k: {"key": bool(get_key(k)), "masked": mask(get_key(k) or ""),
                "endpoint": ENDPOINTS[k]} for k in ENDPOINTS}


def stats() -> Dict[str, Any]:
    return {"version": VERSION, "services": len(ENDPOINTS),
            "keys_ready": sum(1 for k in ENDPOINTS if get_key(k)),
            "vault_exists": _VAULT.exists(), "mode": "GATED LIVE"}


def check_view() -> str:
    g = stats()
    return ("🧠 LIVE ADAPTERS " + VERSION + "\n"
            "   services=%s keys_ready=%s vault=%s mode=%s\n   %s" %
            (g["services"], g["keys_ready"], g["vault_exists"],
             g["mode"], _USAGE))


def tool_live(op: str = "check", text: str = "", payload: str = "",
              confirm: str = "") -> str:
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return check_view()
        if o == "stats":
            return json.dumps(stats(), indent=2, ensure_ascii=False)
        if o == "services":
            return json.dumps(ENDPOINTS, indent=2, ensure_ascii=False)
        if o == "key":
            return json.dumps(key_status(text), indent=2, ensure_ascii=False)
        if o == "probe":
            return "✅ " + json.dumps(probe(text), ensure_ascii=False)
        if o == "github_issue":
            parts = text.split(maxsplit=1)
            return "✅ " + json.dumps(github_issue(
                parts[0] if parts else "", parts[1] if len(parts) > 1 else "",
                payload, confirm), ensure_ascii=False)
        if o == "github_probe":
            return "✅ " + json.dumps(github_probe(confirm), ensure_ascii=False)
        if o == "anthropic_chat":
            return "✅ " + json.dumps(anthropic_chat(text, confirm=confirm),
                                      ensure_ascii=False)
        if o == "stripe_payment":
            parts = text.split()
            return "✅ " + json.dumps(stripe_payment(
                int(parts[0]) if parts and parts[0].isdigit() else 0,
                parts[1] if len(parts) > 1 else "usd", confirm), ensure_ascii=False)
        if o == "alpaca_order":
            parts = text.split()
            return "✅ " + json.dumps(alpaca_order(
                parts[0] if parts else "", int(parts[1]) if len(parts) > 1 and
                parts[1].isdigit() else 1,
                parts[2] if len(parts) > 2 else "buy", confirm), ensure_ascii=False)
        if o == "telegram_send":
            parts = text.split(maxsplit=1)
            return "✅ " + json.dumps(telegram_send(
                parts[0] if parts else "",
                parts[1] if len(parts) > 1 else "", confirm), ensure_ascii=False)
        if o == "slack_post":
            parts = text.split(maxsplit=1)
            return "✅ " + json.dumps(slack_post(
                parts[0] if parts else "",
                parts[1] if len(parts) > 1 else "", confirm), ensure_ascii=False)
        if o == "audit":
            rows = _AUDIT.read_text(encoding="utf-8").splitlines()[
                -max(1, min(int(text or 20), 100)):] if _AUDIT.exists() else []
            return "\n".join(rows) if rows else "🧠 audit: khaali"
        return "❌ " + _USAGE
    except Exception as exc:
        return "❌ live %s: %s: %s" % (o, type(exc).__name__, str(exc)[:150])


def handle_live_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=4)
    if not parts or parts[0].casefold() != "live":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""
    extra = parts[3].strip() if len(parts) > 3 else ""
    more = parts[4].strip() if len(parts) > 4 else ""
    confirm = os.environ.get("OKTIMAS_CONFIRM", "")
    if sub in ("", "check", "status"):
        return check_view()
    if sub == "stats":
        return tool_live("stats")
    if sub == "services":
        return tool_live("services")
    if sub == "key":
        return tool_live("key", text=rest)
    if sub == "probe":
        return tool_live("probe", text=rest)
    if sub == "github_issue":
        return tool_live("github_issue", text=rest + (" " + extra if extra else ""),
                         payload=more, confirm=confirm)
    if sub == "github_probe":
        return tool_live("github_probe", confirm=confirm)
    if sub == "anthropic_chat":
        return tool_live("anthropic_chat", text=rest, confirm=confirm)
    if sub == "stripe_payment":
        return tool_live("stripe_payment", text=rest, confirm=confirm)
    if sub == "alpaca_order":
        return tool_live("alpaca_order", text=rest, confirm=confirm)
    if sub == "telegram_send":
        return tool_live("telegram_send", text=rest + (" " + extra if extra else ""),
                         confirm=confirm)
    if sub == "slack_post":
        return tool_live("slack_post", text=rest + (" " + extra if extra else ""),
                         confirm=confirm)
    if sub == "audit":
        return tool_live("audit", text=rest or "20")
    return "❌ " + _USAGE
