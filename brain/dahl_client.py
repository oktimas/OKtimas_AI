"""DAHL inference client — OpenAI-compatible, stdlib only.

DAHL (https://inference.dahl.global/v1) serves chat completions only — there is
no embeddings endpoint ("Embeddings are not served yet"). So this client is used
for LLM-backed fact extraction and summarisation in the native layers (Zep),
while embeddings stay deterministic (signed-hash) and injectable.

Configuration (all optional, read from the process environment / .env):
  DAHL_API_KEY   (required to enable)
  DAHL_BASE_URL  (default https://inference.dahl.global/v1)
  DAHL_MODEL     (default deepseek-ai/DeepSeek-V4-Flash-0731)
  DAHL_MODELS    (comma separated failover chain, overrides the built-in one)

Model notes (live-verified against DAHL, 2026-11-30):
  * DeepSeek-V4-Flash-0731 — clean content, no visible chain-of-thought, ~1 s.
  * MiniMax-M2.7 — puts its whole `think` trace inside message.content and
    cannot be told to stop (enable_thinking / chat_template_kwargs / reasoning
    effort are all ignored). We strip it and sit it behind DeepSeek.
  * GLM-5.3-Flash — free tier is frequently 429 "model_concurrency".

Every call is best-effort: on missing key, HTTP error, timeout or parse failure
the client returns None / [] so callers fall back to their deterministic
implementations. Nothing is raised to the user.
"""

from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional, Tuple

VERSION = "1.1.0-oktimas-dahl"
_DEFAULT_BASE = "https://inference.dahl.global/v1"
_DEFAULT_MODEL = "deepseek-ai/DeepSeek-V4-Flash-0731"
# Reasoning models burn the whole budget inside  thinking…</think>, so they sit
# after the clean non-reasoning model. Order matters: the first clean win wins.
_FALLBACK_MODELS = (
    "deepseek-ai/DeepSeek-V4-Flash-0731",
    "MiniMaxAI/MiniMax-M2.7",
    "zai-org/GLM-5.3-Flash",
)
_TIMEOUT = 30.0
_RETRY_AFTER_CAP = 5.0


_ENV_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
_env_cache: Optional[Dict[str, str]] = None


def _dotenv() -> Dict[str, str]:
    """Minimal stdlib `.env` reader (no python-dotenv dependency).

    Native layers (Zep) construct this client directly, without key_manager
    having loaded the file first, so a missing process variable must not make
    the client silently "unavailable". The real environment always wins; the
    file only fills the gaps. Values are never logged.
    """
    global _env_cache
    if _env_cache is not None:
        return _env_cache
    data: Dict[str, str] = {}
    try:
        with open(_ENV_FILE, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, _, value = line.partition("=")
                key = key.strip()
                if key.startswith("export "):
                    key = key[len("export "):].strip()
                value = value.strip().strip('"').strip("'")
                if key:
                    data[key] = value
    except Exception:
        data = {}
    _env_cache = data
    return data


def _env(name: str, default: str = "") -> str:
    value = (os.environ.get(name) or "").strip()
    if not value:
        value = (_dotenv().get(name) or "").strip()
    return value or default


def api_key() -> str:
    return _env("DAHL_API_KEY")


def base_url() -> str:
    return _env("DAHL_BASE_URL", _DEFAULT_BASE).rstrip("/")


def model() -> str:
    return _env("DAHL_MODEL", _DEFAULT_MODEL)


def chain_for(primary: str) -> List[str]:
    """Failover chain starting at `primary`.

    DAHL_MODELS (comma separated) wins when set; otherwise the built-in chain
    is used. The primary is never duplicated.
    """
    raw = _env("DAHL_MODELS")
    base = [m.strip() for m in raw.split(",") if m.strip()] if raw else list(_FALLBACK_MODELS)
    primary = (primary or _DEFAULT_MODEL).strip()
    return [primary] + [m for m in base if m != primary]


def models() -> List[str]:
    """Default chain (configured model first, then failovers)."""
    return chain_for(model())


def available() -> bool:
    return bool(api_key())


# ---------------------------------------------------------------------------
# Reasoning cleanup
# ---------------------------------------------------------------------------
_THINK_BLOCK = re.compile(r"(?is)<\s*think\s*>.*?<\s*/\s*think\s*>")
_THINK_OPEN = ("<" + "think>", "<" + "thinking>")
_THINK_CLOSE = ("<" + "/think>", "<" + "/thinking>")


def strip_reasoning(text: str) -> str:
    """Drop chain-of-thought from message content.

    Some DAHL models (MiniMax M2.7) return their raw reasoning trace inside
    `message.content` rather than `reasoning_content`. Callers want the answer,
    not the musing — and a truncated trace must never be returned as an answer.
    """
    if not text:
        return ""
    out = _THINK_BLOCK.sub("", text)
    low = out.lower()
    for tag in _THINK_OPEN:
        idx = low.find(tag)
        if idx >= 0:
            # Unclosed block = the model ran out of budget mid-thought:
            # everything from here on is reasoning, not an answer.
            out = out[:idx]
            break
    for tag in _THINK_CLOSE:
        out = out.replace(tag, "")
        out = out.replace(tag.upper(), "")
    return out.strip()


class DahlClient:
    """Thin OpenAI-compatible chat client. No third-party deps."""

    def __init__(self, key: Optional[str] = None, base: Optional[str] = None,
                 mdl: Optional[str] = None, timeout: float = _TIMEOUT):
        self.key = (key if key is not None else api_key()).strip()
        self.base = (base if base is not None else base_url()).rstrip("/")
        self.model = mdl if mdl is not None else model()
        self.timeout = float(timeout)
        self.last_model = ""
        self.last_status = 0
        self.last_error = ""

    # ------------------------------------------------------------------
    # transport
    # ------------------------------------------------------------------
    def _post(self, payload: Dict[str, Any]) -> Tuple[int, str]:
        req = urllib.request.Request(
            self.base + "/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": "Bearer " + self.key,
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                status = getattr(resp, "status", None)
                if not isinstance(status, int):
                    status = getattr(resp, "code", None)
                if not isinstance(status, int):
                    status = 200
                return status, resp.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            try:
                body = exc.read().decode("utf-8", "replace")
            except Exception:
                body = ""
            return int(exc.code or 0), body
        except Exception as exc:  # timeout, DNS, TLS …
            self.last_error = "%s: %s" % (type(exc).__name__, exc)
            return 0, ""

    def _once(self, messages: List[Dict[str, str]], temperature: float,
              max_tokens: int, name: str, json_mode: bool) -> Optional[str]:
        payload: Dict[str, Any] = {
            "model": name,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}

        status, body = self._post(payload)
        # 429 = model at concurrency capacity; one short retry fixes most of them.
        if status == 429:
            wait = 1.2
            try:
                data = json.loads(body)
                msg = json.dumps(data)
            except Exception:
                msg = body or ""
            m = re.search(r"[Rr]etry[- ]after\"?\s*:?\s*(\d+(?:\.\d+)?)", msg)
            if m:
                wait = min(_RETRY_AFTER_CAP, float(m.group(1)))
            time.sleep(wait)
            status, body = self._post(payload)

        self.last_status = status
        if status != 200:
            self.last_error = "HTTP %s %s" % (status, (body or "")[:180])
            return None

        try:
            data = json.loads(body)
            choice = data["choices"][0]
            msg_obj = choice.get("message") or {}
            content = msg_obj.get("content") or ""
            # Prefer separated reasoning field when the server provides one.
            if not content and msg_obj.get("reasoning_content"):
                content = ""
            finish = choice.get("finish_reason")
        except (KeyError, IndexError, TypeError, ValueError):
            self.last_error = "unparseable response"
            return None

        answer = strip_reasoning(content)

        # Budget spent entirely on reasoning → give it one bigger chance.
        if not answer and finish == "length" and max_tokens < 4096:
            retry_tokens = min(4096, max_tokens * 4)
            payload["max_tokens"] = retry_tokens
            status, body = self._post(payload)
            self.last_status = status
            if status != 200:
                self.last_error = "HTTP %s (retry) %s" % (status, (body or "")[:180])
                return None
            try:
                data = json.loads(body)
                choice = data["choices"][0]
                content = (choice.get("message") or {}).get("content") or ""
            except (KeyError, IndexError, TypeError, ValueError):
                self.last_error = "unparseable response (retry)"
                return None
            answer = strip_reasoning(content)

        if not answer:
            self.last_error = "empty content after reasoning strip"
            return None
        return answer

    # ------------------------------------------------------------------
    # public
    # ------------------------------------------------------------------
    def chat(self, messages: List[Dict[str, str]], *,
             temperature: float = 0.2, max_tokens: int = 512,
             model: Optional[str] = None, json_mode: bool = False) -> Optional[str]:
        """Single completion. Tries the model chain in order, returns text/None."""
        if not self.key:
            return None
        chain = [model] if model else chain_for(self.model)
        for name in chain:
            out = self._once(messages, temperature, max_tokens, name, json_mode)
            if out:
                self.last_model = name
                return out
        return None

    # ------------------------------------------------------------------
    # Higher-level helpers used by the native layers
    # ------------------------------------------------------------------
    def extract_facts(self, text: str, speaker: str = "user") -> List[Dict[str, str]]:
        """Return a list of {subject, predicate, object} facts, or [] on failure."""
        if not self.key or not (text or "").strip():
            return []
        system = ("You extract factual triples from a single message. "
                  "Reply ONLY with a JSON array of objects with keys "
                  '"subject", "predicate", "object". Use lowercase snake_case '
                  "predicates (e.g. works_at, lives_in, likes, has, owns). "
                  "Resolve pronouns to the speaker's name when possible. "
                  "If no facts, reply []. No prose, no markdown.")
        user = "Speaker: %s\nMessage: %s" % (speaker, text)
        out = self.chat([{"role": "system", "content": system},
                         {"role": "user", "content": user}],
                        temperature=0.0, max_tokens=600)
        if not out:
            return []
        # tolerant parse: strip code fences
        s = out.strip()
        if s.startswith("```"):
            s = s.strip("`")
            if s.lower().startswith("json"):
                s = s[4:]
            s = s.strip()
        try:
            arr = json.loads(s)
        except json.JSONDecodeError:
            # try to find a bracketed array
            i, j = s.find("["), s.rfind("]")
            if i < 0 or j < i:
                return []
            try:
                arr = json.loads(s[i:j + 1])
            except json.JSONDecodeError:
                return []
        if not isinstance(arr, list):
            return []
        facts: List[Dict[str, str]] = []
        for item in arr:
            if not isinstance(item, dict):
                continue
            subj = str(item.get("subject") or "").strip()
            pred = str(item.get("predicate") or "").strip()
            obj = str(item.get("object") or "").strip()
            if subj and pred and obj:
                facts.append({"subject": subj, "predicate": pred, "object": obj})
        return facts

    def summarize(self, messages: List[Dict[str, Any]]) -> Optional[str]:
        if not self.key or not messages:
            return None
        transcript = "\n".join(
            "- %s: %s" % (m.get("role", "user"), m.get("content", ""))
            for m in messages[-40:]
        )
        system = ("Summarise the conversation in 3-5 short sentences. "
                  "Focus on facts, preferences and decisions. No filler.")
        out = self.chat([{"role": "system", "content": system},
                         {"role": "user", "content": transcript}],
                        temperature=0.3, max_tokens=400)
        return out if out else None


def default_client() -> DahlClient:
    return DahlClient()


def llm_extractor(text: str, speaker: str = "user") -> List[Dict[str, str]]:
    """Module-level convenience used as Zep's injectable extractor."""
    return default_client().extract_facts(text, speaker)


def tool_dahl(op: str = "check", text: str = "", model: str = "") -> str:
    o = (op or "check").strip().casefold()
    if o in ("check", "status"):
        return check_view()
    if o == "chat":
        if not available():
            return "❌ dahl: DAHL_API_KEY not set"
        if not (text or "").strip():
            return "❌ dahl: text required"
        client = default_client()
        reply = client.chat(
            [{"role": "user", "content": text}], model=model or None)
        if reply is None:
            return "❌ dahl: request failed — %s" % (client.last_error or "no response")
        return "✅ [%s] %s" % (client.last_model or client.model, reply)
    if o == "models":
        try:
            with urllib.request.urlopen(base_url().rstrip("/") + "/models", timeout=15) as r:
                data = json.loads(r.read())
            ids = [m.get("id") for m in data.get("data", []) if isinstance(m, dict)]
            return "🧠 DAHL MODELS: " + ", ".join(str(i) for i in ids[:20])
        except Exception as exc:
            return "❌ dahl models: %s" % str(exc)[:120]
    return "❌ dahl: unknown op '%s' (check|chat|models)" % o


def handle_dahl_command(text: str, raw: str = ""):
    t = (text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0].casefold() not in ("dahl", "dahl_client"):
        return None
    op = parts[1].casefold() if len(parts) > 1 else "check"
    rest = parts[2].strip() if len(parts) > 2 else ""
    return tool_dahl(op, rest)


def check_view() -> str:
    return ("🧠 DAHL CLIENT %s\n   available=%s base=%s\n   chain=%s\n"
            "   note: chat completions only; embeddings are NOT served by DAHL."
            % (VERSION, available(), base_url(), " → ".join(models())))
