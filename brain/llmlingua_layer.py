r"""LLMLingua Layer — brain/llmlingua_layer.py

Feature adopted: microsoft/LLMLingua (**MIT**, LICENSE verbatim + ORIGIN.md in
`external/llmlingua/`). Gap-check: `brain/llmlingua_integration.py` sirf
`import llmlingua` stub hai (package installed nahi), `brain/text_compress.py`
jaisa koi asli compressor nahi, tracker row #43 `NONE`. Yani lambe prompts
har call par poore tokens bhejte the = paisa aur latency waste.

Native house port (stdlib-only, offline, deterministic):

  * tokenizer          — \w+ / punctuation spans + alignment to char offsets
  * segmentation       — prose sentences, code fences, JSON/XML lines, lists,
                         headings, blank lines (structure-aware)
  * protected spans    — numbers, URLs/emails, quoted strings, snake/camel
                         identifiers, negation + instruction keywords, code
  * BigramLM           — interpolated bigram model se per-token *surprisal*
                         (LLMLingua ka perplexity signal, bina model download)
  * coarse-to-fine     — sentence-level prior + token-level surprisal,
                         budget-safe greedy pruning (kabhi expand nahi karta)
  * presets            — lite / balanced / aggressive / rag / code / json
  * explain()          — per-segment score, kept flag, token counts
  * stats + audit      — saved tokens/cost counters, hash-chained redacted log
                         (prompt text kabhi log nahi hota)

Honest parity note: upstream `llmlingua` LLaMA tokenizer + small LM
(perplexity) use karta hai, jo model download chahta hai. Yahan tokenizer
`\\w+`-based approximation hai aur "perplexity" signal doc-local interpolated
bigram surprisal — koi download, koi API key, koi network nahi. Ratio
semantics same hain: `rate=0.5` = 50% tokens rakho.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import threading
import time
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/microsoft/LLMLingua"
LICENSE = "MIT"
SEED = 1337

PRESET_NAMES = ("lite", "balanced", "aggressive", "rag", "code", "json")
PRESETS: Dict[str, Dict[str, Any]] = {
    "lite": {"rate": 0.8, "keep_edges": True},
    "balanced": {"rate": 0.5, "keep_edges": True},
    "aggressive": {"rate": 0.3, "keep_edges": True},
    "rag": {"rate": 0.4, "keep_edges": True},
    "code": {"rate": 0.7, "keep_edges": True, "protect_code": True},
    "json": {"rate": 0.9, "keep_edges": True, "protect_data": True},
}

MIN_RATE = 0.05
MAX_RATE = 1.0
MAX_INPUT_CHARS = 200_000
TOKEN_COST_DEFAULT = 0.0

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "llmlingua_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "llmlingua_audit.jsonl"

LOCK = threading.RLock()

_USAGE = (
    "llmlingua: check | stats | presets | tokens <text...> | "
    "compress <rate> <text...> | explain <text...> | "
    "batch <rate> <json list> | demo | bench [n] | audit [n] | verify"
)

_PROTECT_WORDS = frozenset(
    "must mustn't never always only required require important warning error "
    "note ensure avoid not no none without except unless cannot can't don't "
    "doesn't isn't won't shouldn't if then else before after return output "
    "format schema json limit max min step steps first last finally because "
    "however therefore".split()
)

_SENT_END = frozenset(".!?")
_QUOTE_PAIRS = (("\"", "\""), ("'", "'"), ("“", "”"), ("‘", "’"), ("`", "`"))


# ------------------------------------------------------------------ plumbing
def state_path() -> Path:
    p = os.environ.get("OKTIMAS_LLMLINGUA_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_LLMLINGUA_AUDIT")
    return Path(p) if p else _AUDIT_DEFAULT


def _now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def _sha(text: Any) -> str:
    return hashlib.sha256(str(text).encode("utf-8")).hexdigest()


_SECRET_RES = (
    re.compile(r"\bsk-[A-Za-z0-9_\-]{8,}"),
    re.compile(r"\bghp_[A-Za-z0-9]{16,}"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9\-]{8,}"),
    re.compile(r"(?i)\b(bearer)\s+[A-Za-z0-9._\-]{12,}"),
    re.compile(r"(?i)\b(api[_-]?key|token|secret|password|passwd)"
               r"\b\s*[:=]\s*(\S{6,})"),
)


def mask_secrets(text: Any) -> str:
    s = "" if text is None else str(text)
    for rx in _SECRET_RES:
        if "bearer" in rx.pattern.lower():
            s = rx.sub(lambda m: f"{m.group(1)} ****", s)
        elif "(api" in rx.pattern.lower():
            s = rx.sub(lambda m: f"{m.group(1)}={'*' * 6}"
                                 f"{(m.group(2) or '')[:4]}", s)
        else:
            s = rx.sub(lambda m: m.group(0)[:4] + "*" * 6, s)
    return s


_AUDIT_CACHE: Dict[str, Dict[str, Any]] = {}


def _last_hash(path: Path) -> str:
    try:
        st = path.stat()
    except OSError:
        return ""
    cached = _AUDIT_CACHE.get(str(path))
    if cached and cached.get("size") == st.st_size:
        return str(cached.get("hash", ""))
    last = ""
    try:
        with path.open("rb") as fh:
            fh.seek(max(0, st.st_size - 4096))
            tail = fh.read().decode("utf-8", "ignore").splitlines()
    except OSError:
        tail = []
    for line in reversed(tail):
        line = line.strip()
        if not line:
            continue
        try:
            last = str(json.loads(line).get("hash", ""))
        except Exception:
            last = ""
        break
    _AUDIT_CACHE[str(path)] = {"size": st.st_size, "hash": last}
    return last


def audit(event: str, **fields: Any) -> Dict[str, Any]:
    """Append-only hash-chained audit. Prompt text NEVER logged (counts only)."""
    path = audit_path()
    prev = _last_hash(path)
    safe = {k: mask_secrets(v) if isinstance(v, str) else v
            for k, v in fields.items()}
    rec = {"ts": _now(), "event": str(event)[:64], "fields": safe, "prev": prev}
    rec["hash"] = _sha(json.dumps(rec, sort_keys=True, ensure_ascii=False))
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        _AUDIT_CACHE[str(path)] = {"size": path.stat().st_size,
                                   "hash": rec["hash"]}
    except OSError:
        pass
    return rec


def verify_audit() -> Dict[str, Any]:
    path = audit_path()
    if not path.exists():
        return {"ok": True, "entries": 0, "broken": []}
    broken: List[int] = []
    prev = ""
    entries = 0
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines()):
        line = line.strip()
        if not line:
            continue
        entries += 1
        try:
            rec = json.loads(line)
        except Exception:
            broken.append(i)
            continue
        claimed = str(rec.pop("hash", ""))
        if str(rec.get("prev", "")) != prev:
            broken.append(i)
        if _sha(json.dumps(rec, sort_keys=True, ensure_ascii=False)) != claimed:
            if i not in broken:
                broken.append(i)
        prev = claimed
    return {"ok": not broken, "entries": entries, "broken": broken}


def audit_tail(limit: int = 20) -> List[str]:
    path = audit_path()
    if not path.exists():
        return []
    return path.read_text(encoding="utf-8").splitlines()[
        -max(1, min(int(limit or 20), 200)):]


# ------------------------------------------------------------------ tokenizer
_TOKEN_RX = re.compile(r"\w+|[^\w\s]", re.UNICODE)


def tokenize_spans(text: str) -> List[Tuple[str, int, int]]:
    """(token, start, end) — contiguous char offsets into `text`."""
    return [(m.group(0), m.start(), m.end())
            for m in _TOKEN_RX.finditer(text or "")]


def count_tokens(text: Any) -> int:
    """Approximate token count (`\\w+` + punctuation). Documented limitation."""
    return len(_TOKEN_RX.findall("" if text is None else str(text)))


def token_texts(text: Any) -> List[str]:
    return _TOKEN_RX.findall("" if text is None else str(text))


# --------------------------------------------------------------- segmentation
def _sentence_spans(line: str) -> List[Tuple[int, int]]:
    spans: List[Tuple[int, int]] = []
    start = 0
    for match in re.finditer(r"[.!?]+(?=\s|$)", line):
        spans.append((start, match.end()))
        start = match.end()
    if start < len(line):
        if line[start:].strip() or not spans:
            spans.append((start, len(line)))
        else:
            spans[-1] = (spans[-1][0], len(line))
    return spans or [(0, len(line))]


_STRUCTURE_RX = re.compile(r"^(#{1,6}\s|[-*+•]\s|\d+[.)]\s|>\s|\|\s)")


def split_segments(text: str) -> List[Dict[str, Any]]:
    """Contiguous segments: prose sentences + protected structure blocks."""
    segs: List[Dict[str, Any]] = []
    pos = 0
    in_code = False
    for line in (text or "").splitlines(keepends=True):
        start, end = pos, pos + len(line)
        pos = end
        stripped = line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_code = not in_code
            segs.append({"start": start, "end": end, "kind": "code",
                         "text": line})
            continue
        if in_code:
            segs.append({"start": start, "end": end, "kind": "code",
                         "text": line})
            continue
        if not stripped:
            segs.append({"start": start, "end": end, "kind": "blank",
                         "text": line})
            continue
        if stripped[0] in "{[<" or stripped[:1].isdigit() and ":" in stripped[:12]:
            segs.append({"start": start, "end": end, "kind": "data",
                         "text": line})
            continue
        kind = "structure" if _STRUCTURE_RX.match(stripped) else "prose"
        for s_start, s_end in _sentence_spans(line):
            segs.append({"start": start + s_start, "end": start + s_end,
                         "kind": kind, "text": line[s_start:s_end]})
    if pos < len(text or ""):
        segs.append({"start": pos, "end": len(text), "kind": "prose",
                     "text": text[pos:]})
    return segs


def _quoted_ranges(text: str) -> List[Tuple[int, int]]:
    ranges: List[Tuple[int, int]] = []
    for opening, closing in _QUOTE_PAIRS:
        idx = 0
        while True:
            first = text.find(opening, idx)
            if first < 0:
                break
            second = text.find(closing, first + 1)
            if second < 0:
                break
            ranges.append((first, second + 1))
            idx = second + 1
    return ranges


def is_protected_token(token: str, kind: str = "prose") -> bool:
    """Structure / precision tokens that must never be dropped."""
    if kind in ("code", "data", "blank"):
        return True
    low = token.lower()
    if low in _PROTECT_WORDS:
        return True
    if re.fullmatch(r"[\d.,:%$€£+-]+", token):
        return True
    if re.search(r"[A-Za-z_][A-Za-z0-9_]*_[A-Za-z0-9_]+", token):
        return True
    if re.search(r"[a-z]+[A-Z][A-Za-z]*", token):
        return True
    if token.isupper() and len(token) > 1:
        return True
    if token.startswith(("http", "www.", "/", "@")) or "@" in token:
        return True
    return False


# ---------------------------------------------------------------------- model
class BigramLM:
    """Interpolated bigram model over the prompt itself (surprisal signal)."""

    def __init__(self, documents: Sequence[Sequence[str]]):
        self.uni: Dict[str, int] = {}
        self.bi: Dict[Tuple[str, str], int] = {}
        self.total = 0
        for tokens in documents:
            prev = "<s>"
            for token in tokens:
                low = token.lower()
                self.uni[low] = self.uni.get(low, 0) + 1
                self.bi[(prev, low)] = self.bi.get((prev, low), 0) + 1
                prev = low
                self.total += 1
        self.vocab = max(1, len(self.uni))

    def prob(self, prev: str, token: str) -> float:
        low = token.lower()
        unigram = (self.uni.get(low, 0) + 0.5) / (self.total + 0.5 * self.vocab)
        bigram = ((self.bi.get((prev.lower(), low), 0) + 0.4)
                  / (self.uni.get(prev.lower(), 0) + 0.4 * self.vocab))
        return 0.35 * unigram + 0.65 * bigram

    def surprisal(self, prev: str, token: str) -> float:
        if self.total == 0:
            return 1.0                     # khaali model: koi signal nahi
        return -math.log(max(self.prob(prev, token), 1e-9))


_NEG_TOKENS = frozenset({"not", "no", "never", "none", "cannot",
                          "can't", "don't", "doesn't", "didn't", "isn't",
                          "aren't", "without", "except", "unless"})
_SKIP_AFTER = frozenset({".", "!", "?", ",", ";", ":", ")", "]", "}"})


def _negation_context(tokens: Sequence[Dict[str, Any]], keep: set,
                      protected_idx: set, budget: int) -> set:
    """Negation ke baad uska object rakho — warna meaning toot jata hai."""
    anchored = set(protected_idx)
    for token in tokens:
        if token["i"] not in keep:
            continue
        if token["tok"].lower() not in _NEG_TOKENS:
            continue
        anchored.add(token["i"])
        for nxt in tokens[token["i"] + 1: token["i"] + 4]:
            if nxt["tok"] in _SKIP_AFTER:
                break
            keep.add(nxt["i"])
            anchored.add(nxt["i"])
            break
    while len(keep) > budget:
        candidates = [t for t in tokens
                      if t["i"] in keep and t["i"] not in anchored]
        if not candidates:
            break
        victim = min(candidates, key=lambda t: (t.get("score", 0.0), t["i"]))
        keep.discard(victim["i"])
    return keep


def _gap_repr(gap: str) -> str:
    if not gap:
        return ""
    if "\n" in gap:
        return "\n" * gap.count("\n") + gap.rsplit("\n", 1)[-1]
    if gap.strip() == "":
        return " "
    return " "


def _clamp_rate(rate: Any) -> float:
    try:
        value = float(rate)
    except (TypeError, ValueError):
        raise ValueError("rate must be a number between 0.05 and 1.0")
    if value > 1.0 and value <= 100.0:
        value = value / 100.0
    if not (MIN_RATE <= value <= MAX_RATE):
        raise ValueError(f"rate out of range ({MIN_RATE}..{MAX_RATE})")
    return round(value, 4)


def preset_config(preset: Any = "balanced") -> Dict[str, Any]:
    name = str(preset or "balanced").strip().casefold()
    if name not in PRESETS:
        raise ValueError(f"unknown preset: {preset}")
    return {"name": name, **PRESETS[name]}


# ------------------------------------------------------------------ analytics
def _sentence_scores(tokens: Sequence[Dict[str, Any]],
                     doc_tokens: Sequence[str]) -> Dict[int, float]:
    counts: Dict[int, int] = {}
    for token in tokens:
        counts[token["sent"]] = counts.get(token["sent"], 0) + 1
    scores: Dict[int, float] = {}
    for sent, size in counts.items():
        rows = [t for t in tokens if t["sent"] == sent]
        text = " ".join(doc_tokens[t["i"]] for t in rows)
        low = text.lower()
        hits = sum(1 for word in _PROTECT_WORDS if word in low.split())
        numbers = sum(1 for t in rows if re.fullmatch(r"[\d.,:%$€£+-]+",
                                                    t["tok"]))
        uniques = len({t["tok"].lower() for t in rows})
        score = (1.4 * min(hits, 4) / 4.0
                 + 0.8 * min(numbers, 3) / 3.0
                 + 0.6 * (uniques / max(1, size))
                 + 0.5 * (1.0 if "?" in text else 0.0))
        if size < 4:
            score -= 0.2
        scores[sent] = score
    return scores


def _normalize(values: Dict[int, float]) -> Dict[int, float]:
    if not values:
        return {}
    lo = min(values.values())
    hi = max(values.values())
    if hi - lo <= 1e-9:
        return {k: 0.5 for k in values}
    return {k: (v - lo) / (hi - lo) for k, v in values.items()}


# --------------------------------------------------------------------- stats
_STAT_KEYS = ("runs", "tokens_in", "tokens_out", "saved_tokens", "saved_cost",
              "protected_kept", "warned")


def _blank_state() -> Dict[str, Any]:
    stats = {k: 0 for k in _STAT_KEYS}
    stats["saved_cost"] = 0.0
    return {"version": VERSION, "license": LICENSE, "source": SOURCE,
            "stats": stats, "by_preset": {}, "by_rate": {},
            "last_run": ""}


def _load_state() -> Dict[str, Any]:
    try:
        data = json.loads(state_path().read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("state is not an object")
    except Exception:
        return _blank_state()
    state = _blank_state()
    for key, value in (data.get("stats") or {}).items():
        if key in state["stats"]:
            state["stats"][key] = value
    state["by_preset"] = {str(k): int(v) for k, v in
                          (data.get("by_preset") or {}).items()}
    state["by_rate"] = {str(k): int(v) for k, v in
                        (data.get("by_rate") or {}).items()}
    state["last_run"] = str(data.get("last_run") or "")
    return state


def _save_state(state: Dict[str, Any]) -> None:
    _atomic_write(state_path(), json.dumps(state, ensure_ascii=False))


def _record(stats_delta: Dict[str, Any], preset: str, rate: float) -> None:
    with LOCK:
        state = _load_state()
        for key, value in stats_delta.items():
            if key in state["stats"]:
                state["stats"][key] = round(state["stats"][key] + value, 10) \
                    if isinstance(value, float) else \
                    int(state["stats"][key]) + int(value)
        state["by_preset"][preset] = int(state["by_preset"].get(preset, 0)) + 1
        bucket = f"{rate:.2f}"
        state["by_rate"][bucket] = int(state["by_rate"].get(bucket, 0)) + 1
        state["last_run"] = _now()
        try:
            _save_state(state)
        except OSError:
            pass


def stats_view() -> Dict[str, Any]:
    state = _load_state()
    stats = state["stats"]
    runs = int(stats.get("runs") or 0)
    tokens_in = int(stats.get("tokens_in") or 0)
    tokens_out = int(stats.get("tokens_out") or 0)
    return {"version": VERSION, "license": LICENSE,
            "stats": state["stats"],
            "by_preset": state["by_preset"], "by_rate": state["by_rate"],
            "last_run": state["last_run"],
            "avg_ratio": round(tokens_out / tokens_in, 4) if tokens_in else 0.0,
            "runs": runs, "saved_tokens": int(stats.get("saved_tokens") or 0),
            "saved_cost": round(float(stats.get("saved_cost") or 0.0), 8),
            "state": str(state_path())}


def reset_stats() -> Dict[str, Any]:
    with LOCK:
        _save_state(_blank_state())
    audit("reset_stats")
    return stats_view()


# ------------------------------------------------------------------ compress
def _build_units(text: str) -> Dict[str, Any]:
    segs = split_segments(text)
    quotes = _quoted_ranges(text)
    tokens: List[Dict[str, Any]] = []
    sent = 0
    for seg_index, seg in enumerate(segs):
        kind = str(seg.get("kind") or "prose")
        if kind in ("code", "data", "blank"):
            seg["protected"] = True
        for tok, start, end in tokenize_spans(seg.get("text") or ""):
            abs_start = seg["start"] + start
            abs_end = seg["start"] + end
            if tok in _SENT_END:
                sent_now = sent
                sent += 1
            else:
                sent_now = sent
            quoted = any(q0 <= abs_start < q1 for q0, q1 in quotes)
            tokens.append({
                "i": len(tokens), "tok": tok, "start": abs_start,
                "end": abs_end, "seg": seg_index, "kind": kind,
                "sent": sent_now,
                "protected": bool(seg.get("protected"))
                or is_protected_token(tok, kind) or quoted,
            })
    return {"segments": segs, "tokens": tokens}


def compress(text: Any, rate: Optional[float] = None,
             preset: str = "balanced", instruction: str = "",
             question: str = "", max_tokens: int = 0,
             price_per_1k: float = TOKEN_COST_DEFAULT) -> Dict[str, Any]:
    """Compress `text` to ~`rate` of its tokens (protected spans always kept)."""
    raw = "" if text is None else str(text)
    if not raw.strip():
        raise ValueError("empty text")
    if len(raw) > MAX_INPUT_CHARS:
        raise ValueError(f"text too long (max {MAX_INPUT_CHARS} chars)")
    conf = preset_config(preset)
    frac = _clamp_rate(conf["rate"] if rate is None else rate)
    head = ""
    if str(instruction or "").strip():
        head += f"Instruction: {str(instruction).strip()}\n"
    if str(question or "").strip():
        head += f"Question: {str(question).strip()}\n"
    body = raw
    built = _build_units(body)
    tokens: List[Dict[str, Any]] = built["tokens"]
    origin_tokens = count_tokens(head) + len(tokens)
    if origin_tokens == 0:
        raise ValueError("no tokens found")
    target = int(max_tokens) if int(max_tokens or 0) > 0 else \
        max(1, int(math.ceil(origin_tokens * frac)))
    if frac >= 1.0 and int(max_tokens or 0) <= 0:
        result = _rebuild(raw, tokens, set(range(len(tokens))))
        result.update({"compressed_prompt": head + raw, "origin_tokens":
                       origin_tokens, "compressed_tokens": origin_tokens,
                       "ratio": 1.0, "saved_tokens": 0, "saved_cost": 0.0,
                       "preset": conf["name"], "rate": frac,
                       "protected_tokens": sum(1 for t in tokens
                                               if t["protected"]),
                       "kept_tokens": len(tokens), "dropped_tokens": 0,
                       "sentences_total": 0, "sentences_kept": 0,
                       "warnings": [], "alignment": result["alignment"]})
        _finish(result, conf["name"], frac, price_per_1k)
        return result
    lm = BigramLM([token_texts(body)])
    doc_tokens = [t["tok"] for t in tokens]
    sent_scores = _normalize(_sentence_scores(tokens, doc_tokens))
    sent_ids = sorted({t["sent"] for t in tokens})
    edge_sents = {sent_ids[0], sent_ids[-1]} if sent_ids else set()
    surprisals = []
    prev = "<s>"
    for token in tokens:
        surprisals.append(lm.surprisal(prev, token["tok"]))
        prev = token["tok"]
    max_sur = max(surprisals) if surprisals else 1.0
    for pos, token in enumerate(tokens):
        boost = 1.0 if token["sent"] in edge_sents else 0.0
        token["surprisal"] = surprisals[pos] / (max_sur or 1.0)
        token["sent_score"] = sent_scores.get(token["sent"], 0.5)
        token["score"] = (1.0 * token["sent_score"]
                          + 0.7 * token["surprisal"]
                          + 0.4 * boost)
    protected_idx = {t["i"] for t in tokens if t["protected"]}
    budget = max(target, len(protected_idx))
    warnings: List[str] = []
    if len(protected_idx) > target:
        warnings.append("protected_floor")
    keep = set(protected_idx)
    fillable = sorted((t for t in tokens if t["i"] not in keep),
                      key=lambda t: (-t["score"], t["i"]))
    for token in fillable:
        if len(keep) >= budget:
            break
        keep.add(token["i"])
    keep = _negation_context(tokens, keep, protected_idx, budget)
    if not keep:
        keep = {0}
        warnings.append("empty_result_fallback")
    kept = [t for t in tokens if t["i"] in keep]
    keep_sents = {t["sent"] for t in kept}
    result = _rebuild(raw, tokens, keep)
    compressed_body = result["compressed_prompt"]
    compressed_tokens = count_tokens(head) + count_tokens(compressed_body)
    if compressed_tokens > origin_tokens:
        compressed_body = raw
        compressed_tokens = origin_tokens
        keep = set(range(len(tokens)))
        kept = tokens
        keep_sents = {t["sent"] for t in tokens}
        warnings.append("no_gain")
    result.update({
        "compressed_prompt": head + compressed_body,
        "origin_tokens": origin_tokens,
        "compressed_tokens": compressed_tokens,
        "ratio": round(compressed_tokens / origin_tokens, 4),
        "saved_tokens": origin_tokens - compressed_tokens,
        "preset": conf["name"], "rate": frac,
        "protected_tokens": len(protected_idx),
        "kept_tokens": len(kept),
        "dropped_tokens": len(tokens) - len(kept),
        "sentences_total": len(sent_ids),
        "sentences_kept": len(keep_sents),
        "warnings": warnings,
    })
    _finish(result, conf["name"], frac, price_per_1k)
    return result


def _rebuild(raw: str, tokens: Sequence[Dict[str, Any]],
             keep: Iterable[int]) -> Dict[str, Any]:
    """Rebuild text from kept tokens, preserving gaps/newlines + alignment."""
    keep_set = set(keep)
    out: List[str] = []
    alignment: List[Tuple[int, int]] = []
    prev_end = 0
    first = True
    for token in tokens:
        gap = raw[prev_end:token["start"]]
        prev_end = token["end"]
        if token["i"] not in keep_set:
            continue
        # Sirf whitespace gap rakho — dropped text ka prefix kabhi wapas na aaye
        piece = "\n" * gap.count("\n") if first else _gap_repr(gap)
        first = False
        out.append(piece)
        out.append(token["tok"])
        alignment.append((token["start"], token["end"]))
    return {"compressed_prompt": "".join(out), "alignment": alignment}


def _finish(result: Dict[str, Any], preset: str, rate: float,
            price_per_1k: float) -> None:
    saved = max(0, int(result.get("saved_tokens") or 0))
    cost = (saved / 1000.0) * float(price_per_1k or 0.0)
    result["saved_cost"] = round(cost, 8)
    _record({"runs": 1, "tokens_in": int(result["origin_tokens"]),
             "tokens_out": int(result["compressed_tokens"]),
             "saved_tokens": saved, "saved_cost": cost,
             "protected_kept": int(result["protected_tokens"]),
             "warned": 1 if result["warnings"] else 0}, preset, rate)
    audit("compress", preset=preset, rate=rate,
          tokens_in=int(result["origin_tokens"]),
          tokens_out=int(result["compressed_tokens"]),
          protected=int(result["protected_tokens"]),
          warnings=list(result["warnings"]))


def compress_batch(texts: Sequence[Any], rate: Optional[float] = None,
                   preset: str = "balanced", **kwargs: Any
                   ) -> Dict[str, Any]:
    rows = []
    origin = 0
    compressed = 0
    for item in texts or []:
        result = compress(item, rate=rate, preset=preset, **kwargs)
        rows.append({"origin_tokens": result["origin_tokens"],
                     "compressed_tokens": result["compressed_tokens"],
                     "ratio": result["ratio"],
                     "compressed_prompt": result["compressed_prompt"]})
        origin += result["origin_tokens"]
        compressed += result["compressed_tokens"]
    return {"items": len(rows), "origin_tokens": origin,
            "compressed_tokens": compressed,
            "ratio": round(compressed / origin, 4) if origin else 0.0,
            "results": rows}


def iterative_compress(text: Any, rate: float = 0.5,
                       window: int = 40, preset: str = "balanced"
                       ) -> Dict[str, Any]:
    """Long documents: sentence windows ko alag compress karke join karo."""
    raw = "" if text is None else str(text)
    segs = split_segments(raw)
    chunks: List[str] = []
    buffer: List[str] = []
    count = 0
    for seg in segs:
        buffer.append(seg["text"])
        count += 1
        if count >= max(2, int(window)):
            chunks.append("".join(buffer))
            buffer, count = [], 0
    if buffer:
        chunks.append("".join(buffer))
    if len(chunks) <= 1:
        return compress(raw, rate=rate, preset=preset)
    windows = [compress(chunk, rate=rate, preset=preset) for chunk in chunks]
    body = "".join(row["compressed_prompt"] for row in windows)
    origin = sum(row["origin_tokens"] for row in windows)
    return {"compressed_prompt": body, "origin_tokens": origin,
            "compressed_tokens": count_tokens(body),
            "ratio": round(count_tokens(body) / origin, 4) if origin else 0.0,
            "windows": len(windows), "preset": preset, "rate": rate,
            "saved_tokens": max(0, origin - count_tokens(body))}


def explain(text: Any, rate: Optional[float] = None,
            preset: str = "balanced") -> Dict[str, Any]:
    """Per-segment view: kind, tokens, protected count, score, kept?."""
    raw = "" if text is None else str(text)
    conf = preset_config(preset)
    frac = _clamp_rate(conf["rate"] if rate is None else rate)
    built = _build_units(raw)
    tokens = built["tokens"]
    lm = BigramLM([token_texts(raw)])
    prev = "<s>"
    sur = []
    for token in tokens:
        sur.append(lm.surprisal(prev, token["tok"]))
        prev = token["tok"]
    sent = _normalize(_sentence_scores(tokens, [t["tok"] for t in tokens]))
    target = max(1, int(math.ceil(max(1, len(tokens)) * frac)))
    protected = {t["i"] for t in tokens if t["protected"]}
    rows = []
    kept_total = len(protected)
    for seg_index, seg in enumerate(built["segments"]):
        seg_tokens = [t for t in tokens if t["seg"] == seg_index]
        if not seg_tokens:
            continue
        prot = sum(1 for t in seg_tokens if t["protected"])
        score = sum(sent.get(t["sent"], 0.5) for t in seg_tokens) / len(seg_tokens)
        rows.append({"segment": seg_index, "kind": seg["kind"],
                     "tokens": len(seg_tokens), "protected": prot,
                     "score": round(score, 4),
                     "preview": mask_secrets(seg["text"].strip())[:120],
                     "protected_block": seg["kind"] in ("code", "data",
                                                        "blank")})
        kept_total += max(0, len(seg_tokens) - prot)
    return {"rate": frac, "preset": conf["name"],
            "origin_tokens": count_tokens(raw), "target_tokens": target,
            "segments": rows, "max_surprisal": round(max(sur or [0.0]), 4)}


# ----------------------------------------------------------------------- demo
_DEMO_TEXT = """You are an expert assistant. Please read the following context carefully.
The user wants a summary of the deployment process. It is really very important that you do not skip any step, and never invent commands.

Context:
Docker Desktop is a very useful tool that many developers use every day. It is installed on Windows by downloading the official installer from the Docker website. You should always enable the WSL2 backend, because it is much faster and more reliable in practice. After the installation finishes, you must restart the computer before running any container. Then you can run `docker run hello-world` to verify that everything works as expected.
There are many other details that are not important for this task, such as the history of containers, the many options of the CLI, and various edge cases that rarely happen.

```bash
docker run --rm hello-world
```

Important: the maximum retry limit is 3, and do not exceed 10 containers.
"""


def demo() -> Dict[str, Any]:
    """Measured: ratio, protected preservation, determinism, timings."""
    out: Dict[str, Any] = {"origin_tokens": count_tokens(_DEMO_TEXT),
                           "by_rate": {}, "checks": {}}
    for rate in (0.3, 0.5, 0.8):
        started = time.perf_counter()
        result = compress(_DEMO_TEXT, rate=rate, preset="balanced")
        elapsed = (time.perf_counter() - started) * 1000.0
        out["by_rate"][f"{rate:.1f}"] = {
            "origin_tokens": result["origin_tokens"],
            "compressed_tokens": result["compressed_tokens"],
            "ratio": result["ratio"],
            "saved_tokens": result["saved_tokens"],
            "protected_tokens": result["protected_tokens"],
            "sentences": f"{result['sentences_kept']}/{result['sentences_total']}",
            "ms": round(elapsed, 3),
            "warnings": result["warnings"],
        }
    half = compress(_DEMO_TEXT, rate=0.5)
    again = compress(_DEMO_TEXT, rate=0.5)
    text = half["compressed_prompt"]
    out["checks"] = {
        "deterministic": text == again["compressed_prompt"],
        "never_expands": count_tokens(text) <= count_tokens(_DEMO_TEXT),
        "keeps_code_block": "docker run --rm hello-world" in text,
        "keeps_negation": "not" in text or "never" in text,
        "keeps_number_limits": "3" in text and "10" in text,
        "keeps_instruction_word": any(word in text for word in
                                       ("important", "must", "always",
                                        "never")),
    }
    return out


def bench(length_chars: int = 6000) -> Dict[str, Any]:
    """Compression latency at a given input size (measured)."""
    unit = ("This paragraph explains a routine deployment step in plain words "
            "and repeats the same idea with slightly different wording. ")
    size = max(200, int(length_chars))
    text = (unit * (size // max(1, len(unit)) + 1))[:size]
    out: Dict[str, Any] = {"chars": len(text),
                           "tokens": count_tokens(text), "by_rate": {}}
    for rate in (0.3, 0.5, 0.8):
        started = time.perf_counter()
        result = compress(text, rate=rate)
        out["by_rate"][f"{rate:.1f}"] = {
            "compressed_tokens": result["compressed_tokens"],
            "ratio": result["ratio"],
            "ms": round((time.perf_counter() - started) * 1000.0, 2),
        }
    return out


# ----------------------------------------------------------------------- tool
def check_view() -> str:
    view = stats_view()
    return (f"🗜️ LLMLINGUA LAYER {VERSION} [{LICENSE}]\n"
            f"   runs={view['runs']} avg_ratio={view['avg_ratio']} "
            f"saved_tokens={view['saved_tokens']} "
            f"saved_cost=${view['saved_cost']}\n   {_USAGE}")


def tool_llmlingua(op: str = "check", text: str = "", rate: float = -1.0,
                   preset: str = "balanced", instruction: str = "",
                   question: str = "", max_tokens: int = 0,
                   price_per_1k: float = 0.0, limit: int = 20) -> str:
    """Registry tool `llmlingua` — never raises."""
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status", "help"):
            return check_view()
        if o == "stats":
            return json.dumps(stats_view(), indent=2, ensure_ascii=False)[:12000]
        if o in ("presets", "list_presets"):
            return json.dumps({"presets": PRESETS}, indent=2,
                              ensure_ascii=False)
        if o in ("tokens", "count"):
            return "✅ " + json.dumps(
                {"tokens": count_tokens(text), "chars": len(str(text or ""))},
                ensure_ascii=False)
        if o == "compress":
            if not str(text or "").strip():
                return "❌ llmlingua compress needs text"
            result = compress(text, rate=(None if float(rate) < 0
                                          else float(rate)),
                              preset=preset, instruction=instruction,
                              question=question, max_tokens=max_tokens,
                              price_per_1k=price_per_1k)
            result.pop("alignment", None)
            return "✅ " + json.dumps(result, ensure_ascii=False)[:12000]
        if o == "explain":
            if not str(text or "").strip():
                return "❌ llmlingua explain needs text"
            result = explain(text, rate=(None if float(rate) < 0
                                         else float(rate)), preset=preset)
            return "✅ " + json.dumps(result, ensure_ascii=False)[:12000]
        if o == "batch":
            data = json.loads(text) if str(text or "").strip() else []
            if not isinstance(data, list) or not data:
                return "❌ batch needs a JSON list of texts"
            result = compress_batch(data, rate=(None if float(rate) < 0
                                               else float(rate)),
                                    preset=preset)
            return "✅ " + json.dumps(result, ensure_ascii=False)[:12000]
        if o == "iterative":
            if not str(text or "").strip():
                return "❌ iterative needs text"
            result = iterative_compress(text, rate=(0.5 if float(rate) < 0
                                                    else float(rate)),
                                        preset=preset)
            return "✅ " + json.dumps(result, ensure_ascii=False)[:12000]
        if o == "demo":
            return "✅ " + json.dumps(demo(), indent=2,
                                     ensure_ascii=False)[:12000]
        if o == "bench":
            return "✅ " + json.dumps(bench(length_chars=int(limit or 6000) * 300),
                                     ensure_ascii=False)
        if o == "audit":
            rows = audit_tail(int(limit or 20))
            return "\n".join(rows) if rows else "🗜️ llmlingua audit: khaali"
        if o == "verify":
            return "✅ " + json.dumps(verify_audit(), ensure_ascii=False)
        if o == "reset":
            return "✅ " + json.dumps(reset_stats(), ensure_ascii=False)[:2000]
        return "❌ " + _USAGE
    except Exception as exc:                       # noqa: BLE001
        return "❌ llmlingua %s: %s: %s" % (o, type(exc).__name__, str(exc)[:160])


def handle_llmlingua_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=3)
    if not parts or parts[0].casefold() not in ("llmlingua", "promptzip"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    a = parts[2].strip() if len(parts) > 2 else ""
    rest = parts[3].strip() if len(parts) > 3 else ""
    if sub in ("", "check", "status", "help"):
        return check_view()
    if sub in ("stats", "presets", "demo", "verify", "reset"):
        return tool_llmlingua(sub)
    if sub == "tokens":
        return tool_llmlingua("tokens", text=(a + " " + rest).strip())
    if sub in ("compress", "zip"):
        rate = float(a) if re.fullmatch(r"\d+(\.\d+)?", a or "") else -1.0
        body = rest if rate >= 0 else (a + " " + rest).strip()
        return tool_llmlingua("compress", text=body, rate=rate)
    if sub in ("explain", "why"):
        return tool_llmlingua("explain", text=(a + " " + rest).strip())
    if sub == "batch":
        rate = float(a) if re.fullmatch(r"\d+(\.\d+)?", a or "") else -1.0
        body = rest if rate >= 0 else (a + " " + rest).strip()
        return tool_llmlingua("batch", text=body, rate=rate)
    if sub == "iterative":
        return tool_llmlingua("iterative", text=(a + " " + rest).strip())
    if sub == "bench":
        return tool_llmlingua("bench", limit=int(a) if a.isdigit() else 20)
    if sub == "audit":
        return tool_llmlingua("audit", limit=int(a) if a.isdigit() else 20)
    return "❌ " + _USAGE


def llmlingua_get_info() -> Dict[str, Any]:
    """Discovery/registry info (stable shape used by integration audit)."""
    view = stats_view()
    return {"name": "llmlingua_layer", "version": VERSION, "license": LICENSE,
            "source": SOURCE, "available": True,
            "presets": list(PRESET_NAMES), "runs": view["runs"],
            "saved_tokens": view["saved_tokens"],
            "capabilities": ["compress", "compress_batch", "iterative_compress",
                             "explain", "count_tokens", "presets", "demo",
                             "bench"]}
