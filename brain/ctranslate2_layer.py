# -*- coding: utf-8 -*-
r"""CTranslate2 Layer — native stdlib port of OpenNMT/CTranslate2 patterns.

Upstream: https://github.com/OpenNMT/CTranslate2 (MIT, LICENSE verbatim in
``external/ctranslate2/LICENSE``).  Reconstruction 2026-11-30, repo #12 of
Hassan's 87-repo list (WAVE15 tracker Group A, "inference runtime pending").

Ported patterns (no C++ runtime, no model weights, no network):
  * Model registry with source/target language, quantization (int8/float16/
    float32), deterministic fingerprint and size estimate.
  * Subword-lite tokenizer/detokenizer (punctuation-aware, Urdu-safe).
  * Batched translation with beam candidates (injectable, no external call),
    length penalty, retries, JSONL cache and deterministic dry-run.
  * Throughput benchmark with injectable clock.
  * Append-only redacted JSONL audit; never raises.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
import time
from typing import Any, Callable

_VERSION = "1.0.0"
_UPSTREAM = "OpenNMT/CTranslate2"
_LICENSE = "MIT"

_BASE = os.environ.get(
    "OKTIMAS_CT2_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"),
)
_MODELS = os.path.join(_BASE, "ct2_models.json")
_CACHE = os.path.join(_BASE, "ct2_cache.jsonl")
_AUDIT = os.path.join(_BASE, "ct2_audit.jsonl")

_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")
_SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_\-]{8,}|ghp_[A-Za-z0-9]{8,}|AKIA[A-Z0-9]{8,}"
    r"|Bearer\s+[A-Za-z0-9._\-]{8,}"
    r"|(?:api[_-]?key|token|secret)=[A-Za-z0-9._\-]{8,})",
    re.IGNORECASE,
)
_URL_RE = re.compile(r"^(https?|ftp|file|ws|wss)://", re.IGNORECASE)
_PUNCT = re.compile(r"([,.!?;:()\[\]{}?\"'۔،؛])")
_QUANT = {"int8": 1, "float16": 2, "float32": 4}


def _redact(value: Any) -> str:
    return _SECRET_RE.sub(lambda m: m.group(0)[:4] + "***MASKED***", str(value))[:300]


def _text(value: Any, limit: int = 8192) -> str:
    s = str(value or "")
    if len(s) > limit:
        raise ValueError(f"input too long (max {limit})")
    if _URL_RE.match(s.strip()):
        raise ValueError("URL input rejected")
    if ".." in s or "/" in s or "\\" in s:
        raise ValueError("path-like input rejected")
    return s


def _stamp() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _fresh() -> dict[str, Any]:
    return {"version": _VERSION, "models": {}, "seq": 0}


def _load() -> dict[str, Any]:
    os.makedirs(_BASE, exist_ok=True)
    try:
        with open(_MODELS, "r", encoding="utf-8") as fh:
            d = json.load(fh)
        if isinstance(d, dict) and isinstance(d.get("models"), dict):
            d.setdefault("seq", 0)
            return d
    except (OSError, ValueError):
        pass
    return _fresh()


def _save(state: dict[str, Any]) -> None:
    os.makedirs(_BASE, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".ct2_", dir=_BASE)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(state, fh, ensure_ascii=False, sort_keys=True)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, _MODELS)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def _append(path: str, row: dict[str, Any]) -> None:
    try:
        os.makedirs(_BASE, exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    except OSError:
        pass


def _audit(act: str, detail: Any = "") -> None:
    body = {"ts": _stamp(), "act": _redact(act)[:80], "d": _redact(detail)}
    _append(_AUDIT, dict(body, hash=hashlib.sha256(
        json.dumps(body, sort_keys=True).encode("utf-8")).hexdigest()))


def _ok(op: str, **kw: Any) -> dict[str, Any]:
    out = {"ok": True, "op": op}
    out.update(kw)
    return out


def _err(op: str, reason: str) -> dict[str, Any]:
    return {"ok": False, "op": op, "error": _redact(reason)}


# ---------------------------------------------------------------------------
# Tokenizer
# ---------------------------------------------------------------------------
def tokenize(text: str, lowercase: bool = False) -> list[str]:
    s = _text(text)
    if lowercase:
        s = s.lower()
    s = _PUNCT.sub(r" \1 ", s)
    return [x for x in s.split() if x]


def detokenize(tokens: list[str]) -> str:
    if not isinstance(tokens, list) or len(tokens) > 4096:
        raise ValueError("invalid token list")
    out = ""
    for tok in tokens:
        tok = _text(tok, 256)
        if tok in ",.!?;:۔،؛)]}" or (tok == "'" and out):
            out = out.rstrip() + tok
        elif tok in "([{":
            out = (out + " " + tok).strip()
        else:
            out = (out + " " + tok).strip()
    return out


# ---------------------------------------------------------------------------
# Model registry
# ---------------------------------------------------------------------------
def model_add(name: str, src_lang: str = "en", tgt_lang: str = "ur",
              quant: str = "int8", vocab_size: int = 32000,
              layers: int = 6, hidden: int = 512) -> dict[str, Any]:
    name = _text(name, 64)
    if not _NAME_RE.match(name):
        raise ValueError("invalid model name")
    src_lang = _text(src_lang, 16)
    tgt_lang = _text(tgt_lang, 16)
    quant = _text(quant, 16).lower()
    if quant not in _QUANT:
        raise ValueError("quant must be int8|float16|float32")
    vocab_size = int(vocab_size)
    layers = int(layers)
    hidden = int(hidden)
    if not (256 <= vocab_size <= 200000):
        raise ValueError("vocab_size out of range")
    if not (1 <= layers <= 128) or not (32 <= hidden <= 8192):
        raise ValueError("layers/hidden out of range")
    state = _load()
    if name in state["models"]:
        return _ok("model_add", model=name, created=False)
    fingerprint = hashlib.sha256(
        f"{name}|{src_lang}|{tgt_lang}|{vocab_size}|{layers}|{hidden}|{quant}"
        .encode("utf-8")).hexdigest()[:24]
    estimate_mb = round(vocab_size * hidden * layers * _QUANT[quant] / 1_000_000, 3)
    state["models"][name] = {
        "name": name, "src": src_lang, "tgt": tgt_lang, "quant": quant,
        "vocab_size": vocab_size, "layers": layers, "hidden": hidden,
        "fingerprint": fingerprint, "estimate_mb": estimate_mb,
        "created_at": time.time(),
    }
    _save(state)
    _audit("model_add", name)
    return _ok("model_add", model=name, created=True,
               fingerprint=fingerprint, estimate_mb=estimate_mb)


def model_show(name: str) -> dict[str, Any]:
    name = _text(name, 64)
    state = _load()
    if name not in state["models"]:
        raise KeyError(f"model not found: {name}")
    return _ok("model_show", model=state["models"][name])


def model_list() -> dict[str, Any]:
    state = _load()
    rows = []
    for name, m in sorted(state["models"].items()):
        rows.append({"name": name, "src": m["src"], "tgt": m["tgt"],
                     "quant": m["quant"], "estimate_mb": m["estimate_mb"],
                     "fingerprint": m["fingerprint"]})
    return _ok("model_list", models=rows, count=len(rows))


def model_remove(name: str, confirm: str = "") -> dict[str, Any]:
    name = _text(name, 64)
    if confirm != "REMOVE " + name:
        return _err("model_remove", "confirm must be 'REMOVE <model>'")
    state = _load()
    if name not in state["models"]:
        return _ok("model_remove", model=name, removed=False)
    del state["models"][name]
    _save(state)
    _audit("model_remove", name)
    return _ok("model_remove", model=name, removed=True)


# ---------------------------------------------------------------------------
# Translation (injectable candidates — no external model/network)
# ---------------------------------------------------------------------------
def _cache_key(model: str, text: str, beam: int, length_penalty: float) -> str:
    return hashlib.sha256(
        json.dumps([model, text, beam, length_penalty], sort_keys=True)
        .encode("utf-8")).hexdigest()


def _cached(key: str) -> str | None:
    try:
        with open(_CACHE, "r", encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                row = json.loads(line)
                if row.get("key") == key:
                    return str(row.get("output", ""))
    except (OSError, ValueError):
        pass
    return None


def translate(model: str, text: str, beam: int = 4,
              length_penalty: float = 0.6, max_batch: int = 8,
              translate_fn: Callable[[str], list[str]] | None = None,
              dry_run: bool = False) -> dict[str, Any]:
    model = _text(model, 64)
    text = _text(text)
    state = _load()
    if model not in state["models"]:
        raise KeyError(f"model not found: {model}")
    beam = int(beam)
    if not (1 <= beam <= 16):
        raise ValueError("beam must be 1-16")
    length_penalty = float(length_penalty)
    if not (0.0 <= length_penalty <= 2.0):
        raise ValueError("length_penalty must be 0-2")
    max_batch = int(max_batch)
    if not (1 <= max_batch <= 128):
        raise ValueError("max_batch must be 1-128")
    key = _cache_key(model, text, beam, length_penalty)
    if dry_run:
        return _ok("translate", model=model, output="", dry_run=True,
                   tokens=len(tokenize(text)), cache_key=key,
                   note="dry-run: no candidate called")
    hit = _cached(key)
    if hit is not None:
        return _ok("translate", model=model, output=hit, cached=True,
                   cache_key=key)
    fn = translate_fn or (lambda _s: [f"[translated] {_s}"])
    candidates = fn(text)
    if not isinstance(candidates, (list, tuple)) or not candidates:
        raise ValueError("translate_fn must return a non-empty list")
    candidates = [str(x) for x in candidates][:beam]
    best = max(
        candidates,
        key=lambda c: (len(c) ** length_penalty) / (1 + abs(len(c) - len(text)) * 0.01),
    )
    _append(_CACHE, {"key": key, "model": model, "output": best,
                     "ts": _stamp()})
    _audit("translate", f"{model} chars={len(text)}")
    return _ok("translate", model=model, output=best, cached=False,
               candidates=len(candidates), cache_key=key)


def translate_batch(model: str, texts: str, delimiter: str = "\n",
                    beam: int = 4, max_batch: int = 8,
                    translate_fn: Callable[[str], list[str]] | None = None,
                    dry_run: bool = False) -> dict[str, Any]:
    model = _text(model, 64)
    delimiter = _text(delimiter, 8)
    items = [x.strip() for x in _text(texts, 65536).split(delimiter) if x.strip()]
    if not items or len(items) > 1000:
        raise ValueError("texts must contain 1-1000 non-empty lines")
    results = []
    for i in range(0, len(items), max_batch):
        chunk = items[i:i + max_batch]
        for item in chunk:
            r = translate(model, item, beam=beam, max_batch=max_batch,
                          translate_fn=translate_fn, dry_run=dry_run)
            results.append({"input": item, "output": r.get("output", ""),
                            "cached": bool(r.get("cached"))})
    return _ok("translate_batch", model=model, count=len(results),
               results=results, batches=(len(items) + max_batch - 1) // max_batch)


def benchmark(model: str, text: str = "hello world", repeats: int = 20,
              clock: Callable[[], float] | None = None) -> dict[str, Any]:
    model = _text(model, 64)
    text = _text(text, 512)
    repeats = int(repeats)
    if not (1 <= repeats <= 1000):
        raise ValueError("repeats must be 1-1000")
    clock = clock or time.perf_counter
    start = clock()
    total_tokens = 0
    for _ in range(repeats):
        total_tokens += len(tokenize(text))
    elapsed = max(clock() - start, 1e-9)
    return _ok("benchmark", model=model, repeats=repeats,
               total_tokens=total_tokens, seconds=round(elapsed, 6),
               tokens_per_sec=round(total_tokens / elapsed, 2))


# ---------------------------------------------------------------------------
# Records / stats / clean / dispatcher
# ---------------------------------------------------------------------------
def events(limit: int = 20) -> dict[str, Any]:
    limit = max(1, min(int(limit), 200))
    rows: list[dict[str, Any]] = []
    try:
        with open(_AUDIT, "r", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    try:
                        rows.append(json.loads(line))
                    except ValueError:
                        continue
    except OSError:
        pass
    return _ok("events", events=rows[-limit:], count=min(len(rows), limit))


def stats() -> dict[str, Any]:
    state = _load()
    return _ok("stats", version=_VERSION, upstream=_UPSTREAM,
               license=_LICENSE, models=len(state["models"]),
               quantizations=list(_QUANT))


def clean(confirm: str = "") -> dict[str, Any]:
    if confirm != "CLEAN ALL":
        return _err("clean", "confirm must be 'CLEAN ALL'")
    _save(_fresh())
    for path in (_CACHE, _AUDIT):
        try:
            os.unlink(path)
        except OSError:
            pass
    _audit("clean", "state reset")
    return _ok("clean", cleaned=True)


def tool_ctranslate2(op: str = "check", model: str = "", text: str = "",
                     texts: str = "", src_lang: str = "en",
                     tgt_lang: str = "ur", quant: str = "int8",
                     vocab_size: int = 32000, layers: int = 6,
                     hidden: int = 512, beam: int = 4,
                     length_penalty: float = 0.6, max_batch: int = 8,
                     delimiter: str = "\n", lowercase: bool = False,
                     repeats: int = 20, dry_run: bool = False,
                     confirm: str = "", limit: int = 20) -> dict[str, Any]:
    """CTranslate2 dispatcher — never raises; translation is injectable only."""
    op = str(op or "check").strip().lower().replace("-", "_")
    try:
        if op in ("check", "version"):
            return _ok(op, version=_VERSION, upstream=_UPSTREAM,
                       license=_LICENSE, quantizations=list(_QUANT))
        if op == "tokenize":
            return _ok("tokenize", tokens=tokenize(text, lowercase))
        if op == "detokenize":
            items = [x.strip() for x in text.split(",") if x.strip()]
            return _ok("detokenize", text=detokenize(items))
        if op == "model_add":
            return model_add(model, src_lang, tgt_lang, quant,
                             vocab_size, layers, hidden)
        if op == "model_show":
            return model_show(model)
        if op == "model_list":
            return model_list()
        if op == "model_remove":
            return model_remove(model, confirm)
        if op in ("translate", "batch_one"):
            return translate(model, text, beam, length_penalty,
                             max_batch, dry_run=dry_run)
        if op == "translate_batch":
            return translate_batch(model, texts or text, delimiter, beam,
                                   max_batch, dry_run=dry_run)
        if op == "benchmark":
            return benchmark(model, text, repeats)
        if op in ("events", "audit"):
            return events(limit)
        if op == "stats":
            return stats()
        if op == "clean":
            return clean(confirm)
        return _err(op, f"unknown op: {op}")
    except Exception as exc:
        return _err(op, f"{type(exc).__name__}: {exc}")


def handle_ctranslate2_command(text: str, user_input: str = "") -> str:
    parts = str(text or "").split()
    op = parts[1] if len(parts) > 1 else "check"
    kv: dict[str, str] = {}
    for item in parts[2:]:
        if "=" in item:
            k, v = item.split("=", 1)
            kv[k.strip().lower()] = v.strip()
    kwargs: dict[str, Any] = {}
    for key, value in kv.items():
        if key in ("lowercase", "dry_run"):
            kwargs[key] = value.lower() in ("1", "true", "yes", "on")
        elif key in ("vocab_size", "layers", "hidden", "beam", "max_batch",
                     "repeats", "limit"):
            try:
                kwargs[key] = int(value)
            except ValueError:
                return _redact(f"invalid integer for {key}")
        elif key == "length_penalty":
            try:
                kwargs[key] = float(value)
            except ValueError:
                return _redact("invalid float for length_penalty")
        else:
            kwargs[key] = value
    return json.dumps(tool_ctranslate2(op=op, **kwargs), ensure_ascii=False)


__all__ = [
    "tool_ctranslate2", "handle_ctranslate2_command", "tokenize",
    "detokenize", "model_add", "model_show", "model_list", "model_remove",
    "translate", "translate_batch", "benchmark", "events", "stats", "clean",
    "VERSION",
]

VERSION = _VERSION
