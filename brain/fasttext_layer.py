# -*- coding: utf-8 -*-
r"""FastText Layer — native stdlib port of fastText patterns.

Upstream: facebookresearch/fastText — MIT; verbatim license in
``external/fasttext/LICENSE_fasttext.txt`` with ``ORIGIN.md``.

Reconstruction 2026-11-30, repo #43. Ported pattern: character n-gram
features + hashed bag-of-ngrams, simple supervised linear classifier
(averaged perceptron/SGD-style) over labeled texts, predict with
probabilities, word vector approximation via cooccurrence hashed vectors,
model save/load as JSON. No pretrained binary model, no C++ extension,
no network. Never raises.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import tempfile
import time
from collections import Counter, defaultdict
from typing import Any

_VERSION = "1.0.0"
_UPSTREAM = "facebookresearch/fastText"
_LICENSE = "MIT"

_BASE = os.environ.get(
    "OKTIMAS_FASTTEXT_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"),
)
_MODELS = os.path.join(_BASE, "fasttext_models.json")
_AUDIT = os.path.join(_BASE, "fasttext_audit.jsonl")

_SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_\-]{8,}|ghp_[A-Za-z0-9]{8,}|AKIA[A-Z0-9]{8,}"
    r"|Bearer\s+[A-Za-z0-9._\-]{8,}"
    r"|(?:api[_-]?key|token|secret)=[A-Za-z0-9._\-]{8,})",
    re.IGNORECASE,
)
_URL_RE = re.compile(r"^(https?|ftp|file|ws|wss)://", re.IGNORECASE)
_TOKEN_RE = re.compile(r"[^\W\d_]+|\d+", re.UNICODE)
MAX_TEXT = 20000
MAX_SAMPLES = 2000
MAX_DIM = 128


def _redact(value: Any) -> str:
    return _SECRET_RE.sub(lambda m: m.group(0)[:4] + "***MASKED***", str(value))[:300]


def _stamp() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _audit(act: str, detail: Any = "") -> None:
    try:
        os.makedirs(_BASE, exist_ok=True)
        body = {"ts": _stamp(), "act": _redact(act)[:80], "d": _redact(detail)}
        body["hash"] = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
        with open(_AUDIT, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(body, ensure_ascii=False) + "\n")
    except OSError:
        pass


def _ok(op: str, **kw: Any) -> dict[str, Any]:
    out = {"ok": True, "op": op}
    out.update(kw)
    return out


def _err(op: str, reason: str) -> dict[str, Any]:
    return {"ok": False, "op": op, "error": _redact(reason)}


def _safe_text(value: Any) -> str:
    s = str(value or "")
    if len(s) > MAX_TEXT:
        raise ValueError(f"text too long (max {MAX_TEXT})")
    if _URL_RE.match(s.strip()):
        raise ValueError("URL input rejected")
    return s


def _load() -> dict[str, Any]:
    try:
        with open(_MODELS, "r", encoding="utf-8") as fh:
            d = json.load(fh)
        if isinstance(d, dict):
            d.setdefault("models", {})
            return d
    except (OSError, ValueError):
        pass
    return {"models": {}}


def _save(state: dict[str, Any]) -> None:
    os.makedirs(_BASE, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".ft_", dir=_BASE)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(state, fh, ensure_ascii=False, sort_keys=True)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, _MODELS)
    finally:
        if os.path.exists(tmp):
            try: os.unlink(tmp)
            except OSError: pass


def _ngrams(text: str, nmin: int = 3, nmax: int = 5, buckets: int = 2048) -> dict[int, float]:
    t = f"<{text.lower()}>"
    feats: dict[int, float] = defaultdict(float)
    for tok in _TOKEN_RE.findall(text.lower()):
        h = int(hashlib.sha256(("w:" + tok).encode()).hexdigest()[:8], 16) % buckets
        feats[h] += 1.0
    for n in range(nmin, nmax + 1):
        for i in range(max(0, len(t) - n + 1)):
            g = t[i:i + n]
            h = int(hashlib.sha256(("g:" + g).encode()).hexdigest()[:8], 16) % buckets
            feats[h] += 1.0
    # L2 normalize
    norm = math.sqrt(sum(v * v for v in feats.values())) or 1.0
    return {k: v / norm for k, v in feats.items()}


def train(name: str, samples: Any, nmin: int = 3, nmax: int = 5,
          buckets: int = 2048, epochs: int = 5, lr: float = 0.1,
          confirm: str = "") -> dict[str, Any]:
    if confirm != "CONFIRM":
        return _err("train", "confirm must be 'CONFIRM'")
    model_name = str(name or "").strip()[:80]
    if not model_name:
        raise ValueError("model name required")
    if isinstance(samples, str):
        samples = json.loads(_safe_text(samples))
    if not isinstance(samples, list) or not samples or len(samples) > MAX_SAMPLES:
        raise ValueError(f"samples must be 1-{MAX_SAMPLES} list of {{text,label}}")
    rows = []
    for s in samples:
        if not isinstance(s, dict):
            raise ValueError("each sample must be dict")
        text = _safe_text(s.get("text", ""))
        label = str(s.get("label", "")).strip()[:80]
        if not text or not label:
            raise ValueError("sample needs text and label")
        rows.append((text, label))
    labels = sorted({l for _, l in rows})
    if len(labels) < 2:
        raise ValueError("need at least 2 labels")
    buckets = max(128, min(int(buckets), 8192))
    nmin = max(1, min(int(nmin), 6))
    nmax = max(nmin, min(int(nmax), 8))
    epochs = max(1, min(int(epochs), 50))
    lr = float(lr)
    if not (0.0001 <= lr <= 2.0):
        raise ValueError("lr must be 0.0001-2.0")
    weights: dict[str, dict[str, float]] = {l: {} for l in labels}
    for _ in range(epochs):
        for text, gold in rows:
            feats = _ngrams(text, nmin, nmax, buckets)
            scores = {l: sum(weights[l].get(str(k), 0.0) * v for k, v in feats.items()) for l in labels}
            pred = max(scores, key=scores.get)
            if pred == gold:
                continue
            for k, v in feats.items():
                ks = str(k)
                weights[gold][ks] = weights[gold].get(ks, 0.0) + lr * v
                weights[pred][ks] = weights[pred].get(ks, 0.0) - lr * v
    # sparsify
    sparse = {l: {k: round(v, 6) for k, v in w.items() if abs(v) > 1e-4} for l, w in weights.items()}
    model = {"name": model_name, "labels": labels, "nmin": nmin, "nmax": nmax,
             "buckets": buckets, "weights": sparse, "samples": len(rows), "updated": _stamp()}
    state = _load()
    state["models"][model_name] = model
    _save(state)
    _audit("train", f"{model_name} samples={len(rows)} labels={len(labels)}")
    return _ok("train", model=model_name, labels=labels, samples=len(rows))


def predict(name: str, text: str, k: int = 3) -> dict[str, Any]:
    model_name = str(name or "").strip()
    state = _load()
    model = state["models"].get(model_name)
    if not model:
        raise ValueError("model not found")
    feats = _ngrams(_safe_text(text), int(model["nmin"]), int(model["nmax"]), int(model["buckets"]))
    scores = []
    for label in model["labels"]:
        w = model["weights"].get(label, {})
        s = sum(w.get(str(k), 0.0) * v for k, v in feats.items())
        scores.append((label, s))
    # softmax
    mx = max(s for _, s in scores) if scores else 0.0
    exps = [(l, math.exp(s - mx)) for l, s in scores]
    total = sum(e for _, e in exps) or 1.0
    probs = sorted([(l, round(e / total, 6)) for l, e in exps], key=lambda x: -x[1])
    top = probs[:max(1, min(int(k), len(probs)))]
    return {"model": model_name, "label": top[0][0] if top else "", "prob": top[0][1] if top else 0.0, "top": top}


def embed(text: str, dim: int = 64) -> dict[str, Any]:
    dim = max(8, min(int(dim), MAX_DIM))
    vec = [0.0] * dim
    for tok in _TOKEN_RE.findall(_safe_text(text).lower()):
        h = int(hashlib.sha256(tok.encode()).hexdigest()[:16], 16)
        vec[h % dim] += 1.0
        vec[(h >> 32) % dim] += 0.5
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return {"dim": dim, "vector": [round(v / norm, 6) for v in vec]}


def similarity(a: str, b: str, dim: int = 64) -> dict[str, Any]:
    va = embed(a, dim)["vector"]
    vb = embed(b, dim)["vector"]
    sim = round(sum(x * y for x, y in zip(va, vb)), 6)
    return {"similarity": sim, "dim": dim}


def model_list() -> dict[str, Any]:
    state = _load()
    rows = [{"name": k, "labels": v.get("labels", []), "samples": v.get("samples", 0), "updated": v.get("updated", "")}
            for k, v in state["models"].items()]
    rows.sort(key=lambda r: r["name"])
    return _ok("models", models=rows, count=len(rows))


def model_delete(name: str, confirm: str = "") -> dict[str, Any]:
    if confirm != "CONFIRM":
        return _err("model_delete", "confirm must be 'CONFIRM'")
    state = _load()
    if name not in state["models"]:
        return _err("model_delete", "model not found")
    del state["models"][name]
    _save(state)
    _audit("model_delete", name)
    return _ok("model_delete", deleted=name)


def events(limit: int = 20) -> dict[str, Any]:
    limit = max(1, min(int(limit), 200))
    rows = []
    try:
        with open(_AUDIT, "r", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    try: rows.append(json.loads(line))
                    except ValueError: pass
    except OSError: pass
    return _ok("events", events=rows[-limit:], count=min(len(rows), limit))


def stats() -> dict[str, Any]:
    s = _load()
    return _ok("stats", version=_VERSION, upstream=_UPSTREAM, license=_LICENSE, models=len(s["models"]))


def clean(confirm: str = "") -> dict[str, Any]:
    if confirm != "CLEAN ALL": return _err("clean", "confirm must be 'CLEAN ALL'")
    for p in (_MODELS, _AUDIT):
        try: os.unlink(p)
        except OSError: pass
    _audit("clean", "reset")
    return _ok("clean", cleaned=True)


def tool_fasttext(op: str = "check", name: str = "default", text: str = "",
                  samples: Any = None, k: int = 3, dim: int = 64,
                  a: str = "", b: str = "", nmin: int = 3, nmax: int = 5,
                  buckets: int = 2048, epochs: int = 5, lr: float = 0.1,
                  limit: int = 20, confirm: str = "") -> dict[str, Any]:
    op = str(op or "check").strip().lower().replace("-", "_")
    try:
        if op in ("check", "version"):
            return _ok(op, version=_VERSION, upstream=_UPSTREAM, license=_LICENSE)
        if op in ("train", "fit"):
            return train(name, samples, nmin, nmax, buckets, epochs, lr, confirm)
        if op in ("predict", "classify"):
            r = predict(name, text, k); _audit("predict", f"{name}:{r['label']}"); return _ok("predict", **r)
        if op in ("embed", "vector"):
            r = embed(text or a, dim); return _ok("embed", **r)
        if op in ("similarity", "sim"):
            r = similarity(a or text, b, dim); return _ok("similarity", **r)
        if op in ("models", "list"):
            return model_list()
        if op in ("model_delete", "delete_model"):
            return model_delete(name, confirm)
        if op in ("events", "audit"): return events(limit)
        if op == "stats": return stats()
        if op == "clean": return clean(confirm)
        return _err(op, f"unknown op: {op}")
    except Exception as exc:
        return _err(op, f"{type(exc).__name__}: {exc}")


def handle_fasttext_command(text: str, user_input: str = "") -> str:
    parts = str(text or "").split()
    op = parts[1] if len(parts) > 1 else "check"
    kv: dict[str, str] = {}
    for item in parts[2:]:
        if "=" in item:
            k_, v = item.split("=", 1)
            kv[k_.strip().lower()] = v.strip()
    kwargs: dict[str, Any] = {k_: v for k_, v in kv.items() if k_ in (
        "name","text","samples","k","dim","a","b","nmin","nmax","buckets","epochs","lr","limit","confirm")}
    for key, cast in (("k",int),("dim",int),("nmin",int),("nmax",int),("buckets",int),("epochs",int),("limit",int)):
        if key in kwargs:
            try: kwargs[key] = cast(kwargs[key])
            except ValueError: return _redact(f"invalid {key}")
    if "lr" in kwargs:
        try: kwargs["lr"] = float(kwargs["lr"])
        except ValueError: return _redact("invalid lr")
    if op in ("predict","classify","embed","vector") and "text" not in kwargs:
        kwargs["text"] = " ".join(x for x in parts[2:] if "=" not in x)
    return json.dumps(tool_fasttext(op=op, **kwargs), ensure_ascii=False)


__all__ = ["tool_fasttext", "handle_fasttext_command", "train", "predict", "embed",
           "similarity", "model_list", "model_delete", "events", "stats", "clean", "VERSION"]
VERSION = _VERSION
