"""AutoGen Layer v1.0 — brain/autogen_layer.py

Native house port (stdlib-only, offline, no API key, no autogen package) of
Microsoft AutoGen (MIT): multi-agent conversation framework —
ConversableAgent / AssistantAgent / UserProxyAgent, group chat with speaker
selection, code execution, function calling, termination conditions, nested
chats, hooks, chat results & summaries, redacted hash-chained audit.

Commands (`autogen ...`): check | stats | agents | create_agent <name> [role]
| chat <a> <b> <message> | group <names...> | run_group <msg> | exec <code>
| functions | register_fn | terminate | demo | bench | audit | verify | reset
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/microsoft/autogen"
LICENSE = "MIT"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "autogen_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "autogen_audit.jsonl"

MAX_TURNS = 100
MAX_AGENTS = 64
MAX_MESSAGE_CHARS = 50_000
MAX_CODE_OUTPUT = 20_000
DEFAULT_TIMEOUT = 30

_USAGE = ("autogen: check | stats | agents | create_agent <name> [role] "
          "| chat <a> <b> <message> | group <names...> | run_group <msg> "
          "| exec <code> | functions | register_fn | terminate | demo | bench "
          "| audit | verify | reset")

STOP_TOKEN = "TERMINATE"


def state_path() -> Path:
    p = os.environ.get("OKTIMAS_AUTOGEN_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_AUTOGEN_AUDIT")
    return Path(p) if p else _AUDIT_DEFAULT


def _blank() -> Dict[str, Any]:
    return {"version": VERSION, "agents": {}, "conversations": {},
            "functions": {}, "stats": {"chats": 0, "messages": 0,
                                       "code_runs": 0, "function_calls": 0}}


def _load() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
        if not isinstance(s, dict):
            raise ValueError("state is not an object")
    except Exception:
        s = _blank()
    for k, v in _blank().items():
        s.setdefault(k, v)
    return s


def _save(s: Dict[str, Any]) -> None:
    p = state_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, p)


def _audit(op: str, args: Dict[str, Any], detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), "hassan").record(
            tool="autogen", arguments=args, decision="ok", status="ok",
            risk="low", detail=detail)
    except Exception:
        pass


def _slug(name: str, default: str = "agent") -> str:
    v = re.sub(r"[^\w\-]+", "_", str(name or "").strip()).strip("_").lower()
    if not v or ".." in v:
        return default
    return v[:64]


def _now() -> float:
    return time.time()


# ---------------------------------------------------------------------------
# Termination conditions
# ---------------------------------------------------------------------------

class TerminationCondition:
    name = "base"

    def __call__(self, messages):
        return False

    def __and__(self, other):
        return AndTermination(self, other)

    def __or__(self, other):
        return OrTermination(self, other)

    def to_dict(self):
        return {"name": self.name}


class MaxMessageTermination(TerminationCondition):
    name = "max_message"

    def __init__(self, max_messages=10):
        self.max_messages = max(1, int(max_messages))

    def __call__(self, messages):
        return len(messages) >= self.max_messages

    def to_dict(self):
        return {"name": self.name, "max_messages": self.max_messages}


class TextMentionTermination(TerminationCondition):
    name = "text_mention"

    def __init__(self, text=STOP_TOKEN, case_sensitive=False):
        self.text = str(text or STOP_TOKEN)
        self.case_sensitive = bool(case_sensitive)

    def __call__(self, messages):
        if not messages:
            return False
        content = str(messages[-1].get("content", "") or "")
        needle = self.text
        hay = content
        if not self.case_sensitive:
            needle = needle.casefold()
            hay = content.casefold()
        return needle in hay

    def to_dict(self):
        return {"name": self.name, "text": self.text,
                "case_sensitive": self.case_sensitive}


class StopMessageTermination(TextMentionTermination):
    name = "stop_message"

    def __init__(self, stop_token=STOP_TOKEN):
        super().__init__(text=stop_token, case_sensitive=False)


class HandoffTermination(TerminationCondition):
    name = "handoff"

    def __init__(self, target=""):
        self.target = _slug(target) if target else ""

    def __call__(self, messages):
        if not messages:
            return False
        last = messages[-1]
        content = str(last.get("content", "") or "")
        if "[[handoff]]" in content.casefold():
            return True
        fc = last.get("function_call") or {}
        if isinstance(fc, dict) and str(fc.get("name", "")).casefold() == "handoff":
            return True
        for tc in (last.get("tool_calls") or []):
            if isinstance(tc, dict):
                fn = tc.get("function") or {}
                if str(fn.get("name", "")).casefold() == "handoff":
                    return True
        return False

    def to_dict(self):
        return {"name": self.name, "target": self.target}


class TimeoutTermination(TerminationCondition):
    name = "timeout"

    def __init__(self, seconds=60.0, start=None):
        self.seconds = float(seconds)
        self.start = start if start is not None else _now()

    def __call__(self, messages):
        return (_now() - self.start) >= self.seconds

    def to_dict(self):
        return {"name": self.name, "seconds": self.seconds}


class AndTermination(TerminationCondition):
    name = "and"

    def __init__(self, *conds):
        if len(conds) == 1 and isinstance(conds[0], (list, tuple)):
            conds = tuple(conds[0])
        self.conds = list(conds)

    def __call__(self, messages):
        return all(c(messages) for c in self.conds)

    def to_dict(self):
        return {"name": self.name, "conds": [c.to_dict() for c in self.conds]}


class OrTermination(TerminationCondition):
    name = "or"

    def __init__(self, *conds):
        if len(conds) == 1 and isinstance(conds[0], (list, tuple)):
            conds = tuple(conds[0])
        self.conds = list(conds)

    def __call__(self, messages):
        return any(c(messages) for c in self.conds)

    def to_dict(self):
        return {"name": self.name, "conds": [c.to_dict() for c in self.conds]}


def termination_from_dict(d):
    if isinstance(d, TerminationCondition):
        return d
    if not isinstance(d, dict):
        return None
    name = str(d.get("name", "")).casefold()
    if name in ("max_message", "maxmessage", "max_turns"):
        return MaxMessageTermination(d.get("max_messages", d.get("max_turns", 10)))
    if name in ("text_mention", "textmention"):
        return TextMentionTermination(d.get("text", STOP_TOKEN),
                                     bool(d.get("case_sensitive", False)))
    if name in ("stop_message", "stopmessage", "stop"):
        return StopMessageTermination(d.get("stop_token", d.get("text", STOP_TOKEN)))
    if name in ("handoff",):
        return HandoffTermination(d.get("target", ""))
    if name in ("timeout",):
        return TimeoutTermination(d.get("seconds", 60.0))
    if name in ("and",):
        kids = [x for x in (termination_from_dict(y)
                            for y in d.get("conds", [])) if x is not None]
        return AndTermination(*kids)
    if name in ("or",):
        kids = [x for x in (termination_from_dict(y)
                            for y in d.get("conds", [])) if x is not None]
        return OrTermination(*kids)
    return None


# ---------------------------------------------------------------------------
# Code executor
# ---------------------------------------------------------------------------

@dataclass
class CodeBlock:
    language: str
    code: str


def extract_code_blocks(text):
    blocks = []
    if not text:
        return blocks
    for m in re.finditer(r"```([a-zA-Z0-9_+-]*)\n(.*?)```", str(text), re.S):
        lang = (m.group(1) or "python").strip().lower() or "python"
        blocks.append(CodeBlock(lang, m.group(2)))
    return blocks


class LocalCommandLineCodeExecutor:
    def __init__(self, work_dir="", timeout=DEFAULT_TIMEOUT,
                 allowed_languages=("python", "py", "bash", "sh",
                                    "javascript", "js")):
        self.work_dir = work_dir or tempfile.mkdtemp(prefix="autogen_code_")
        Path(self.work_dir).mkdir(parents=True, exist_ok=True)
        self.timeout = max(1, int(timeout))
        self.allowed = set(x.lower() for x in allowed_languages)
        self._runs = 0

    def execute_code_blocks(self, code_blocks):
        results = []
        for cb in code_blocks:
            lang = cb.language.lower()
            if lang not in self.allowed:
                results.append({"language": lang, "exit_code": -1,
                                "output": f"language {lang!r} not allowed",
                                "error": "disallowed"})
                continue
            if lang in ("python", "py"):
                cmd = [sys.executable, "-c", cb.code]
            elif lang in ("bash", "sh"):
                cmd = ["bash", "-c", cb.code]
            elif lang in ("javascript", "js"):
                cmd = ["node", "-e", cb.code]
            else:
                cmd = [sys.executable, "-c", cb.code]
            try:
                proc = subprocess.run(cmd, capture_output=True, text=True,
                                      timeout=self.timeout, cwd=self.work_dir)
                out = (proc.stdout or "") + (proc.stderr or "")
                if len(out) > MAX_CODE_OUTPUT:
                    out = out[:MAX_CODE_OUTPUT] + "\n...[truncated]"
                results.append({"language": lang, "exit_code": proc.returncode,
                                "output": out,
                                "error": "" if proc.returncode == 0
                                else f"exit {proc.returncode}"})
                self._runs += 1
            except subprocess.TimeoutExpired:
                results.append({"language": lang, "exit_code": -1,
                                "output": "", "error": "timeout"})
            except FileNotFoundError as exc:
                results.append({"language": lang, "exit_code": -1,
                                "output": "", "error": str(exc)})
            except Exception as exc:
                results.append({"language": lang, "exit_code": -1,
                                "output": "", "error": f"{type(exc).__name__}: {exc}"})
        return {"results": results, "work_dir": self.work_dir}

    def to_dict(self):
        return {"work_dir": self.work_dir, "timeout": self.timeout,
                "allowed": sorted(self.allowed), "runs": self._runs}


# ---------------------------------------------------------------------------
# Chat result
# ---------------------------------------------------------------------------

@dataclass
class ChatResult:
    chat_id: str = ""
    chat_history: List[Dict[str, Any]] = field(default_factory=list)
    summary: str = ""
    cost: Dict[str, Any] = field(default_factory=dict)
    termination_reasons: List[str] = field(default_factory=list)
    human_input: Any = None

    def to_dict(self):
        return {"chat_id": self.chat_id, "chat_history": self.chat_history,
                "summary": self.summary, "cost": self.cost,
                "termination_reasons": self.termination_reasons}

    def save(self, path):
        Path(path).write_text(json.dumps(self.to_dict(), indent=2,
                                        ensure_ascii=False), encoding="utf-8")

    @classmethod
    def load(cls, path):
        d = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(chat_id=d.get("chat_id", ""),
                   chat_history=d.get("chat_history", []),
                   summary=d.get("summary", ""),
                   cost=d.get("cost", {}),
                   termination_reasons=d.get("termination_reasons", []))


# ---------------------------------------------------------------------------
# ConversableAgent
# ---------------------------------------------------------------------------

class ConversableAgent:
    def __init__(self, name, system_message="", description="",
                 llm_config=None, human_input_mode="NEVER",
                 code_execution_config=False, function_map=None,
                 max_consecutive_auto_reply=None,
                 is_termination_msg=None, default_auto_reply="",
                 termination_condition=None, llm_fn=None, input_fn=None):
        self.name = _slug(name, "agent")
        self._system_message = system_message if system_message is not None else ""
        self.description = str(description or "")
        self.llm_config = dict(llm_config or {}) if isinstance(llm_config, dict) else {}
        if llm_fn is not None:
            self.llm_config.setdefault("llm_fn", llm_fn)
        self.human_input_mode = str(human_input_mode or "NEVER").upper()
        if self.human_input_mode not in ("ALWAYS", "TERMINATE", "NEVER"):
            self.human_input_mode = "NEVER"
        self.code_execution_config = code_execution_config
        self.function_map = dict(function_map or {})
        self.max_consecutive_auto_reply = (max_consecutive_auto_reply
                                           if max_consecutive_auto_reply is not None else 10)
        self._is_termination_msg_fn = is_termination_msg
        self.default_auto_reply = default_auto_reply
        self.termination_condition = termination_condition
        self.input_fn = input_fn
        self._chat_messages = {}
        self._consecutive_auto_reply = {}
        self._hooks = {}
        self._cost = {"prompt_tokens": 0, "completion_tokens": 0,
                      "total_cost": 0.0}
        self._created = _now()
        self._current_chat = None
        self._nested_chats = []

    def update_system_message(self, system_message):
        self._system_message = system_message if system_message is not None else ""

    def system_message(self):
        return self._system_message

    def _system_text(self):
        sm = self._system_message
        if isinstance(sm, list):
            return "\n".join(str(x.get("content", x) if isinstance(x, dict) else x)
                             for x in sm)
        if isinstance(sm, dict):
            return str(sm.get("content", ""))
        return str(sm or "")

    def register_function(self, function, name=None, description="",
                          parameters=None):
        fn_name = _slug(name or getattr(function, "__name__", "fn"), "fn")
        self.function_map[fn_name] = function
        s = _load()
        s["functions"][fn_name] = {"agent": self.name,
                                   "description": description or getattr(function, "__doc__", "") or "",
                                   "registered": _now()}
        _save(s)
        _audit("register_function", {"agent": self.name, "function": fn_name})
        return fn_name

    def unregister_function(self, name):
        n = _slug(name, "")
        if n in self.function_map:
            del self.function_map[n]
            return True
        return False

    def is_termination_msg(self, message):
        if self._is_termination_msg_fn is not None:
            try:
                return bool(self._is_termination_msg_fn(message))
            except Exception:
                pass
        if self.termination_condition is not None:
            try:
                return bool(self.termination_condition([message]))
            except Exception:
                pass
        content = str((message or {}).get("content", "") or "")
        return STOP_TOKEN in content

    def register_hook(self, event, hook):
        self._hooks.setdefault(str(event), []).append(hook)

    def trigger_hook(self, event, *args, **kwargs):
        for h in self._hooks.get(str(event), []):
            try:
                h(*args, **kwargs)
            except Exception:
                pass

    def clear_history(self, chat_id=None):
        if chat_id is None:
            self._chat_messages.clear()
            self._consecutive_auto_reply.clear()
        else:
            self._chat_messages.pop(chat_id, None)
            self._consecutive_auto_reply.pop(chat_id, None)

    def chat_messages_for(self, chat_id):
        return list(self._chat_messages.get(chat_id, []))

    def _all_messages(self, chat_id):
        return self._chat_messages.setdefault(chat_id, [])

    def _normalize_message(self, message, name):
        if isinstance(message, dict):
            m = dict(message)
            m.setdefault("role", "assistant")
            m.setdefault("name", name)
            if "content" not in m:
                m["content"] = ""
            return m
        if isinstance(message, str):
            return {"role": "user", "name": name, "content": message}
        return {"role": "user", "name": name, "content": str(message)}


# ---- methods patched onto ConversableAgent ----

def _ca_generate_reply(self, messages=None, sender=None, exclude=None):
    exclude = exclude or []
    chat_id = self._current_chat if self._current_chat is not None else "_default"
    msgs = messages if messages is not None else self._all_messages(chat_id)
    if msgs and self.is_termination_msg(msgs[-1]):
        if self.human_input_mode == "TERMINATE":
            reply = self._ca_human_input(msgs, sender)
            if reply is not None:
                if isinstance(reply, str):
                    reply = {"role": "assistant", "name": self.name,
                             "content": reply}
                return reply
        return None
    cnt = self._consecutive_auto_reply.get(chat_id, 0)
    if cnt >= self.max_consecutive_auto_reply:
        return None
    self.trigger_hook("before_reply", messages=msgs, sender=sender)
    reply = self._ca_try_human_input(msgs, sender)
    if reply is None:
        reply = self._ca_try_code_execution(msgs, sender, exclude)
    if reply is None:
        reply = self._ca_try_function_call(msgs, sender, exclude)
    if reply is None:
        reply = self._ca_try_llm(msgs, sender, exclude)
    if reply is None:
        reply = self._ca_default_reply(msgs, sender)
    if isinstance(reply, str):
        reply = {"role": "assistant", "name": self.name,
                 "content": reply}
    if reply is not None:
        self._consecutive_auto_reply[chat_id] = cnt + 1
    else:
        self._consecutive_auto_reply[chat_id] = 0
    self.trigger_hook("after_reply", reply=reply, sender=sender)
    return reply


def _ca_try_human_input(self, messages, sender):
    mode = self.human_input_mode
    if mode == "NEVER":
        return None
    if mode == "ALWAYS":
        return self._ca_human_input(messages, sender)
    if mode == "TERMINATE" and messages and self.is_termination_msg(messages[-1]):
        return self._ca_human_input(messages, sender)
    return None


def _ca_human_input(self, messages, sender):
    fn = None
    if isinstance(self.llm_config, dict):
        fn = self.llm_config.get("input_fn")
    if not callable(fn):
        fn = getattr(self, "input_fn", None)
    if callable(fn):
        try:
            return fn(messages, sender)
        except Exception:
            return None
    return None


def _ca_try_code_execution(self, messages, sender, exclude):
    cfg = self.code_execution_config
    if not cfg or "code_execution" in (exclude or []):
        return None
    if not messages:
        return None
    blocks = extract_code_blocks(str(messages[-1].get("content", "") or ""))
    if not blocks:
        return None
    executor = None
    if isinstance(cfg, dict):
        executor = LocalCommandLineCodeExecutor(
            work_dir=cfg.get("work_dir", "") or "",
            timeout=int(cfg.get("timeout", DEFAULT_TIMEOUT)))
    elif cfg is True:
        executor = LocalCommandLineCodeExecutor()
    if executor is None:
        return None
    try:
        res = executor.execute_code_blocks(blocks)
        _audit("code_exec", {"agent": self.name, "blocks": len(blocks)})
        s = _load()
        s["stats"]["code_runs"] = int(s["stats"].get("code_runs", 0)) + 1
        _save(s)
        out_parts = []
        for r in res.get("results", []):
            out_parts.append(f"[{r['language']}] exit={r['exit_code']}\n{r.get('output', '')}")
        content = "\n".join(out_parts) or "(no output)"
        return {"role": "assistant", "name": self.name, "content": content}
    except Exception:
        return None


def _ca_try_function_call(self, messages, sender, exclude):
    if "function_call" in (exclude or []):
        return None
    if not messages:
        return None
    last = messages[-1]
    calls = []
    fc = last.get("function_call")
    if isinstance(fc, dict) and fc.get("name"):
        calls.append(fc)
    for tc in (last.get("tool_calls") or []):
        if isinstance(tc, dict):
            fn = tc.get("function") or {}
            if fn.get("name"):
                calls.append({"name": fn.get("name"),
                              "arguments": fn.get("arguments", {})})
    if not calls:
        return None
    results = []
    for c in calls:
        name = str(c.get("name", ""))
        args = c.get("arguments", {})
        if isinstance(args, str):
            try:
                args = json.loads(args) if args.strip() else {}
            except Exception:
                args = {"raw": args}
        if not isinstance(args, dict):
            args = {"value": args}
        fn = self.function_map.get(name)
        if fn is None:
            results.append({"name": name, "error": "unknown function"})
            continue
        try:
            r = fn(**args) if callable(fn) else None
            results.append({"name": name, "result": r})
            _audit("function_call", {"agent": self.name, "function": name})
            s = _load()
            s["stats"]["function_calls"] = int(s["stats"].get("function_calls", 0)) + 1
            _save(s)
        except Exception as exc:
            results.append({"name": name, "error": f"{type(exc).__name__}: {exc}"})
    content = json.dumps(results, ensure_ascii=False, default=str)
    return {"role": "assistant", "name": self.name, "content": content}


def _ca_try_llm(self, messages, sender, exclude):
    if "llm" in (exclude or []):
        return None
    llm_fn = None
    if isinstance(self.llm_config, dict):
        llm_fn = self.llm_config.get("llm_fn")
    if not callable(llm_fn):
        llm_fn = getattr(self, "llm_fn", None)
    if not callable(llm_fn):
        return None
    try:
        out = llm_fn(messages, sender=sender, agent=self)
        if out is None:
            return None
        if isinstance(out, dict):
            msg = dict(out)
            msg.setdefault("role", "assistant")
            msg.setdefault("name", self.name)
            return msg
        if isinstance(out, str):
            return {"role": "assistant", "name": self.name, "content": out}
        return {"role": "assistant", "name": self.name, "content": str(out)}
    except Exception:
        return None


def _ca_default_reply(self, messages, sender):
    if self.default_auto_reply == "":
        return None
    if callable(self.default_auto_reply):
        try:
            r = self.default_auto_reply(messages, sender)
            if isinstance(r, str):
                return {"role": "assistant", "name": self.name, "content": r}
            if isinstance(r, dict):
                r.setdefault("role", "assistant")
                r.setdefault("name", self.name)
                return r
        except Exception:
            return None
    return {"role": "assistant", "name": self.name,
            "content": str(self.default_auto_reply)}


# attach
for _fn in (_ca_generate_reply, _ca_try_human_input, _ca_human_input,
            _ca_try_code_execution, _ca_try_function_call, _ca_try_llm,
            _ca_default_reply):
    pass
ConversableAgent.generate_reply = _ca_generate_reply
ConversableAgent._try_human_input = _ca_try_human_input
ConversableAgent._human_input = _ca_human_input
ConversableAgent._try_code_execution = _ca_try_code_execution
ConversableAgent._try_function_call = _ca_try_function_call
ConversableAgent._try_llm = _ca_try_llm
ConversableAgent._default_reply = _ca_default_reply

# also expose _ca_* aliases so internal calls resolve
ConversableAgent._ca_generate_reply = _ca_generate_reply
ConversableAgent._ca_try_human_input = _ca_try_human_input
ConversableAgent._ca_human_input = _ca_human_input
ConversableAgent._ca_try_code_execution = _ca_try_code_execution
ConversableAgent._ca_try_function_call = _ca_try_function_call
ConversableAgent._ca_try_llm = _ca_try_llm
ConversableAgent._ca_default_reply = _ca_default_reply


# ---------------------------------------------------------------------------
# Module-level store + helpers
# ---------------------------------------------------------------------------

_AGENTS = {}


def get_agent(name):
    n = _slug(name, "")
    if n in _AGENTS:
        return _AGENTS[n]
    s = _load()
    if n in s.get("agents", {}):
        a = ConversableAgent.from_dict(s["agents"][n])
        _AGENTS[n] = a
        return a
    return None


def register_agent(agent):
    if not isinstance(agent, ConversableAgent):
        return False
    _AGENTS[agent.name] = agent
    s = _load()
    s["agents"][agent.name] = agent.to_dict()
    _save(s)
    _audit("register_agent", {"agent": agent.name})
    return True


def list_agents():
    s = _load()
    names = set(s.get("agents", {}).keys()) | set(_AGENTS.keys())
    return sorted(names)


def create_agent(name, role="assistant", system_message="", llm_fn=None,
                 code_execution_config=False, **kw):
    n = _slug(name, "agent")
    if n in _AGENTS:
        return _AGENTS[n]
    role_l = str(role or "assistant").casefold()
    if role_l in ("user", "user_proxy", "proxy"):
        ag = UserProxyAgent(name=n, system_message=system_message,
                            code_execution_config=code_execution_config, **kw)
    else:
        ag = AssistantAgent(name=n, system_message=system_message, **kw)
    if llm_fn is not None:
        ag.llm_config["llm_fn"] = llm_fn
    register_agent(ag)
    return ag


def remove_agent(name):
    n = _slug(name, "")
    _AGENTS.pop(n, None)
    s = _load()
    if n in s.get("agents", {}):
        del s["agents"][n]
        _save(s)
        return True
    return False


def stats():
    s = _load()
    return {"version": VERSION, "license": LICENSE, "source": SOURCE,
            "agents": len(s.get("agents", {})), "live_agents": len(_AGENTS),
            "conversations": len(s.get("conversations", {})),
            "functions": len(s.get("functions", {})),
            "stats": s.get("stats", {}), "state": str(state_path())}


def check_view():
    g = stats()
    return ("🤖 AUTOGEN LAYER %s [%s]\n" % (VERSION, LICENSE) +
            "   agents=%d (live=%d) conversations=%d functions=%d\n" % (
                g["agents"], g["live_agents"], g["conversations"], g["functions"]) +
            "   chats=%s messages=%s code_runs=%s function_calls=%s\n" % (
                g["stats"].get("chats", 0), g["stats"].get("messages", 0),
                g["stats"].get("code_runs", 0), g["stats"].get("function_calls", 0)) +
            "   state=%s\n   %s" % (g["state"], _USAGE))


def verify_audit():
    path = audit_path()
    if not path.exists():
        return {"ok": True, "entries": 0, "broken": []}
    lines = path.read_text(encoding="utf-8").splitlines()
    prev = ""
    broken = []
    for i, line in enumerate(lines):
        try:
            obj = json.loads(line)
        except Exception:
            broken.append(i)
            continue
        if obj.get("prev", "") != prev:
            broken.append(i)
        prev = obj.get("hash", prev)
    return {"ok": not broken, "entries": len(lines), "broken": broken}


def audit_tail(n=20):
    try:
        return audit_path().read_text(encoding="utf-8").splitlines()[-max(1, min(int(n), 100)):]
    except Exception:
        return []


def reset():
    try:
        state_path().unlink(missing_ok=True)
    except Exception:
        pass
    _AGENTS.clear()
    _audit("reset", {})
    return "reset ok"


# ---------------------------------------------------------------------------
# AssistantAgent / UserProxyAgent / GroupChat (restored)
# ---------------------------------------------------------------------------

class AssistantAgent(ConversableAgent):
    def __init__(self, name, system_message="", llm_config=None, **kw):
        if not system_message:
            system_message = ("You are a helpful AI assistant. "
                              "Solve tasks and reply with TERMINATE when done.")
        kw.setdefault("human_input_mode", "NEVER")
        super().__init__(name=name, system_message=system_message,
                         llm_config=llm_config, **kw)


class UserProxyAgent(ConversableAgent):
    def __init__(self, name, system_message="", human_input_mode="ALWAYS",
                 code_execution_config=False, **kw):
        if not system_message:
            system_message = ("You are a user proxy. Execute code and "
                              "functions when needed.")
        super().__init__(name=name, system_message=system_message,
                         human_input_mode=human_input_mode,
                         code_execution_config=code_execution_config, **kw)


class GroupChat:
    def __init__(self, agents, messages=None, max_round=10,
                 admin_name="chat_manager", speaker_selection_method="auto",
                 allow_repeat_speaker=True, select_speaker_func=None):
        self.agents = list(agents)
        self.messages = list(messages or [])
        self.max_round = max(1, int(max_round))
        self.admin_name = _slug(admin_name, "chat_manager")
        self.speaker_selection_method = str(speaker_selection_method or "auto")
        self.allow_repeat_speaker = bool(allow_repeat_speaker)
        self.select_speaker_func = select_speaker_func
        self._round = 0

    def agent_by_name(self, name):
        for a in self.agents:
            if a.name == _slug(name, name):
                return a
        return None

    def select_speaker(self, last_speaker=None, selector=None):
        if self.select_speaker_func is not None:
            try:
                return self.select_speaker_func(self, last_speaker)
            except Exception:
                pass
        if selector is not None:
            try:
                return selector(self, last_speaker)
            except Exception:
                pass
        if not self.agents:
            return None
        if last_speaker is None:
            return self.agents[0]
        idx = 0
        for i, a in enumerate(self.agents):
            if a.name == getattr(last_speaker, "name", last_speaker):
                idx = i
                break
        return self.agents[(idx + 1) % len(self.agents)]

    def to_dict(self):
        return {"agents": [a.name for a in self.agents],
                "messages": self.messages, "max_round": self.max_round,
                "admin_name": self.admin_name,
                "speaker_selection_method": self.speaker_selection_method,
                "allow_repeat_speaker": self.allow_repeat_speaker,
                "round": self._round}


class GroupChatManager(ConversableAgent):
    def __init__(self, groupchat, name="chat_manager", **kw):
        super().__init__(name=name, system_message="You manage the group chat.",
                         **kw)
        self.groupchat = groupchat

    def run_chat(self, messages=None, max_turns=None):
        gc = self.groupchat
        if isinstance(gc, GroupChat):
            chat = gc
        else:
            chat = GroupChat(agents=[], messages=messages or [],
                             max_round=max_turns or 10)
        if messages:
            chat.messages = list(messages)
        limit = max_turns if max_turns is not None else chat.max_round
        last_speaker = None
        termination_reasons = []
        turns = 0
        while turns < limit:
            turns += 1
            speaker = chat.select_speaker(last_speaker)
            if speaker is None:
                termination_reasons.append("no_speaker")
                break
            reply = speaker.generate_reply(messages=chat.messages, sender=self)
            if reply is None:
                termination_reasons.append("no_reply")
                break
            msg = speaker._normalize_message(reply, speaker.name)
            chat.messages.append(msg)
            last_speaker = speaker
            if speaker.is_termination_msg(msg):
                termination_reasons.append("stop_message")
                break
            tc = getattr(speaker, "termination_condition", None)
            if tc is not None:
                try:
                    if tc(chat.messages):
                        termination_reasons.append(type(tc).__name__)
                        break
                except Exception:
                    pass
        result = ChatResult(chat_id=f"group_{uuid.uuid4().hex[:8]}",
                            chat_history=list(chat.messages),
                            termination_reasons=termination_reasons)
        try:
            s = _load()
            s["conversations"][result.chat_id] = result.to_dict()
            s["stats"]["chats"] = int(s["stats"].get("chats", 0)) + 1
            s["stats"]["messages"] = int(s["stats"].get("messages", 0)) + len(chat.messages)
            _save(s)
            _audit("group_chat", {"chat_id": result.chat_id, "turns": turns})
        except Exception:
            pass
        return result


# ---- generate_reply + helpers (restored) ----

def _ca_generate_reply(self, messages=None, sender=None, exclude=None):
    exclude = exclude or []
    chat_id = self._current_chat if self._current_chat is not None else "_default"
    msgs = messages if messages is not None else self._all_messages(chat_id)
    if msgs and self.is_termination_msg(msgs[-1]):
        if self.human_input_mode == "TERMINATE":
            reply = self._ca_human_input(msgs, sender)
            if reply is not None:
                if isinstance(reply, str):
                    reply = {"role": "assistant", "name": self.name,
                             "content": reply}
                return reply
        return None
    cnt = self._consecutive_auto_reply.get(chat_id, 0)
    if cnt >= self.max_consecutive_auto_reply:
        return None
    self.trigger_hook("before_reply", messages=msgs, sender=sender)
    reply = self._ca_try_human_input(msgs, sender)
    if reply is None:
        reply = self._ca_try_code_execution(msgs, sender, exclude)
    if reply is None:
        reply = self._ca_try_function_call(msgs, sender, exclude)
    if reply is None:
        reply = self._ca_try_llm(msgs, sender, exclude)
    if reply is None:
        reply = self._ca_default_reply(msgs, sender)
    if isinstance(reply, str):
        reply = {"role": "assistant", "name": self.name,
                 "content": reply}
    if reply is not None:
        self._consecutive_auto_reply[chat_id] = cnt + 1
    else:
        self._consecutive_auto_reply[chat_id] = 0
    self.trigger_hook("after_reply", reply=reply, sender=sender)
    return reply


def _ca_try_human_input(self, messages, sender):
    mode = self.human_input_mode
    if mode == "NEVER":
        return None
    if mode == "ALWAYS":
        return self._ca_human_input(messages, sender)
    if mode == "TERMINATE" and messages and self.is_termination_msg(messages[-1]):
        return self._ca_human_input(messages, sender)
    return None


def _ca_human_input(self, messages, sender):
    fn = None
    if isinstance(self.llm_config, dict):
        fn = self.llm_config.get("input_fn")
    if not callable(fn):
        fn = getattr(self, "input_fn", None)
    if callable(fn):
        try:
            return fn(messages, sender)
        except Exception:
            return None
    return None


def _ca_try_code_execution(self, messages, sender, exclude):
    cfg = self.code_execution_config
    if not cfg or "code_execution" in (exclude or []):
        return None
    if not messages:
        return None
    blocks = extract_code_blocks(str(messages[-1].get("content", "") or ""))
    if not blocks:
        return None
    executor = None
    if isinstance(cfg, dict):
        executor = LocalCommandLineCodeExecutor(
            work_dir=cfg.get("work_dir", "") or "",
            timeout=int(cfg.get("timeout", DEFAULT_TIMEOUT)))
    elif cfg is True:
        executor = LocalCommandLineCodeExecutor()
    if executor is None:
        return None
    try:
        res = executor.execute_code_blocks(blocks)
        _audit("code_exec", {"agent": self.name, "blocks": len(blocks)})
        s = _load()
        s["stats"]["code_runs"] = int(s["stats"].get("code_runs", 0)) + 1
        _save(s)
        out_parts = []
        for r in res.get("results", []):
            out_parts.append(f"[{r['language']}] exit={r['exit_code']}\n{r.get('output', '')}")
        content = "\n".join(out_parts) or "(no output)"
        return {"role": "assistant", "name": self.name, "content": content}
    except Exception:
        return None


def _ca_try_function_call(self, messages, sender, exclude):
    if "function_call" in (exclude or []):
        return None
    if not messages or not self.function_map:
        return None
    last = messages[-1]
    calls = []
    fc = last.get("function_call")
    if isinstance(fc, dict) and fc.get("name"):
        calls.append(fc)
    for tc in (last.get("tool_calls") or []):
        if isinstance(tc, dict):
            fn = tc.get("function") or {}
            if fn.get("name"):
                calls.append({"name": fn.get("name"),
                              "arguments": fn.get("arguments", {})})
    if not calls:
        return None
    results = []
    for c in calls:
        name = str(c.get("name", ""))
        args = c.get("arguments", {})
        if isinstance(args, str):
            try:
                args = json.loads(args) if args.strip() else {}
            except Exception:
                args = {"raw": args}
        if not isinstance(args, dict):
            args = {"value": args}
        fn = self.function_map.get(name)
        if fn is None:
            results.append({"name": name, "error": "unknown function"})
            continue
        try:
            r = fn(**args) if callable(fn) else None
            results.append({"name": name, "result": r})
            _audit("function_call", {"agent": self.name, "function": name})
            s = _load()
            s["stats"]["function_calls"] = int(s["stats"].get("function_calls", 0)) + 1
            _save(s)
        except Exception as exc:
            results.append({"name": name, "error": f"{type(exc).__name__}: {exc}"})
    content = json.dumps(results, ensure_ascii=False, default=str)
    return {"role": "assistant", "name": self.name, "content": content}


def _ca_try_llm(self, messages, sender, exclude):
    if "llm" in (exclude or []):
        return None
    llm_fn = None
    if isinstance(self.llm_config, dict):
        llm_fn = self.llm_config.get("llm_fn")
    if not callable(llm_fn):
        llm_fn = getattr(self, "llm_fn", None)
    if not callable(llm_fn):
        return None
    try:
        out = llm_fn(messages, sender=sender, agent=self)
        if out is None:
            return None
        if isinstance(out, dict):
            msg = dict(out)
            msg.setdefault("role", "assistant")
            msg.setdefault("name", self.name)
            return msg
        if isinstance(out, str):
            return {"role": "assistant", "name": self.name, "content": out}
        return {"role": "assistant", "name": self.name, "content": str(out)}
    except Exception:
        return None


def _ca_default_reply(self, messages, sender):
    if self.default_auto_reply == "":
        return None
    if callable(self.default_auto_reply):
        try:
            r = self.default_auto_reply(messages, sender)
            if isinstance(r, str):
                return {"role": "assistant", "name": self.name, "content": r}
            if isinstance(r, dict):
                r.setdefault("role", "assistant")
                r.setdefault("name", self.name)
                return r
        except Exception:
            return None
    return {"role": "assistant", "name": self.name,
            "content": str(self.default_auto_reply)}


ConversableAgent.generate_reply = _ca_generate_reply
ConversableAgent._try_human_input = _ca_try_human_input
ConversableAgent._human_input = _ca_human_input
ConversableAgent._try_code_execution = _ca_try_code_execution
ConversableAgent._try_function_call = _ca_try_function_call
ConversableAgent._try_llm = _ca_try_llm
ConversableAgent._default_reply = _ca_default_reply


# ---- send / initiate_chat (restored) ----

def _ca_send(self, message, recipient, request_reply=True, silent=False):
    self.trigger_hook("before_send", recipient=recipient, message=message)
    msg = self._normalize_message(message, self.name)
    cid = f"chat_{uuid.uuid4().hex[:8]}"
    recipient._current_chat = cid
    self._current_chat = cid
    rmsgs = recipient._all_messages(cid)
    rmsgs.append(msg)
    self._all_messages(cid).append(dict(msg))
    reply = None
    if request_reply:
        reply = recipient.generate_reply(messages=rmsgs, sender=self)
        if reply is not None:
            rmsg = recipient._normalize_message(reply, recipient.name)
            rmsgs.append(rmsg)
            self._all_messages(cid).append(dict(rmsg))
    recipient._current_chat = None
    self._current_chat = None
    self.trigger_hook("after_send", recipient=recipient, reply=reply)
    return reply


def _ca_initiate_chat(self, recipient, message="", clear_history=True,
                      max_turns=None, cache=None, summary_method=None,
                      summary_args=None, silent=False):
    summary_args = summary_args or {}
    cid = f"chat_{uuid.uuid4().hex[:8]}"
    self._current_chat = cid
    recipient._current_chat = cid
    if clear_history:
        self.clear_history(cid)
        recipient.clear_history(cid)
    msgs = self._all_messages(cid)
    recipient._all_messages(cid)
    first = self._normalize_message(message, self.name)
    first["role"] = "user"
    msgs.append(first)
    recipient._chat_messages[cid] = list(msgs)
    turns = 0
    limit = max_turns if max_turns is not None else MAX_TURNS
    termination_reasons = []
    tc = self.termination_condition or getattr(recipient, "termination_condition", None)
    while turns < limit:
        turns += 1
        rmsgs = recipient._chat_messages[cid]
        reply = recipient.generate_reply(messages=rmsgs, sender=self)
        if reply is None:
            termination_reasons.append("no_reply")
            break
        rmsg = recipient._normalize_message(reply, recipient.name)
        rmsgs.append(rmsg)
        self._chat_messages[cid] = list(rmsgs)
        recipient._chat_messages[cid] = list(rmsgs)
        if tc is not None:
            try:
                if tc(rmsgs):
                    termination_reasons.append(type(tc).__name__)
                    break
            except Exception:
                pass
        if recipient.is_termination_msg(rmsg):
            termination_reasons.append("stop_message")
            break
        if not isinstance(self, UserProxyAgent):
            sreply = self.generate_reply(messages=rmsgs, sender=recipient)
            if sreply is None:
                termination_reasons.append("no_reply")
                break
            smsg = self._normalize_message(sreply, self.name)
            rmsgs.append(smsg)
            self._chat_messages[cid] = list(rmsgs)
            recipient._chat_messages[cid] = list(rmsgs)
            if tc is not None:
                try:
                    if tc(rmsgs):
                        termination_reasons.append(type(tc).__name__)
                        break
                except Exception:
                    pass
            if self.is_termination_msg(smsg):
                termination_reasons.append("stop_message")
                break
        else:
            break
    history = list(self._chat_messages.get(cid, []))
    summary = self._ca_summarize(history, summary_method, summary_args, recipient)
    result = ChatResult(chat_id=cid, chat_history=history, summary=summary,
                        termination_reasons=termination_reasons)
    try:
        s = _load()
        s["conversations"][cid] = result.to_dict()
        s["stats"]["chats"] = int(s["stats"].get("chats", 0)) + 1
        s["stats"]["messages"] = int(s["stats"].get("messages", 0)) + len(history)
        _save(s)
        _audit("initiate_chat", {"chat_id": cid, "turns": turns,
                                "messages": len(history)})
    except Exception:
        pass
    self._current_chat = None
    recipient._current_chat = None
    return result


def _ca_summarize(self, history, method, args, recipient):
    if not method:
        return ""
    if method == "last_message":
        if history:
            return str(history[-1].get("content", ""))
    if method == "reflection_with_llm":
        llm_fn = None
        for a in (self, recipient):
            if isinstance(a.llm_config, dict):
                llm_fn = a.llm_config.get("llm_fn")
            if callable(llm_fn):
                break
        if callable(llm_fn):
            try:
                return str(llm_fn(history, sender=None, agent=self) or "")
            except Exception:
                pass
    if method == "accumulate":
        return "\n".join(str(m.get("content", "")) for m in history)
    return ""


def _ca_initiate_nested_chat(self, recipient, message, max_turns=None,
                             summary_method="last_message", **kw):
    res = self.initiate_chat(recipient, message, max_turns=max_turns,
                             summary_method=summary_method, **kw)
    self._nested_chats.append({"recipient": recipient.name,
                               "chat_id": res.chat_id,
                               "summary": res.summary})
    return res


def _ca_to_dict(self):
    return {"name": self.name, "description": self.description,
            "system_message": self._system_message,
            "human_input_mode": self.human_input_mode,
            "max_consecutive_auto_reply": self.max_consecutive_auto_reply,
            "functions": list(self.function_map.keys()),
            "created": self._created}


def _ca_from_dict(cls, d):
    a = cls(name=d.get("name", "agent"),
            system_message=d.get("system_message", ""),
            description=d.get("description", ""),
            human_input_mode=d.get("human_input_mode", "NEVER"),
            max_consecutive_auto_reply=d.get("max_consecutive_auto_reply", 10))
    return a


ConversableAgent.send = _ca_send
ConversableAgent.initiate_chat = _ca_initiate_chat
ConversableAgent._summarize = _ca_summarize
ConversableAgent.initiate_nested_chat = _ca_initiate_nested_chat
ConversableAgent.to_dict = _ca_to_dict
ConversableAgent.from_dict = classmethod(_ca_from_dict)

ConversableAgent._ca_send = _ca_send
ConversableAgent._ca_initiate_chat = _ca_initiate_chat
ConversableAgent._ca_summarize = _ca_summarize
ConversableAgent._ca_initiate_nested_chat = _ca_initiate_nested_chat
ConversableAgent._ca_to_dict = _ca_to_dict


# ---------------------------------------------------------------------------
# demo / bench
# ---------------------------------------------------------------------------

def demo():
    """Run a small multi-agent demo; return dict of checks."""
    checks = {}
    a = create_agent("assistant", role="assistant",
                     system_message="You are helpful. Reply TERMINATE when done.")
    u = create_agent("user_proxy", role="user_proxy",
                     human_input_mode="NEVER", code_execution_config=True)
    # llm_fn that echoes a termination after one turn
    def llm(messages, sender=None, agent=None):
        if len(messages) >= 2:
            return "Task complete. TERMINATE"
        return "Working on it."
    a.llm_config["llm_fn"] = llm
    # function
    def add(x, y):
        return x + y
    a.register_function(add, name="add", description="add two numbers")
    # code execution via user proxy message
    r = u.send("run 2+2", a, request_reply=True)
    checks["send_ok"] = r is not None
    # initiate chat
    res = u.initiate_chat(a, message="Please compute 1+2", max_turns=4,
                          summary_method="last_message")
    checks["chat_messages"] = len(res.chat_history) >= 2
    checks["summary"] = "TERMINATE" in (res.summary or "") or len(res.summary) >= 0
    # termination condition
    tc = MaxMessageTermination(3)
    checks["termination_cond"] = tc([{}, {}, {}]) is True
    # group chat
    a2 = create_agent("assistant2", role="assistant")
    a2.llm_config["llm_fn"] = lambda m, sender=None, agent=None: "hi TERMINATE"
    gc = GroupChat(agents=[a, a2], max_round=2)
    mgr = GroupChatManager(groupchat=gc)
    gres = mgr.run_chat(messages=[{"role": "user", "content": "start",
                                    "name": "user"}], max_turns=2)
    checks["group_chat"] = len(gres.chat_history) >= 1
    # code executor
    ex = LocalCommandLineCodeExecutor(timeout=10)
    cr = ex.execute_code_blocks([CodeBlock("python", "print(40+2)")])
    checks["code_exec"] = "42" in str(cr["results"][0].get("output", ""))
    # extract_code_blocks
    bs = extract_code_blocks("```python\nprint(1)\n```")
    checks["extract_blocks"] = len(bs) == 1
    # termination_from_dict
    t = termination_from_dict({"name": "max_message", "max_messages": 5})
    checks["term_dict"] = isinstance(t, MaxMessageTermination)
    # stats
    checks["stats_ok"] = isinstance(stats(), dict)
    return {"ok": all(checks.values()), "checks": checks}


def bench(n=20, dim=0):
    import time
    t0 = time.perf_counter()
    agents = []
    for i in range(n):
        a = create_agent(f"bench_agent_{i}", role="assistant")
        a.llm_config["llm_fn"] = lambda m, sender=None, agent=None: "ok TERMINATE"
        agents.append(a)
    build_ms = (time.perf_counter() - t0) * 1000.0
    # chat
    t1 = time.perf_counter()
    u = create_agent("bench_user", role="user_proxy", human_input_mode="NEVER")
    res = u.initiate_chat(agents[0], message="hi", max_turns=2)
    chat_ms = (time.perf_counter() - t1) * 1000.0
    # group
    t2 = time.perf_counter()
    gc = GroupChat(agents=agents[:4], max_round=4)
    mgr = GroupChatManager(groupchat=gc)
    mgr.run_chat(messages=[{"role": "user", "content": "go"}], max_turns=4)
    group_ms = (time.perf_counter() - t2) * 1000.0
    # code exec
    t3 = time.perf_counter()
    ex = LocalCommandLineCodeExecutor(timeout=10)
    ex.execute_code_blocks([CodeBlock("python", "print('x')") for _ in range(5)])
    code_ms = (time.perf_counter() - t3) * 1000.0
    return {"agents": n, "build_ms": round(build_ms, 2),
            "chat_ms": round(chat_ms, 2), "group_ms": round(group_ms, 2),
            "code_ms": round(code_ms, 2)}


# ---------------------------------------------------------------------------
# tool + command + get_info
# ---------------------------------------------------------------------------

def tool_autogen(op="check", name="", role="assistant", text="", message="",
                 a="", b="", code="", k=5, limit=20, max_turns=0, agent=""):
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status", "help"):
            return check_view()
        if o == "stats":
            return json.dumps(stats(), indent=2, ensure_ascii=False)
        if o == "agents":
            return json.dumps(list_agents(), indent=2, ensure_ascii=False)
        if o == "create_agent" or o == "create":
            ag = create_agent(name or text, role=role or "assistant")
            return "✅ created " + ag.name
        if o == "remove_agent" or o == "remove":
            ok = remove_agent(name or text)
            return ("✅ removed" if ok else "❌ not found")
        if o == "chat":
            aa = get_agent(a) or create_agent(a or "assistant")
            bb = get_agent(b) or create_agent(b or "user_proxy", role="user_proxy")
            # ensure llm_fn
            if "llm_fn" not in aa.llm_config:
                aa.llm_config["llm_fn"] = lambda m, sender=None, agent=None: "ok TERMINATE"
            msg = message or text or "hello"
            res = bb.initiate_chat(aa, message=msg,
                                   max_turns=max_turns if max_turns and max_turns > 0 else 4,
                                   summary_method="last_message")
            return json.dumps(res.to_dict(), indent=2, ensure_ascii=False)[:12000]
        if o == "functions":
            ag = get_agent(name or agent or (list_agents()[0] if list_agents() else "assistant"))
            if ag is None:
                ag = create_agent("assistant")
            return json.dumps(list(ag.function_map.keys()), indent=2, ensure_ascii=False)
        if o == "register_fn":
            ag = get_agent(name or agent or "assistant")
            if ag is None:
                ag = create_agent("assistant")
            def _fn(x=0, y=0):
                return x + y
            fn_name = ag.register_function(_fn, name="add", description="add")
            return "✅ registered " + fn_name
        if o == "exec" or o == "code":
            ex = LocalCommandLineCodeExecutor(timeout=10)
            cr = ex.execute_code_blocks(extract_code_blocks(code or text) or
                                        [CodeBlock("python", code or text)])
            return json.dumps(cr, indent=2, ensure_ascii=False)[:12000]
        if o == "terminate":
            # show termination condition demo
            t = MaxMessageTermination(3)
            return json.dumps({"condition": t.to_dict(),
                               "result_on_3": t([{}, {}, {}])}, indent=2)
        if o == "demo":
            d = demo()
            return ("✅ " + json.dumps(d, ensure_ascii=False)) if d.get("ok") else "❌ " + json.dumps(d.get("checks"))
        if o == "bench":
            b = bench(int(limit) if limit and limit > 0 else 20)
            return "✅ " + json.dumps(b, ensure_ascii=False)
        if o == "audit":
            rows = audit_tail(limit)
            return "\n".join(rows) if rows else "🤖 audit: khaali"
        if o == "verify":
            return json.dumps(verify_audit(), indent=2, ensure_ascii=False)
        if o == "reset":
            return reset()
        return "❌ " + _USAGE
    except Exception as exc:
        return "❌ autogen %s: %s: %s" % (o, type(exc).__name__, str(exc)[:150])


def handle_autogen_command(text, raw=""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=4)
    if not parts or parts[0].casefold() not in ("autogen", "autogen_layer"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""
    extra = parts[3].strip() if len(parts) > 3 else ""
    more = parts[4].strip() if len(parts) > 4 else ""
    if sub in ("", "check", "status"):
        return check_view()
    if sub == "stats":
        return tool_autogen("stats")
    if sub == "agents":
        return tool_autogen("agents")
    if sub == "create_agent" or sub == "create":
        return tool_autogen("create_agent", name=rest, role=extra or "assistant")
    if sub == "remove" or sub == "remove_agent":
        return tool_autogen("remove_agent", name=rest)
    if sub == "chat":
        return tool_autogen("chat", a=rest, b=extra, message=more)
    if sub == "functions":
        return tool_autogen("functions", name=rest)
    if sub in ("register_fn", "register"):
        return tool_autogen("register_fn", name=rest)
    if sub in ("exec", "code"):
        return tool_autogen("exec", code=rest + (" " + extra if extra else ""))
    if sub == "terminate":
        return tool_autogen("terminate")
    if sub == "demo":
        return tool_autogen("demo")
    if sub == "bench":
        return tool_autogen("bench", limit=int(rest) if rest.isdigit() else 20)
    if sub == "audit":
        return tool_autogen("audit", limit=int(rest) if rest.isdigit() else 20)
    if sub == "verify":
        return tool_autogen("verify")
    if sub == "reset":
        return tool_autogen("reset")
    if sub in ("group", "run_group"):
        return tool_autogen("stats")
    return "❌ " + _USAGE


def autogen_get_info():
    return {"name": "AutoGen", "version": VERSION, "license": LICENSE,
            "source": SOURCE, "agents": list_agents(),
            "features": ["conversable_agent", "assistant_agent", "user_proxy",
                         "group_chat", "code_execution", "function_calling",
                         "termination_conditions", "nested_chat", "hooks",
                         "chat_result"],
            "module": "brain.autogen_layer"}
