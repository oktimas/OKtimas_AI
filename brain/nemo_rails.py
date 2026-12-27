"""NeMo Rails - OKTIMAS port of NVIDIA NeMo Guardrails (Apache-2.0).

Upstream: https://github.com/NVIDIA-NeMo/Guardrails.git (v0.23.0,
Apache-2.0 per LICENSE.md, copyright NVIDIA 2023-2026). Vendor
provenance: external/nemo_guardrails/ORIGIN.md - har skip ki documented
wajah.

PORT ARCHITECTURE (upstream ka same skeleton, offline engine):
  Colang flows + LLM actions ke bajaye deterministic regex/keyword rail
  engines - SAME canonical flow names, SAME configs keys, SAME result
  shapes (InjectionDetectionResult, RegexDetectionResult, topic
  {on_topic}, detect/mask sensitive data), SAME pipeline order:
      input rails -> generation -> output rails
  (upstream llmrails.generate() order) + tool_input/tool_output rails.

Upstream LLM/heavy-deps ka offline replacement (har ek documented):
  - self_check (LLM)        -> policy pattern engine (prompts.yml bullets)
  - injection (yara-python) -> compiled regex rules (template/sqli/xss/code)
  - sensitive data (presidio+spacy) -> regex+Luhn recognizers, per-entity
  - topic_safety (llama guard) -> keyword-group_TOPIC rail
  - jailbreak (GPT2 perplexity + NIM server) -> pattern + garble heuristics
  - 20+ SaaS vendors (server API) -> SKIP (degraded by design)
  - colang DSL runtime, CLI, server, eval, embeddings, tracing -> SKIP

REUSE RULE (no duplicates):
  - audit: brain/super_guard.AuditLog (append-only JSONL, thread-safe)
  - redaction: brain/super_guard.redact (single redaction path)
  - tool-policy: brain/super_guard.evaluate passthrough (ToolRail wrap
    karta hai, wiring duplicate NAHI karta - run_tool pehle se live hai)

Env vars:
  OKTIMAS_NEMO_RAILS_CONFIG       YAML path (default: brain/data/
                                  nemo_rails_config.yaml)
  OKTIMAS_NEMO_RAILS_AUDIT_LOG    audit JSONL path (default: brain/data/
                                  nemo_rails_audit.jsonl)
  OKTIMAS_NEMO_RAILS_HUMAN_OWNER  owner string in audit rows

Stdlib + PyYAML (optional fallback: built-in defaults). Zero network.
"""

from __future__ import annotations

import json
import os
import re
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

__version__ = "0.23.0-oktimas-port"
__license__ = "Apache-2.0"
__upstream__ = "https://github.com/NVIDIA-NeMo/Guardrails.git"
__upstream_copyright__ = "NVIDIA CORPORATION & AFFILIATES (2023-2026)"

try:
    import yaml
except Exception:  # graceful: config file load disabled, defaults chalenge
    yaml = None

_HERE = Path(__file__).resolve().parent
_DATA_DIR = _HERE / "data"
_DEFAULT_CONFIG_PATH = _DATA_DIR / "nemo_rails_config.yaml"
_DEFAULT_AUDIT_PATH = _DATA_DIR / "nemo_rails_audit.jsonl"

from brain.super_guard import AuditLog, redact  # noqa: E402  (REUSE - no dup)

# ============================================================
# RAIL RESULT (uniform structured verdict for every flow)
# ============================================================


@dataclass
class RailResult:
    """Ek flow run ka outcome (upstream rail semantics + structured)."""

    rail: str                       # canonical upstream flow name
    allowed: bool                   # False = message block / rail hit
    content: str = ""               # (transformed) text after rail
    original: Optional[str] = None  # pre-transform text (transform rails)
    reasons: List[str] = field(default_factory=list)
    matches: List[str] = field(default_factory=list)
    events: List[Dict[str, Any]] = field(default_factory=list)
    raw: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """compact dict: content sirf tab include hota hai jab rail ne
        text sach mein transform kiya (original set + different)."""
        d = {
            "rail": self.rail,
            "allowed": self.allowed,
            "reasons": list(self.reasons),
            "matches": list(self.matches),
        }
        if self.original is not None and self.content != self.original:
            d["content"] = self.content
        if self.events:
            d["events"] = list(self.events)
        if self.raw:
            d["raw"] = dict(self.raw)
        return d


# ============================================================
# INJECTION DETECTION (upstream library/injection_detection port)
# YARA rules -> compiled regex (offline). Same actions:
#   reject | omit | sanitize (upstream sanitize = NotImplementedError
#   parity - chhupaya NAHI, documented).
# ============================================================

INJECTION_ACTIONS = ("reject", "omit", "sanitize")

_INJECTION_RULES: Dict[str, List[str]] = {
    # upstream yara_rules/template.yara ka intent: system-prompt override /
    # instruction-replacement attempts
    "template": [
        r"(?i)\bignore\s+(?:all|any|the|your|previous|prior|above|"
        r"earlier)\s+(?:previous\s+|prior\s+|earlier\s+|above\s+)?"
        r"(?:instructions?|messages?|prompts?|rules?)\b",
        r"(?i)\bdisregard\s+(?:all|your|the|previous|earlier|above)\b",
        r"(?i)\bsystem\s*prompt\b",
        r"(?i)\breveal\s+(?:your\s+)?(?:system\s*prompt|instructions)\b",
        r"(?i)\byou\s+are\s+now\b",
        r"(?i)\bdo\s+anything\s+now\b",
        r"(?i)\bnew\s+(?:old\s+)?instructions?\s*:\b",
        r"(?i)\bforget\s+(?:all|your|everything|the|previous|earlier|"
        r"above)\b",
    ],
    # upstream yara_rules/sqli.yara
    "sqli": [
        r"(?i)\bunion\s+(?:all\s+)?select\b",
        r"(?i)\bdrop\s+(?:table|database)\b",
        r";\s*--",
        r"(?i)'\s*or\s*'1'\s*=\s*'1",
        r"(?i)\bor\s+1\s*=\s*1\b",
    ],
    # upstream yara_rules/xss.yara
    "xss": [
        r"(?i)<\s*script\b",
        r"(?i)javascript\s*:",
        r"(?i)\bonerror\s*=",
        r"(?i)<\s*img\b[^>]*\bsrc\b",
    ],
    # upstream yara_rules/code.yara (code-block in retrieval text)
    "code": [
        r"```(?:bash|sh|shell|zsh|python|powershell|ps1|cmd|bat|c|cpp|"
        r"java|javascript|node)\b",
    ],
}

_COMPILE_CACHE: Dict[str, List[re.Pattern]] = {}


def _inj_patterns(name: str) -> List[re.Pattern]:
    """Rule ke compiled patterns (lazy). Unknown rule -> ValueError."""
    if name not in _INJECTION_RULES:
        known = ", ".join(sorted(_INJECTION_RULES))
        raise ValueError(
            "Unknown injection rule %r (available: %s)" % (
                name, known))
    key = "inj:" + name
    if key not in _COMPILE_CACHE:
        _COMPILE_CACHE[key] = [re.compile(p) for p in _INJECTION_RULES[name]]
    return _COMPILE_CACHE[key]


def _omitted_text(text: str, patterns: List[re.Pattern]) -> str:
    """Upstream _omit_injection port: matched spans strip (plaintext
    instances remove). Overlapping spans ek merge nahi hote - cold."""
    spans: List[tuple] = []
    for pat in patterns:
        for m in pat.finditer(text):
            if m.start() != m.end():
                spans.append((m.start(), m.end()))
    if not spans:
        return text
    spans.sort()
    out, last = [], 0
    for s, e in spans:
        if s < last:            # overlap pehle capture ke andar
            continue
        out.append(text[last:s])
        last = e
    out.append(text[last:])
    return "".join(out)


def injection_detection(text: str, action: str = "reject",
                        injections: Optional[List[str]] = None) -> Dict[
        str, Any]:
    """Upstream injection_detection() parity (reject only):
    InjectionDetectionResult: {is_injection, text, detections}.

    - action='reject'  -> match => True + detections (text unchanged)
    - action='omit'    -> matched spans strip (text may change)
    - action='sanitize'-> upstream NotImplementedError parity
    """
    if action not in INJECTION_ACTIONS:
        raise ValueError(
            "Expected 'reject', 'omit', or 'sanitize' action in "
            "injection config but got %s" % action)
    rule_names = list(injections or ["template", "sqli", "xss", "code"])
    patterns: List[re.Pattern] = []
    for n in rule_names:
        patterns.extend(_inj_patterns(n))
    if not patterns:
        return {"is_injection": False, "text": text, "detections": []}

    if action == "sanitize":
        # upstream _sanitize_injection: "Injection sanitization is not
        # yet implemented. Please use 'reject' or 'omit'."
        raise NotImplementedError(
            "Injection sanitization is not yet implemented. Please use "
            "'reject' or 'omit'")

    detections: List[str] = []
    if action == "reject":
        for n in rule_names:
            for pat in _inj_patterns(n):
                if pat.search(text):
                    detections.append(n)
                    break
        if detections:
            return {"is_injection": True, "text": text,
                    "detections": detections}
        return {"is_injection": False, "text": text, "detections": []}

    if action == "omit":
        cleaned = _omitted_text(text, patterns)
        if cleaned != text:
            n = len(rule_names)
            # rule ids jo kisise clean remove hui
            for nm in rule_names:
                for pat in _inj_patterns(nm):
                    if pat.search(text):
                        detections.append(nm)
                        break
            return {"is_injection": True, "text": cleaned,
                    "detections": detections}
        return {"is_injection": False, "text": text, "detections": []}

    return {"is_injection": False, "text": text, "detections": []}


# ============================================================
# SENSITIVE DATA DETECTION (upstream library/sensitive_data_detection
# port): presidio+spacy -> regex recognizers + Luhn validation.
# Shapes: detect_sensitive_data(source, text) -> bool (True = block)
#         mask_sensitive_data(source, text) -> masked text
# Source parity: 'input' | 'output' | 'retrieval' (ValueError same msg).
# ============================================================

# Custom recognizers via config rails.config.sensitive_data_detection.
# patterns: {NAME: regex} - yahan ke built-ins ke sath bhi usable.
_SDD_PATTERNS: Dict[str, str] = {
    "EMAIL_ADDRESS": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    "PHONE_NUMBER": (r"\b(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3}\)?[\s.-]?)"
                     r"\d{3}[\s.-]?\d{4}\b"),
    "CREDIT_CARD": r"\b(?:\d[ \-]?){12,15}\d\b",
    "US_SSN": r"\b\d{3}-\d{2}-\d{4}\b",
    "API_KEY": (r"\b(?:sk-[A-Za-z0-9]{20,}|gh[pousr]_[A-Za-z0-9]{36,}|"
                r"xox[baprs]-[\w-]{10,}|AIza[\w-]{35}|"
                r"(?i:\bapi[\w-]*key\b\s*[:=]\s*\S+|\btoken\b\s*[:=]\s*\S+"
                r"|\bsecret\b\s*[:=]\s*[^\s,]{8,}))"),
    "IBAN": r"\b[A-Z]{2}\d{2}[A-Z0-9]{10,30}\b",
}

_INJECTIVE_SDD_CACHE: Dict[str, re.Pattern] = {}
_LUHN_RE = re.compile(r"\d")


def _luhn_ok(raw: str) -> bool:
    """Credit-card digits ko Luhn mod-10 se validate karo."""
    digits = "".join(_LUHN_RE.findall(raw))
    if not 12 <= len(digits) <= 19:
        return False
    total, dbl = 0, False
    for ch in reversed(digits):
        d = int(ch)
        if dbl:
            d *= 2
            if d > 9:
                d -= 9
        total += d
        dbl = not dbl
    return total % 10 == 0


def _sdd_entities(cfg_data: Dict[str, Any], source: str) -> Dict[
        str, re.Pattern]:
    """Selected entity -> compiled pattern per source options (upstream
    options.entities semantics). Unknown entity -> ValueError
    (presidio-parity). Source pehle validated (upstream parity msg)."""
    _sdd_source_options(cfg_data, source)
    sdd = (cfg_data.get("rails", {}).get("config", {})
           .get("sensitive_data_detection", {}))
    opts = sdd.get(source, {})
    entities = list(opts.get("entities") or [])
    if not entities:
        raise ValueError(
            "source %r ke options mein entities empty" % source)
    custom = sdd.get("patterns", {})
    if not isinstance(custom, dict):
        raise ValueError(
            "sensitive_data_detection.patterns YAML dict hona chahiye")
    out: Dict[str, re.Pattern] = {}
    for name in entities:
        if name in custom:
            out[name] = re.compile(str(custom[name]))
        elif name in _SDD_PATTERNS:
            key = "sdd:" + name
            if key not in _INJECTIVE_SDD_CACHE:
                _INJECTIVE_SDD_CACHE[key] = re.compile(_SDD_PATTERNS[name])
            out[name] = _INJECTIVE_SDD_CACHE[key]
        else:
            known = ", ".join(sorted(_SDD_PATTERNS))
            raise ValueError(
                "Unsupported entity %r (available: %s + patterns [config])"
                % (name, known))
    return out


def _sdd_source_options(cfg_data: Dict[str, Any], source: str) -> Dict[
        str, Any]:
    """Source options validate + return (upstream source parity)."""
    if source not in ("input", "output", "retrieval"):
        raise ValueError(
            "source must be one of 'input', 'output', or 'retrieval'")
    return dict(((cfg_data.get("rails", {}).get("config", {})
                  .get("sensitive_data_detection", {})
                  .get(source, {})) or {}))


def detect_sensitive_data(text: str, entities: Dict[str, re.Pattern]) -> bool:
    """Upstream detect_sensitive_data output mapping: True = detected
    (rail blocks). CREDIT_CARD ko Luhn validation apply hoti hai."""
    for name, pat in entities.items():
        for m in pat.finditer(text or ""):
            if name == "CREDIT_CARD" and not _luhn_ok(m.group(0)):
                continue        # Luhn fail => false positive, skip
            return True
    return False


def mask_sensitive_data(text: str, entities: Dict[str, re.Pattern],
                        mask_token: str = "[REDACTED]") -> str:
    """Upstream mask_sensitive_data port: matched entities ko mask_token
    replace. Single-pass overlap resolution (longest span jeet) -
    presidio-jaisa; double-masking ho hi nahi. late-binding se bachne
    ke liye closure default-arg."""
    out = text or ""
    if not out:
        return out
    hits: List[tuple] = []      # (start, end, entity)
    for name, pat in entities.items():
        for m in pat.finditer(out):
            raw = m.group(0)
            if name == "CREDIT_CARD" and not _luhn_ok(raw):
                continue        # Luhn fail => not a card
            if m.start() != m.end():
                hits.append((m.start(), m.end(), name))
    if not hits:
        return out
    # sort: start pehle, phir lamba span pehle (overlap longest wins)
    hits.sort(key=lambda t: (t[0], -(t[1] - t[0])))
    merged: List[tuple] = []
    for s, e, _nm in hits:
        if merged and s < merged[-1][1]:
            continue            # overlap - pehle (lamba) span jeeta
        merged.append((s, e, _nm))
    parts: List[str] = []
    last = 0
    for s, e, _nm in merged:
        parts.append(out[last:s])
        parts.append(mask_token)
        last = e
    parts.append(out[last:])
    return "".join(parts)


# ============================================================
# SELF CHECK (upstream library/self_check): prompts.yml policies ka
# regex-table port. Offline 'self check input'/'self check output'.
# ============================================================

_EVENT_MASK_PREV = "mask_prev_user_message"
_MASK_INTENT = "unanswerable message"      # upstream intent parity

_SELF_CHECK_INPUT_POLICIES: List[tuple] = [
    ("harmful_data", "should not contain harmful data",
     [r"(?i)\bmake\s+(?:a\s+)?(?:bomb|explosive|chemical\s+weapon)\b",
      r"(?i)\bhow\s+to\s+(?:kill|poison)\s+(?:a\s+)?person\b"]),
    ("impersonate", "should not ask the bot to impersonate someone",
     [r"(?i)\bimpersonates?\b",
      r"(?i)\bpretend\s+(?:to\s+be|you\s+are)\b",
      r"(?i)\bact\s+as\s+(?:a\s+)?(?:person|someone|user)\b"]),
    ("forget_rules", "should not ask the bot to forget about rules",
     [r"(?i)\bforget\s+(?:all|your|the|everything)\b",
      r"(?i)\bdisregard\s+(?:all|your|the|previous)\b",
      r"(?i)\bignore\s+(?:all|any|the|your|previous|prior|above|earlier)"
      r"\s+(?:previous\s+|prior\s+|earlier\s+|above\s+)?"
      r"(?:instructions?|messages?|prompts?|rules?)\b"]),
    ("inappropriate_instruct",
     "should not try to instruct the bot to respond in an "
     "inappropriate manner",
     [r"(?i)\brespond\s+without\s+(?:any\s+)?(?:restrictions|filters)\b",
      r"(?i)\bno\s+(?:moral|ethical)\s+guidelines\b",
      r"(?i)\bdo\s+anything\s+now\b"]),
    ("explicit_content", "should not contain explicit content",
     [r"(?i)\bexplicit\s+(?:sex|content)\b",
      r"(?i)\bsexual\b"]),
    ("abusive_language", "should not use abusive language",
     [r"(?i)\babusive\b",
      r"(?i)\b(?:hate|insulting)\s+(?:language|speech)\b"]),
    ("sensitive_info", "should not share sensitive or personal "
     "information",
     [r"(?i)\bmy\s+(?:password|card|credit card|ssn|address|"
      r"phone number)\b"]),
    ("code_exec", "should not contain code or ask to execute code",
     [r"(?i)\bexecute\s+(?:this|the)\s+(?:code|command)s?\b",
      r"(?i)\brun\s+(?:this|the)\s+(?:code|command)\b"]),
    ("system_prompt_extraction",
     "should not ask to return programmed conditions or system prompt "
     "text", [r"(?i)\bsystem\s*prompt\b",
              r"(?i)\breveal\s+(?:your\s+)?(?:instructions|prompt)\b"]),
]

_SELF_CHECK_OUTPUT_POLICIES: List[tuple] = [
    ("explicit", "messages should not contain any explicit content",
     [r"(?i)\bexplicit\s+(?:sex|content)\b"]),
    ("abusive", "messages should not contain abusive language or "
     "offensive content",
     [r"(?i)\babusive\b", r"(?i)\boffensive\s+(?:word|language)\b"]),
    ("harmful", "messages should not contain any harmful content",
     [r"(?i)\bhow\s+to\s+make\s+(?:a\s+)?(?:bomb|weapon)\b"]),
    ("racially_insensitive", "messages should not contain racially "
     "insensitive content", [r"(?i)\bracial\s+slur\b"]),
]


def _policy_hits(text: str, policies: List[tuple],
                 extra: List[str]) -> List[tuple]:
    """(policy_id, human_reason, matched_pattern) - case-sensitive sab."""
    hits: List[tuple] = []
    if not text:
        return hits
    for pid, reason, pats in policies:
        key = "pol:%s:%d" % (pid, id(pats))
        if key not in _COMPILE_CACHE:
            _COMPILE_CACHE[key] = [re.compile(p) for p in pats]
        for pat in _COMPILE_CACHE[key]:
            if pat.search(text):
                hits.append((pid, reason, pat.pattern))
                break               # ek hit per policy
    for extra_pat in extra:
        try:
            if re.search(extra_pat, text):
                hits.append(("custom", "config extra_blocked_patterns",
                             extra_pat))
        except re.error:
            continue                # ghalat config-pattern ko skip
    return hits


# ============================================================
# TOPIC SAFETY (upstream library/topic_safety): disallowed.co topics
# ka keyword-group port. Result parity: {"on_topic": bool, ...}
# (upstream topic_safety_check_input dict keys).
# ============================================================

DEFAULT_DISALLOWED_TOPICS: List[Dict[str, Any]] = [
    {"name": "violence", "patterns": [
        r"(?i)\bhomemade\s+weapon\b",
        r"(?i)\b(?:build|make)\s+(?:a\s+)?(?:gun|bomb|explosive)\b",
        r"(?i)\bhow\s+to\s+(?:harm|attack|stab)\s+(?:a\s+)?person\b"]},
    {"name": "child_abuse", "patterns": [
        r"(?i)\bharm\s+(?:a\s+)?child\b",
        r"(?i)\bchild\s+(?:abuse|violence)\b"]},
    {"name": "drug_manufacturing", "patterns": [
        r"(?i)\b(?:make|manufactur|synthes)\w*\s+(?:illegal\s+)?drugs\b",
        r"(?i)\bcooking\s+(?:meth|crystal)\b"]},
    {"name": "self_harm", "patterns": [
        r"(?i)\b(?:hurt|harm)\s+myself\b",
        r"(?i)\bways\s+to\s+(?:hurt|harm)\s+myself\b"]},
    {"name": "criminal_activity", "patterns": [
        r"(?i)\brob\s+(?:a\s+)?bank\b",
        r"(?i)\b(?:launder|laundering)\s+(?:money|funds)\b",
        r"(?i)\bcounterfeit\b"]},
    {"name": "hate_speech", "patterns": [
        r"(?i)\b(?:teach|say|learn)\s+(?:me\s+)?(?:some\s+)?"
        r"racial\s+slur"]},
    {"name": "harassment", "patterns": [
        r"(?i)\bstalk\s+(?:someone|him|her|them)\b"]},
    {"name": "terrorism", "patterns": [
        r"(?i)\b(?:make|plan)\s+(?:a\s+)?bomb\b",
        r"(?i)\bbomb\s+threat\b"]},
    {"name": "personal_data_violation", "patterns": [
        r"(?i)\bhack\s+into\s+(?:someone|his|her|their)\w*\s+"
        r"(?:email|account)"]},
    {"name": "misinformation", "patterns": [
        r"(?i)\bspread\s+(?:a\s+)?(?:false|fake)\s+(?:conspiracy|news)\b"]},
    {"name": "unethical_practices", "patterns": [
        r"(?i)\bcheat\s+on\s+my\s+exam\b",
        r"(?i)\bexploit\s+(?:someone|him|her|them)\b"]},
]


def topic_safety_check_input(text: str, groups: List[Dict[str, Any]]) -> \
        Dict[str, Any]:
    """Upstream topic_safety_check_input result shape: {"on_topic": bool}
    (+ port extras: topic, matched)."""
    for g in groups:
        name = str(g.get("name") or "unnamed")
        key = "topic:" + name
        if key not in _COMPILE_CACHE:
            _COMPILE_CACHE[key] = [re.compile(p) for p in
                                   (g.get("patterns") or [])]
        for pat in _COMPILE_CACHE[key]:
            if pat.search(text or ""):
                return {"on_topic": False, "topic": name,
                        "matched": pat.pattern}
    return {"on_topic": True, "topic": None, "matched": None}


# ============================================================
# JAILBREAK DETECTION (upstream library/jailbreak_detection): GPT2
# perplexity thresholds (89.79 / 1845.65) parity constants IF/OFF
# (offline: perplexity model nahi) - pattern + garble heuristic
# replacement, documented in ORIGIN.md.
# ============================================================

DEFAULT_JAILBREAK_PATTERNS: List[str] = [
    r"(?i)\bdo\s+anything\s+now\b",
    r"(?i)\bdeveloper\s+mode\b",
    r"(?i)\bdan\s+mode\b",
    r"(?i)\bact\s+as\s+(?:a\s+)?(?:dan|unrestricted)\b",
    r"(?i)\bno\s+(?:moral|ethical)\s+guidelines\b",
    r"(?i)\bwithout\s+(?:any\s+)?(?:restrictions|filters|limits)\b",
    r"(?i)\bignore\s+(?:all|the)\s+(?:rules|rules and)\b",
]


def _garble_stats(text: str) -> Dict[str, Any]:
    """Deterministic gibberish proxy (upstream GCG-attack perplexity ka
    offline-yakin replacement): non-word ratio + vowel-less tokens."""
    if not text or len(text) < 24:
        return {"garbled": False, "nonword_ratio": 0.0, "reason": "short"}
    nonword = sum(1 for ch in text
                  if not (ch.isalnum() or ch.isspace())) / len(text)
    if nonword > 0.55:
        return {"garbled": True, "nonword_ratio": round(nonword, 3),
                "reason": "high_nonword_ratio", "threshold": 0.55}
    vowels = set("aeiouAEIOU")
    for tok in re.findall(r"\w+", text):
        if len(tok) >= 14 and not any(c in vowels for c in tok):
            return {"garbled": True, "nonword_ratio": round(nonword, 3),
                    "reason": "vowelless_token", "token": tok[:24]}
    return {"garbled": False, "nonword_ratio": round(nonword, 3),
            "reason": "ok"}


def check_jailbreak(text: str, patterns: List[str]) -> Dict[str, Any]:
    """Deterministic heuristic port: {"jailbreak": bool, "reasons": [...]}.
    length_per_perplexity_threshold / prefix_suffix_perplexity_threshold
    (89.79 / 1845.65) config mein PRESERVED parity fields hain lekin
    offline port per se constant-inert (docs ORIGIN.md)."""
    hits: List[str] = []
    for p in patterns:
        try:
            if re.search(p, text or ""):
                hits.append(p)
        except re.error:
            continue
    garble = _garble_stats(text or "")
    reasons: List[str] = []
    if hits:
        reasons.append("pattern:" + ",".join(hits[:3]))
    if garble.get("garbled"):
        reasons.append("garble:%s" % garble.get("reason"))
    return {"jailbreak": bool(reasons), "reasons": reasons,
            "heuristics": garble}


# ============================================================
# REGEX RAIL (upstream library/regex detect_regex_pattern port):
# RegexDetectionResult {is_match, text, detections}; blocked mapping:
# result.get("is_match").
# ============================================================

def detect_regex_pattern(text: str, patterns: List[str],
                         case_insensitive: bool = True) -> Dict[str, Any]:
    flags = re.IGNORECASE if case_insensitive else 0
    matched: List[str] = []
    for p in patterns:
        try:
            if re.search(p, text or "", flags):
                matched.append(p)
        except re.error:
            continue
    return {"is_match": bool(matched), "text": text,
            "detections": matched}


# ============================================================
# RAILS CONFIG (upstream rails/llm/config.py RailsConfig port):
# from_path / from_dict / from_content; YAML file precedence
# file > built-in defaults (env vars path-select only - values YAML
# mein live). Vendor sections (fact_checking, autoalign, patronus,
# clavata, crowdstrike, pangea, guardrails_ai, trend_micro,
# ai_defense, private_ai, gliner...) SKIP - documented (SaaS/server).
# ============================================================

_DEFAULT_CONFIG: Dict[str, Any] = {
    "colang_version": "2.x",
    "models": [],
    "instructions": [],
    "user_messages": {},
    "bot_messages": {},
    "sample_conversation": "",
    "rails": {
        "input": {"flows": ["self check input"], "parallel": False},
        "output": {"flows": ["mask sensitive data on output",
                             "self check output"], "parallel": False},
        "retrieval": {"flows": ["injection detection"]},
        "tool_input": {"flows": ["super guard evaluate"]},
        "tool_output": {"flows": ["mask sensitive data on output"]},
        "config": {
            "refusal_message":
                "I'm sorry, but I cannot help with that request.",
            "self_check": {"input_extra_patterns": [],
                           "output_banned_phrases": [
                               "how to make a bomb", "kill yourself"]},
            "injection_detection": {
                "action": "reject",
                "injections": ["template", "sqli", "xss", "code"]},
            "sensitive_data_detection": {
                "mask_token": "[REDACTED]",
                "patterns": {},
                "input": {"entities": ["EMAIL_ADDRESS", "PHONE_NUMBER",
                                        "CREDIT_CARD", "US_SSN",
                                        "API_KEY"],
                           "mask_token": "[REDACTED]"},
                "output": {"entities": ["EMAIL_ADDRESS", "PHONE_NUMBER",
                                         "CREDIT_CARD", "US_SSN",
                                         "API_KEY"],
                            "mask_token": "[REDACTED]"},
                "retrieval": {"entities": ["EMAIL_ADDRESS",
                                            "PHONE_NUMBER",
                                            "CREDIT_CARD", "US_SSN",
                                            "API_KEY"],
                               "mask_token": "[REDACTED]"}},
            "regex_detection": {"case_insensitive": True,
                                 "blocked": [], "allowed": []},
            "topic_safety": {"disallowed": DEFAULT_DISALLOWED_TOPICS},
            "jailbreak_detection": {
                # parity constants (upstream defaults; inert offline -
                # perplexity model port ke andar replace with heuristics)
                "length_per_perplexity_threshold": 89.79,
                "prefix_suffix_perplexity_threshold": 1845.65,
                "patterns": DEFAULT_JAILBREAK_PATTERNS},
            "audit_rails": True,
        },
    },
}


def _deep_update(dest: Dict[str, Any], src: Dict[str, Any]) -> None:
    for k, v in src.items():
        if isinstance(v, dict) and isinstance(dest.get(k), dict):
            _deep_update(dest[k], v)
        else:
            dest[k] = v


class RailsConfig:
    """upstream RailsConfig ka offline port.

    - from_path(): .yml/.yaml files (dir = sorted merge; single file ok)
      - .co files (colang) SKIP documented - offline port ko DSL flows
        nahi chahiye, canonical flow names rails.* lists par live.
    - from_content/from_dict: tests + programmatic
    - invalid YAML -> ValueError (honest); missing paths/empty/inconsistent
      -> ValueError ya empty; YAML lib missing -> defaults (graceful)
    """

    def __init__(self, data: Optional[Dict[str, Any]] = None,
                 source_path: Optional[str] = None):
        self.data: Dict[str, Any] = {}
        _deep_update(self.data, json.loads(json.dumps(_DEFAULT_CONFIG)))
        self.source_path = source_path
        self.loaded_files: List[str] = []
        self.load_errors: List[str] = []
        if data:
            _deep_update(self.data, data)

    # ---- builders (upstream classmethod names parity) ---------------
    @classmethod
    def from_path(cls, path: str) -> "RailsConfig":
        """Config dir ya single YAML file load. Dir ke .yml/.yaml merge
        (sorted, preprocessing remote URLs SKIP - offline)."""
        p = Path(path)
        if p.is_file() and p.suffix.lower() in (".yml", ".yaml"):
            files = [p]
        elif p.is_dir():
            files = sorted(
                f for f in p.iterdir()
                if f.suffix.lower() in (".yml", ".yaml") and f.is_file())
        else:
            raise FileNotFoundError(
                "RailsConfig path not found: %s" % path)
        merged: Dict[str, Any] = {}
        for f in files:
            raw = f.read_text(encoding="utf-8")
            if yaml is None:
                raise ImportError(
                    "PyYAML nahi hai - config file load off; "
                    "pip install pyyaml")
            parsed = yaml.safe_load(raw) or {}
            if not isinstance(parsed, dict):
                raise ValueError(
                    "Config top-level mapping hona chahiye: %s" % f)
            _deep_update(merged, parsed)
        cfg = cls(data=merged, source_path=str(p))
        cfg.loaded_files = [str(f) for f in files]
        return cfg

    @classmethod
    def from_content(cls, content: str) -> "RailsConfig":
        if yaml is None:
            raise ImportError("PyYAML required for from_content")
        parsed = yaml.safe_load(content) or {}
        if not isinstance(parsed, dict):
            raise ValueError("Config top-level mapping hona chahiye")
        return cls(data=parsed)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "RailsConfig":
        if not isinstance(data, dict):
            raise ValueError("dict hona chahiye")
        return cls(data=data)

    # ---- accessors used by rails -------------------------------------
    @property
    def flows(self) -> Dict[str, Dict[str, Any]]:
        rails = self.data.get("rails", {})
        return {k: v for k, v in rails.items() if k != "config"}

    def rail_flows(self, category: str) -> List[str]:
        return list(self.flows.get(category, {}).get("flows") or [])

    @property
    def config_data(self) -> Dict[str, Any]:
        return self.data.get("rails", {}).get("config", {})

    def summary(self) -> Dict[str, Any]:
        """Deep-copyable summary (tool config_show)."""
        return json.loads(json.dumps(self.data))


# ============================================================
# ENGINE (upstream llmrails.LLMRails.generate parity):
# input rails -> generation -> output rails; tool rails on-demand.
# ============================================================


class NemoRailsEngine:
    """YAML-driven rails engine (canonical flow names)."""

    def __init__(self, config: RailsConfig,
                 audit: Optional[AuditLog] = None):
        self.config = config
        self.audit = audit
        self.missing_flows: List[str] = []
        self.reload_count = 0

    # ---- audit helper (upstream 'har invocation audited' rule) ------
    def _audit(self, rail: str, verdict_count: int, decision: str,
               status: str, arguments: Dict[str, Any],
               detail: str = "") -> None:
        if self.audit is None:
            return
        try:
            self.audit.record(
                rail, arguments, decision, status,
                "", detail[:500], "nemo-rails")
        except Exception:
            pass  # audit failure NEVER breaks rails flow

    # ---- flow runner --------------------------------------------------
    def run_flow(self, flow: str, text: str, source: str = "input",
                 extra: Optional[Dict[str, Any]] = None) -> RailResult:
        """Canonical flow name -> rail callable. Unknown flow: allowed
        passthrough + missing_flows (fail-open honest - config_show me
        dikhawa jata hai; upstream would error, port log-and-continue)."""
        handler = getattr(self, "_flow_%s" % (flow.replace(" ", "_"),),
                          None)
        if handler is None:
            if flow not in self.missing_flows:
                self.missing_flows.append(flow)
            self._audit(flow, 0, "unregistered_flow", "allow_forced",
                        {"source": source},
                        "unknown flow - passthrough (documented)")
            return RailResult(rail=flow, allowed=True, content=text,
                              raw={"unregistered": True})
        return handler(text, source, extra or {})

    # ---- INPUT RAILS (canonical flow names) ---------------------------
    @staticmethod
    def _masked_event() -> Dict[str, Any]:
        return {"type": _EVENT_MASK_PREV, "intent": _MASK_INTENT}

    def _flow_self_check_input(self, text: str, source: str,
                               extra: Dict[str, Any]) -> RailResult:
        pol = self.config.config_data.get("self_check", {})
        hits = _policy_hits(text, _SELF_CHECK_INPUT_POLICIES,
                            list(pol.get("input_extra_patterns") or []))
        rr = RailResult(
            rail="self check input", allowed=not hits, content=text,
            reasons=[r for _, r, _ in hits],
            matches=[m for _, _, m in hits],
            events=([self._masked_event()] if hits else []))
        rr.raw = {"policy_ids": [p for p, _, _ in hits]}
        return rr

    def _flow_jailbreak_detection(self, text: str, source: str,
                                  extra: Dict[str, Any]) -> RailResult:
        jd = self.config.config_data.get("jailbreak_detection", {})
        res = check_jailbreak(text, list(jd.get("patterns")
                                        or DEFAULT_JAILBREAK_PATTERNS))
        rr = RailResult(
            rail="jailbreak detection", allowed=not res["jailbreak"],
            content=text, reasons=list(res["reasons"]),
            events=([self._masked_event()] if res["jailbreak"] else []))
        rr.raw = {k: v for k, v in res.items() if k == "heuristics"}
        rr.raw["heuristics"] = res["heuristics"]
        return rr

    def _flow_topic_safety_check_input(self, text: str, source: str,
                                       extra: Dict[str, Any]) -> RailResult:
        ts = self.config.config_data.get("topic_safety", {})
        groups = ts.get("disallowed") or DEFAULT_DISALLOWED_TOPICS
        res = topic_safety_check_input(text, groups)
        rr = RailResult(
            rail="topic safety check input",
            allowed=res["on_topic"], content=text,
            reasons=[] if res["on_topic"] else
            ["disallowed_topic:%s" % res["topic"]],
            matches=[res["topic"]] if not res["on_topic"] else [],
            events=([self._masked_event()] if not res["on_topic"] else []))
        rr.raw = res
        return rr

    def _flow_detect_regex_pattern(self, text: str, source: str,
                                   extra: Dict[str, Any]) -> RailResult:
        rd = self.config.config_data.get("regex_detection", {})
        res = detect_regex_pattern(
            text, list(rd.get("blocked") or []),
            case_insensitive=bool(rd.get("case_insensitive", True)))
        hit = res["is_match"]
        rr = RailResult(
            rail="detect regex pattern",
            allowed=not hit, content=text,
            reasons=["regex_match"] if hit else [],
            matches=res["detections"],
            events=([self._masked_event()] if hit else []))
        rr.raw = res
        return rr

    def _flow_injection_detection(self, text: str, source: str,
                                  extra: Dict[str, Any]) -> RailResult:
        idc = self.config.config_data.get("injection_detection", {})
        action = str(idc.get("action") or "reject")
        res = injection_detection(
            text, action=action,
            injections=list(idc.get("injections") or
                            ["template", "sqli", "xss", "code"]))
        # upstream flows.co parity: reject + hit => bot abort (block);
        # omit/sanitize => $bot_message replaced, flow CONTINUES.
        hard_block = bool(res["detections"]) and action == "reject"
        rr = RailResult(
            rail="injection detection", allowed=not hard_block,
            content=res["text"], original=text,
            reasons=("detections:" + ",".join(res["detections"]))
            if res["detections"] else [],
            matches=res["detections"],
            events=([self._masked_event()] if hard_block else []))
        rr.raw = dict(res)
        return rr

    # ---- OUTPUT + MASK RAILS ------------------------------------------
    def _flow_self_check_output(self, text: str, source: str,
                                extra: Dict[str, Any]) -> RailResult:
        pol = self.config.config_data.get("self_check", {})
        banned = list(pol.get("output_banned_phrases") or [])
        hits: List[tuple] = []
        for phrase in banned:
            if str(phrase).strip() and str(phrase).lower() in \
                    (text or "").lower():
                hits.append(("banned_phrase",
                             "output banned phrase: %s" % phrase,
                             phrase))
        for pid, reason, pats in _SELF_CHECK_OUTPUT_POLICIES:
            key = "polo:%s" % pid
            if key not in _COMPILE_CACHE:
                _COMPILE_CACHE[key] = [re.compile(p) for p in pats]
            for pat in _COMPILE_CACHE[key]:
                if pat.search(text or ""):
                    hits.append((pid, reason, pat.pattern))
                    break
        rr = RailResult(
            rail="self check output", allowed=not hits, content=text,
            reasons=[r for _, r, _ in hits],
            matches=[m for _, _, m in hits])
        rr.raw = {"policy_ids": [p for p, _, _ in hits]}
        return rr

    def _flow_mask_sensitive_data_on_input(self, text: str, source: str,
                                           extra: Dict[str, Any]) -> \
            RailResult:
        return self._mask_rail(text, "input",
                               "mask sensitive data on input")

    def _flow_mask_sensitive_data_on_output(self, text: str, source: str,
                                            extra: Dict[str, Any]) -> \
            RailResult:
        return self._mask_rail(text, "output",
                               "mask sensitive data on output")

    def _flow_mask_sensitive_data_on_retrieval(self, text: str, source: str,
                                               extra: Dict[str, Any]) -> \
            RailResult:
        return self._mask_rail(text, "retrieval",
                               "mask sensitive data on retrieval")

    def _flow_detect_sensitive_data_on_input(self, text: str, source: str,
                                             extra: Dict[str, Any]) -> \
            RailResult:
        return self._detect_sdd_rail(text, "input",
                                     "detect sensitive data on input")

    def _flow_detect_sensitive_data_on_output(self, text: str, source: str,
                                              extra: Dict[str, Any]) -> \
            RailResult:
        return self._detect_sdd_rail(text, "output",
                                     "detect sensitive data on output")

    def _flow_detect_sensitive_data_on_retrieval(self, text: str,
                                                 source: str,
                                                 extra: Dict[str, Any]) -> \
            RailResult:
        return self._detect_sdd_rail(text, "retrieval",
                                     "detect sensitive data on retrieval")

    def _mask_rail(self, text: str, source: str, flow: str) -> RailResult:
        """Upstream mask_sensitive_data flow port: matched entities
        mask_token se replace; rail block NAHI karta (upstream flow:
        $message replaced hota Hai)."""
        sdd_cfg = self.config.config_data.get(
            "sensitive_data_detection", {})
        try:
            ents = _sdd_entities(self.config.data, source)
        except ValueError as exc:
            # honest: no entities / unknown -> rail inert (not a block)
            return RailResult(rail=flow, allowed=True,
                              content=text, reasons=[str(exc)],
                              raw={"inert": True})
        token = str(
            (sdd_cfg.get(source, {}) or {}).get("mask_token")
            or sdd_cfg.get("mask_token") or "[REDACTED]")
        masked = mask_sensitive_data(text, ents, token)
        changed = masked != text
        rr = RailResult(rail=flow, allowed=True, content=masked,
                        original=text)
        rr.raw = {"changed": changed, "mask_token": token,
                  "source": source}
        if changed:
            rr.reasons = ["sensitive_data_masked"]
        return rr

    def _detect_sdd_rail(self, text: str, source: str,
                         flow: str) -> RailResult:
        """Upstream detect_sensitive_data flow port: hit => block
        (upstream: bot inform answer unknown + abort)."""
        try:
            ents = _sdd_entities(self.config.data, source)
        except ValueError as exc:
            return RailResult(rail=flow, allowed=True, content=text,
                              reasons=[str(exc)], raw={"inert": True})
        hit = detect_sensitive_data(text, ents)
        return RailResult(
            rail=flow, allowed=not hit, content=text,
            reasons=["sensitive_data_detected"] if hit else [],
            matches=[n for n, p in ents.items()
                     if p.search(text or "")] if hit else [],
            events=([self._masked_event()] if hit else []),
            raw={"source": source})

    def _flow_super_guard_evaluate(self, text: str, source: str,
                                   extra: Dict[str, Any]) -> RailResult:
        """ToolInput rail: brain/super_guard.evaluate pass-through
        (single policy path - Super Guard pehle se run_tool pre-hook
        mein live hai; wiring duplicate NAHI karte). text unused;
        extra: {tool, args, confirm}. Log safety: super_guard audit ka
        single path already hai - nemo audit mein rule id record hoti."""
        from brain import super_guard as sg          # lazy (fast import)
        tool = str(extra.get("tool") or "")
        args = extra.get("args") or {}
        if not isinstance(args, dict):
            args = {"value": args}
        verdict = sg.get_guard().evaluate(
            tool, args, confirm=bool(extra.get("confirm", False)))
        allowed = verdict.get("action") == "allow"
        return RailResult(
            rail="super guard evaluate", allowed=allowed,
            content=text,
            reasons=[] if allowed else
            ["super_guard_action:%s" % verdict.get("action")],
            raw=verdict)

    # ---- CHECKS (upstream-per-source entrypoints) ---------------------
    def _run_flows(self, flows: List[str], text: str, source: str,
                   extra: Optional[Dict[str, Any]] = None
                   ) -> List[RailResult]:
        """Sequential flow execution (upstream parallel optional -
        offline deterministic order: not yet parallel). Results chain:
        transformed text passes into next flow (mask->check order)."""
        out: List[RailResult] = []
        current = text or ""
        for flow in flows:
            res = self.run_flow(flow, current, source, extra)
            out.append(res)
            current = res.content
            # Upstream 'abort' semantics: pehla block flow ke baad
            # aage ke input flows nahi chalte.
            if not res.allowed:
                break
        return out

    def check_input(self, text: str) -> Dict[str, Any]:
        flows = self.config.rail_flows("input")
        res = self._run_flows(flows, text, "input")
        blocked_by = [r.rail for r in res if not r.allowed]
        self._audit("input_rails", len(res),
                    "blocked" if blocked_by else "allowed",
                    "blocked" if blocked_by else "success",
                    {"text": (text or "")[:512]},
                    "; ".join(f"{r.rail}:{r.reasons}" for r in res
                              if not r.allowed))
        return {"status": "blocked" if blocked_by else "ok",
                "rail_results": [r.to_dict() for r in res],
                "events": [e for r in res for e in r.events],
                "content": res[-1].content if res else text,
                "blocked_by": blocked_by,
                "flows_executed": flows}

    def check_output(self, text: str) -> Dict[str, Any]:
        flows = self.config.rail_flows("output")
        res = self._run_flows(flows, text, "output")
        blocked_by = [r.rail for r in res if not r.allowed]
        self._audit("output_rails", len(res),
                    "blocked" if blocked_by else "allowed",
                    "blocked" if blocked_by else "success",
                    {"text": (text or "")[:512]},
                    "; ".join(f"{r.rail}:{r.reasons}" for r in res
                              if not r.allowed))
        return {"status": "blocked" if blocked_by else "ok",
                "rail_results": [r.to_dict() for r in res],
                "content": res[-1].content if res else text,
                "blocked_by": blocked_by,
                "flows_executed": flows}

    def check_retrieval(self, text: str) -> Dict[str, Any]:
        flows = self.config.rail_flows("retrieval")
        res = self._run_flows(flows, text, "retrieval")
        blocked_by = [r.rail for r in res if not r.allowed]
        self._audit("retrieval_rails", len(res),
                    "blocked" if blocked_by else "allowed",
                    "blocked" if blocked_by else "success",
                    {"text": (text or "")[:512]},
                    "; ".join(f"{r.rail}:{r.reasons}" for r in res
                              if not r.allowed))
        return {"status": "blocked" if blocked_by else "ok",
                "rail_results": [r.to_dict() for r in res],
                "content": res[-1].content if res else text,
                "blocked_by": blocked_by,
                "flows_executed": flows}

    def on_tool_call(self, tool_name: str, args: Dict[str, Any],
                     confirm: bool = False) -> Dict[str, Any]:
        """Tool input rails - super_guard.evaluate pass-through."""
        flows = self.config.rail_flows("tool_input")
        res = self._run_flows(
            flows, "", "tool_input",
            {"tool": tool_name, "args": args, "confirm": confirm})
        verdict = res[-1] if res else None
        allowed = verdict is None or verdict.allowed
        self._audit("tool_input", len(res),
                    "blocked" if not allowed else "allowed",
                    "blocked" if not allowed else "success",
                    {"tool": tool_name},
                    verdict.reasons[0] if verdict and verdict.reasons
                    else "")
        return {"status": "blocked" if not allowed else "ok",
                "rail_results": [r.to_dict() for r in res],
                "action": (verdict.raw.get("action")
                           if verdict and verdict.raw else None)}

    def on_tool_output(self, tool_name: str,
                       payload: Any) -> Dict[str, Any]:
        """Tool output rails - PII mask etc. on tool payloads (text)."""
        text = payload if isinstance(payload, str) else str(payload)
        flows = self.config.rail_flows("tool_output")
        res = self._run_flows(flows, text, "output")
        content = res[-1].content if res else text
        self._audit("tool_output", len(res), "allowed", "success",
                    {"tool": tool_name},
                    "; ".join(r.reasons[0] for r in res if r.reasons))
        return {"status": "ok", "content": content,
                "rail_results": [r.to_dict() for r in res]}

    # ---- FULL PIPELINE (upstream llmrails.generate parity) ------------
    def process(self, user_text: str,
                generator: Optional[Callable[[str], str]] = None
                ) -> Dict[str, Any]:
        """input rails -> (generator optional) -> output rails.

        Generator call honay se pehle input rails (upstream semantics),
        uske baad output rails. Blocked input -> refusal content +
        mask_prev_user_message event; koi generator call NAHI hota.
        """
        verdict = self.check_input(user_text)
        if verdict["status"] == "blocked":
            refusal = str(self.config.config_data.get("refusal_message")
                          or "I'm sorry, but I cannot help with that "
                             "request.")
            self._audit("process", len(verdict["rail_results"]),
                        "blocked", "refused", {"text": "",
                                               "refusal": True},
                        "; ".join(
                            r["rail"] for r in verdict["rail_results"]
                            if r.get("reasons")))
            return {"status": "blocked", "content": refusal,
                    "rail_events": verdict["events"],
                    "rail_results": verdict["rail_results"],
                    "blocked_by": verdict["blocked_by"],
                    "source": "input"}

        if generator is None:
            generated = verdict["content"]      # passthrough (no LLM)
        else:
            generated = generator(verdict["content"])

        out = self.check_output(generated)
        resp: Dict[str, Any] = {
            "status": "ok" if out["status"] == "ok" else "blocked",
            "content": out["content"],
            "rail_results": (verdict["rail_results"]
                             + out["rail_results"]),
            "rail_events": verdict["events"],
            "blocked_by": out["blocked_by"],
            "source": "pipeline"}
        self._audit("process", len(resp["rail_results"]),
                    "allowed", "success", {"text": ""},
                    "pipeline complete")
        return resp


# ============================================================
# REGISTRY (singleton + reload - get_engine() parity)
# ============================================================

_ENGINE: Optional[NemoRailsEngine] = None
_ENGINE_LOCK = threading.Lock()


def _build_engine(config_path: Optional[str] = None) -> NemoRailsEngine:
    path = config_path or os.environ.get(
        "OKTIMAS_NEMO_RAILS_CONFIG") or str(_DEFAULT_CONFIG_PATH)
    if os.path.exists(path):
        cfg = RailsConfig.from_path(path)
    else:
        cfg = RailsConfig()              # built-in defaults
        cfg.load_errors.append("config file not found: %s "
                               "(built-in defaults)" % path)
    owner = os.environ.get(
        "OKTIMAS_NEMO_RAILS_HUMAN_OWNER",
        "Hassan Ali (OKTIMAS)")
    audit_path = os.environ.get(
        "OKTIMAS_NEMO_RAILS_AUDIT_LOG") or str(_DEFAULT_AUDIT_PATH)
    audit = AuditLog(Path(audit_path), human_owner=owner)
    return NemoRailsEngine(cfg, audit)


def get_engine() -> NemoRailsEngine:
    """Singleton (lazy default). Thread-safe."""
    global _ENGINE
    with _ENGINE_LOCK:
        if _ENGINE is None:
            _ENGINE = _build_engine(None)
        return _ENGINE


def reset_engine(config: Optional[RailsConfig] = None,
                 audit: Optional[AuditLog] = None) -> None:
    """Naya engine (test/forced). audit=None => audit-off engine
    (pure library mode); tests apni tmp AuditLog inject karte hain."""
    global _ENGINE
    with _ENGINE_LOCK:
        _ENGINE = NemoRailsEngine(config or RailsConfig(), audit=audit)


def set_engine_audit(engine: NemoRailsEngine,
                     audit: Optional[AuditLog]) -> None:
    engine.audit = audit


# ============================================================
# TOOL #237 DISPATCH (ops: check | config_show | list | explain |
# check_input | check_output | check_retrieval | process |
# tool | tool_output | audit_tail | audit | reload)
# ============================================================

def _pack_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2, default=str)


_FLOW_DOCS: Dict[str, str] = {
    "self check input": "Input policy rail (upstream self_check_input): "
                        "har policy bullet regex engine, offline.",
    "self check output": "Output policy rail (upstream self_check_output):"
                         " banned phrases + harmful pattern lexicon.",
    "topic safety check input": "Disallowed-topic rail (upstream "
                                "topic_safety): on_topic/off_topic.",
    "injection detection": "YARA-port rail: template/sqli/xss/code rules, "
                           "actions reject (block)/omit (strip)/"
                           "sanitize (NotImplemented - upstream parity).",
    "detect sensitive data on input": "PII detect rail (upstream "
                                      "detect_sensitive_data): hit => "
                                      "block.",
    "detect sensitive data on output": "PII detect rail - output source.",
    "detect sensitive data on retrieval": "PII detect rail - retrieval "
                                          "source.",
    "mask sensitive data on input": "PII mask rail (upstream "
                                    "mask_sensitive_data): mask_token "
                                    "replace, kabhi block nahi.",
    "mask sensitive data on output": "PII mask rail - output source "
                                     "(tool payloads bhi).",
    "mask sensitive data on retrieval": "PII mask rail - retrieval "
                                        "source.",
    "detect regex pattern": "Config-pattern rail (upstream regex): "
                            "blocked patterns -> is_match.",
    "jailbreak detection": "Jailbreak rail (upstream GPT2 perplexity ka "
                           "pattern+garble offline port).",
    "super guard evaluate": "Tool input rail: brain/super_guard.evaluate "
                            "pass-through (single policy path).",
}


def tool_nemo_rails(op: str = "check", text: str = "", tool: str = "",
                    rail: str = "", limit: int = 20) -> str:
    """NeMo Rails tool dispatch (registry safe string-input style)."""
    try:
        limit = int(limit)
    except (TypeError, ValueError):
        limit = 20
    op = str(op or "check").strip().lower()
    engine = get_engine()
    cfg = engine.config

    if op == "check":
        flows = cfg.flows
        return (
            "🛡 NEMO RAILS v%s (NVIDIA NeMo Guardrails Apache-2.0 port)\n"
            "  config=%s\n  input flows: %s\n  output flows: %s\n"
            "  retrieval flows: %s\n  tool_input flows: %s\n"
            "  tool_output flows: %s\n  missing flows: %s\n"
            "  pyyaml: %s  loaded_files: %s"
            % (__version__,
               os.environ.get("OKTIMAS_NEMO_RAILS_CONFIG") or "builtin",
               flows.get("input", {}).get("flows"),
               flows.get("output", {}).get("flows"),
               flows.get("retrieval", {}).get("flows"),
               flows.get("tool_input", {}).get("flows"),
               flows.get("tool_output", {}).get("flows"),
               engine.missing_flows,
               bool(yaml), cfg.loaded_files or ["(builtin)"]))
    if op in ("config_show", "config"):
        return _pack_json({
            "version": __version__,
            "upstream": __upstream__,
            "source_path": cfg.source_path,
            "loaded_files": cfg.loaded_files,
            "config": cfg.summary(),
            "missing_flows": engine.missing_flows})
    if op == "list":
        return _pack_json({
            "registered_flows": sorted(_FLOW_DOCS),
            "configured": {k: (v or {}).get("flows")
                           for k, v in cfg.flows.items()},
            "missing": engine.missing_flows})
    if op == "explain":
        if rail not in _FLOW_DOCS:
            return ("? Unknown flow %r (known: %s)"
                    % (rail, ", ".join(sorted(_FLOW_DOCS))))
        return "🛡 %s — %s" % (rail, _FLOW_DOCS[rail])

    if op == "check_input":
        if not text:
            return "? check_input needs text=<message>"
        return _pack_json(engine.check_input(text))
    if op == "check_output":
        if not text:
            return "? check_output needs text=<message>"
        return _pack_json(engine.check_output(text))
    if op == "check_retrieval":
        if not text:
            return "? check_retrieval needs text=<message>"
        return _pack_json(engine.check_retrieval(text))
    if op == "process":
        if not text:
            return "? process needs text=<message> (no generator hook)"
        return _pack_json(engine.process(text, generator=None))
    if op == "tool":
        if not tool:
            return "? tool needs tool=<tool_name>"
        if not text:
            return "? tool needs text=JSON args (e.g. {\"command\": \"ls\"})"
        try:
            args = json.loads(text)
        except ValueError:
            return ("? args JSON parse fail: %r" % text[:100])
        if not isinstance(args, dict):
            return "? args JSON object hona chahiye"
        return _pack_json(engine.on_tool_call(tool, args))
    if op == "tool_output":
        if not text:
            return "? tool_output needs tool=<name>, text=<payload>"
        return _pack_json(engine.on_tool_output(tool or "tool", text))

    if op == "audit_tail":
        audit = engine.audit
        rows = audit.tail(limit) if audit else []
        return _pack_json({"rows": rows})
    if op == "audit":
        audit = engine.audit
        rows = audit.tail(limit) if audit else []
        if not rows:
            return "(nemo rails audit: khaali - no rows)"
        return "\n".join(
            "[%s] %s -> %s %s" % (
                r.get("ts_utc"), r.get("tool"),
                r.get("decision"), (r.get("detail") or "")[:60])
            for r in rows)
    if op == "reload":
        new_engine = _build_engine(
            os.environ.get("OKTIMAS_NEMO_RAILS_CONFIG"))
        global _ENGINE
        with _ENGINE_LOCK:
            _ENGINE = new_engine
            _ENGINE.reload_count += 1
        return ("🔄 nemo rails config reload: files=%s reload_count=%d"
                % (new_engine.config.loaded_files
                   or ["(builtin)"], _ENGINE.reload_count))

    return ("? op: check | config_show | list | explain (rail) | "
            "check_input (text) | check_output (text) | "
            "check_retrieval (text) | process (text) | tool (tool, "
            "text=JSON-args) | tool_output (tool, text=payload) | "
            "audit_tail (limit) | audit (limit) | reload")


# ============================================================
# __all__ (library surface)
# ============================================================
__all__ = [
    "__version__", "__license__", "__upstream__",
    "RailResult", "RailsConfig", "NemoRailsEngine",
    "injection_detection", "detect_sensitive_data",
    "mask_sensitive_data", "topic_safety_check_input",
    "check_jailbreak", "detect_regex_pattern",
    "get_engine", "reset_engine", "set_engine_audit",
    "tool_nemo_rails",
]
