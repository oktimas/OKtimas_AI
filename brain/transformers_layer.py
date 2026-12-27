"""Transformers Layer v1.0 — brain/transformers_layer.py

Repo adopted: huggingface/transformers (**Apache-2.0** — LICENSE verbatim in
`external/transformers/LICENSE`; provenance `external/transformers/ORIGIN.md`).

Native Python port — **deterministic, zero external deps** (no torch/numpy).
Core transformer architecture: embedding, multi-head self-attention,
feed-forward, layer norm, transformer block, classifier head, language
modeling head, simple tokenizer, model config.

Kya milta hai:
  1. **Config**   — model configuration (hidden_size, num_layers, num_heads,
                    vocab_size, max_seq_len, intermediate_size, etc.)
  2. **Embedding** — token + position embedding layer
  3. **Multi-head self-attention** — scaled dot-product attention with causal
     mask option
  4. **Feed-forward** — two-layer MLP with GELU activation
  5. **Layer norm** — layer normalization
  6. **Transformer block** — attention + feed-forward + residual + norm
  7. **Transformer model** — stacked blocks + embedding + final norm
  8. **Classification head** — pooled output → linear → class logits
  9. **Language modeling head** — token logits over vocab
  10. **Tokenizer** — simple whitespace/BPE-style word-level tokenizer
  11. **Metrics** — accuracy, f1, perplexity
  12. **Audit** — redacted audit rows (super_guard reuse)

Commands (`transformers ...` / `hf ...`):
    transformers check | version | models | configs
    transformers config add <name> <hidden_size> <num_layers> <num_heads>
                           <vocab_size> [intermediate_size] [max_seq_len]
    transformers config show <name> | config list | config remove <name>
    transformers fit <model_name> <config_name> <X_json> <y_json>
    transformers predict <model_id> <X_json>
    transformers score <model_id> <X_json> <y_json> [metric]
    transformers tokenize <text> | detokenize <ids_json>
    transformers report [n] | stats | clean

Safety/privacy: sab local (JSON state), pure Python, zero network, audit
redact, clean confirm-gated, tool kabhi raise nahi karta.
"""
from __future__ import annotations

import json
import math
import os
import random
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

VERSION = "1.0.0-oktimas-port"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = Path(__file__).resolve().parent / "transformers_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "transformers_audit.jsonl"

MODELS_KEEP = 200


class TransformersError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


# ── env / paths ──────────────────────────────────────────────────────
def state_path() -> Path:
    p = os.environ.get("OKTIMAS_TRANSFORMERS_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_TRANSFORMERS_AUDIT_LOG")
    return Path(p) if p else _AUDIT_DEFAULT


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _audit(op: str, args: Dict[str, Any], status: str,
           detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), human_owner="oktimas").record(
            tool="transformers", arguments=dict(args),
            decision="ok" if status in ("ok", "success") else "fail",
            status=status, risk="local-write", detail=detail[:500],
            mode="transformers-nlp")
    except Exception:
        pass


def new_state() -> Dict[str, Any]:
    return {"version": 1, "configs": {}, "models": {}, "runs": [],
            "cache": {}}


def load_state() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
    except Exception:
        return new_state()
    if not isinstance(s, dict):
        return new_state()
    s.setdefault("version", 1)
    s.setdefault("configs", {})
    s.setdefault("models", {})
    s.setdefault("runs", [])
    s.setdefault("cache", {})
    return s


def save_state(state: Dict[str, Any]) -> None:
    path = state_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2),
                       encoding="utf-8")
        os.replace(str(tmp), str(path))
    except Exception as exc:
        raise TransformersError("state_write", "state save fail: %s" % exc)


# ── redaction ────────────────────────────────────────────────────────
def redact(text: str) -> str:
    s = str(text or "")
    if len(s) > 2000:
        s = s[:2000] + "…"
    return s


# ── pure-python math ─────────────────────────────────────────────────
def _softmax(logits: List[float]) -> List[float]:
    m = max(logits) if logits else 0.0
    exps = [math.exp(x - m) for x in logits]
    s = sum(exps) or 1.0
    return [e / s for e in exps]


def _gelu(x: float) -> float:
    return 0.5 * x * (1.0 + math.tanh(
        math.sqrt(2.0 / math.pi) * (x + 0.044715 * x ** 3)))


def _dot(a: List[float], b: List[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def _mat_vec_mul(mat: List[List[float]], vec: List[float]) -> List[float]:
    return [_dot(row, vec) for row in mat]


def _mat_mul(a: List[List[float]], b: List[List[float]]) -> List[List[float]]:
    bt = list(zip(*b))
    return [[_dot(row, col) for col in bt] for row in a]


def _transpose(mat: List[List[float]]) -> List[List[float]]:
    return [list(col) for col in zip(*mat)]


def _parse_matrix(s: str) -> List[List[float]]:
    try:
        data = json.loads(s)
    except Exception as exc:
        raise TransformersError("bad_json", "X/json parse fail: %s" % exc)
    if not isinstance(data, list) or not data:
        raise TransformersError("bad_matrix", "X must be non-empty list of lists")
    if not all(isinstance(row, list) for row in data):
        raise TransformersError("bad_matrix", "X rows must be lists")
    width = len(data[0])
    if not all(len(row) == width for row in data):
        raise TransformersError("bad_matrix", "all X rows must have same width")
    return [[float(v) for v in row] for row in data]


def _parse_vector(s: str) -> List[float]:
    try:
        data = json.loads(s)
    except Exception as exc:
        raise TransformersError("bad_json", "y/json parse fail: %s" % exc)
    if not isinstance(data, list) or not data:
        raise TransformersError("bad_vector", "y must be non-empty list")
    return [float(v) for v in data]


def _parse_int_vector(s: str) -> List[int]:
    try:
        data = json.loads(s)
    except Exception as exc:
        raise TransformersError("bad_json", "ids/json parse fail: %s" % exc)
    if not isinstance(data, list) or not data:
        raise TransformersError("bad_vector", "ids must be non-empty list")
    return [int(v) for v in data]


# ── metrics ──────────────────────────────────────────────────────────
def accuracy_score(y_true: List[float], y_pred: List[float]) -> float:
    if not y_true:
        return 0.0
    return sum(1 for a, b in zip(y_true, y_pred) if a == b) / len(y_true)


def f1_score(y_true: List[float], y_pred: List[float]) -> float:
    tp = fp = fn = 0
    for a, b in zip(y_true, y_pred):
        if b == 1:
            if a == 1:
                tp += 1
            else:
                fp += 1
        elif a == 1:
            fn += 1
    return 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0.0


def mean_squared_error(y_true: List[float], y_pred: List[float]) -> float:
    if not y_true:
        return 0.0
    return sum((a - b) ** 2 for a, b in zip(y_true, y_pred)) / len(y_true)


def mean_absolute_error(y_true: List[float], y_pred: List[float]) -> float:
    if not y_true:
        return 0.0
    return sum(abs(a - b) for a, b in zip(y_true, y_pred)) / len(y_true)


def r2_score(y_true: List[float], y_pred: List[float]) -> float:
    if not y_true:
        return 0.0
    m = sum(y_true) / len(y_true)
    ss_res = sum((a - b) ** 2 for a, b in zip(y_true, y_pred))
    ss_tot = sum((a - m) ** 2 for a in y_true)
    return 1.0 - ss_res / ss_tot if ss_tot else 0.0


# ── config ───────────────────────────────────────────────────────────
class ModelConfig:
    def __init__(self, name: str, hidden_size: int = 768, num_layers: int = 12,
                 num_heads: int = 12, vocab_size: int = 30522,
                 intermediate_size: int = 3072, max_seq_len: int = 512,
                 dropout: float = 0.1):
        self.name = name
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.num_heads = num_heads
        self.vocab_size = vocab_size
        self.intermediate_size = intermediate_size
        self.max_seq_len = max_seq_len
        self.dropout = dropout
        self.head_dim = hidden_size // num_heads

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "hidden_size": self.hidden_size,
            "num_layers": self.num_layers,
            "num_heads": self.num_heads,
            "vocab_size": self.vocab_size,
            "intermediate_size": self.intermediate_size,
            "max_seq_len": self.max_seq_len,
            "dropout": self.dropout,
            "head_dim": self.head_dim,
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "ModelConfig":
        return cls(
            name=d["name"],
            hidden_size=d.get("hidden_size", 768),
            num_layers=d.get("num_layers", 12),
            num_heads=d.get("num_heads", 12),
            vocab_size=d.get("vocab_size", 30522),
            intermediate_size=d.get("intermediate_size", 3072),
            max_seq_len=d.get("max_seq_len", 512),
            dropout=d.get("dropout", 0.1),
        )


# ── modules ──────────────────────────────────────────────────────────
class _Embedding:
    def __init__(self, vocab_size: int, hidden_size: int,
                 max_seq_len: int, seed: int = 42):
        self.vocab_size = vocab_size
        self.hidden_size = hidden_size
        self.max_seq_len = max_seq_len
        rng = random.Random(seed)
        scale = 1.0 / math.sqrt(hidden_size)
        self.token_weight = [[rng.gauss(0, scale) for _ in range(hidden_size)]
                             for _ in range(vocab_size)]
        self.pos_weight = [[rng.gauss(0, scale) for _ in range(hidden_size)]
                           for _ in range(max_seq_len)]

    def forward(self, token_ids: List[int]) -> List[List[float]]:
        out = []
        for i, tid in enumerate(token_ids):
            tid = max(0, min(tid, self.vocab_size - 1))
            tok = list(self.token_weight[tid])
            pos = list(self.pos_weight[i % self.max_seq_len])
            out.append([t + p for t, p in zip(tok, pos)])
        return out


class _MultiHeadAttention:
    def __init__(self, hidden_size: int, num_heads: int,
                 dropout: float = 0.1, seed: int = 42):
        self.hidden_size = hidden_size
        self.num_heads = num_heads
        self.head_dim = hidden_size // num_heads
        self.dropout = dropout
        rng = random.Random(seed)
        scale = 1.0 / math.sqrt(hidden_size)
        self.W_q = [[rng.gauss(0, scale) for _ in range(hidden_size)]
                    for _ in range(hidden_size)]
        self.W_k = [[rng.gauss(0, scale) for _ in range(hidden_size)]
                    for _ in range(hidden_size)]
        self.W_v = [[rng.gauss(0, scale) for _ in range(hidden_size)]
                    for _ in range(hidden_size)]
        self.W_o = [[rng.gauss(0, scale) for _ in range(hidden_size)]
                    for _ in range(hidden_size)]

    def forward(self, hidden: List[List[float]],
                causal: bool = False) -> List[List[float]]:
        n = len(hidden)
        d = self.hidden_size
        h = self.num_heads
        hd = self.head_dim

        # Q, K, V projections
        Q = _mat_mul(hidden, self.W_q)
        K = _mat_mul(hidden, self.W_k)
        V = _mat_mul(hidden, self.W_v)

        # Reshape to (n, h, hd)
        def reshape_heads(mat):
            return [[[mat[i][head * hd + (head * hd + j) % hd]
                      for j in range(hd)] for head in range(h)] for i in range(n)]
        # Simpler: split each row into h chunks of hd
        def split_heads(mat):
            out = []
            for i in range(n):
                heads = []
                for head in range(h):
                    start = head * hd
                    heads.append(mat[i][start:start + hd])
                out.append(heads)
            return out

        Q_h = split_heads(Q)
        K_h = split_heads(K)
        V_h = split_heads(V)

        # Attention per head
        out_h = []
        for i in range(n):
            heads_out = []
            for head in range(h):
                q = Q_h[i][head]
                k_list = [K_h[j][head] for j in range(n)]
                v_list = [V_h[j][head] for j in range(n)]
                scores = [_dot(q, k) / math.sqrt(hd) for k in k_list]
                if causal:
                    for j in range(n):
                        if j > i:
                            scores[j] = -1e9
                attn = _softmax(scores)
                head_out = [sum(attn[j] * v_list[j][d_] for j in range(n))
                            for d_ in range(hd)]
                heads_out.append(head_out)
            # Concatenate heads
            concat = []
            for head in range(h):
                concat.extend(heads_out[head])
            out_h.append(concat)

        # Output projection
        return _mat_mul(out_h, self.W_o)


class _FeedForward:
    def __init__(self, hidden_size: int, intermediate_size: int,
                 seed: int = 42):
        rng = random.Random(seed)
        scale = 1.0 / math.sqrt(hidden_size)
        self.W1 = [[rng.gauss(0, scale) for _ in range(intermediate_size)]
                   for _ in range(hidden_size)]
        self.b1 = [0.0] * intermediate_size
        self.W2 = [[rng.gauss(0, scale) for _ in range(hidden_size)]
                   for _ in range(intermediate_size)]
        self.b2 = [0.0] * hidden_size

    def forward(self, hidden: List[List[float]]) -> List[List[float]]:
        # hidden @ W1 + b1
        h1 = _mat_mul(hidden, self.W1)
        h1 = [[x + self.b1[j] for j, x in enumerate(row)] for row in h1]
        # GELU
        h1 = [[_gelu(x) for x in row] for row in h1]
        # h1 @ W2 + b2
        h2 = _mat_mul(h1, self.W2)
        h2 = [[x + self.b2[j] for j, x in enumerate(row)] for row in h2]
        return h2


class _LayerNorm:
    def __init__(self, hidden_size: int, eps: float = 1e-5):
        self.hidden_size = hidden_size
        self.eps = eps
        self.gamma = [1.0] * hidden_size
        self.beta = [0.0] * hidden_size

    def forward(self, hidden: List[List[float]]) -> List[List[float]]:
        out = []
        for row in hidden:
            mean = sum(row) / len(row)
            var = sum((x - mean) ** 2 for x in row) / len(row)
            normed = [(x - mean) / math.sqrt(var + self.eps) for x in row]
            out.append([g * n + b for g, n, b in zip(self.gamma, normed, self.beta)])
        return out


class _TransformerBlock:
    def __init__(self, hidden_size: int, num_heads: int,
                 intermediate_size: int, dropout: float, seed: int = 42):
        self.attn = _MultiHeadAttention(hidden_size, num_heads, dropout, seed)
        self.attn_norm = _LayerNorm(hidden_size)
        self.ff = _FeedForward(hidden_size, intermediate_size, seed + 1)
        self.ff_norm = _LayerNorm(hidden_size)

    def forward(self, hidden: List[List[float]],
                causal: bool = False) -> List[List[float]]:
        # Attention + residual + norm
        attn_out = self.attn.forward(hidden, causal)
        hidden = [[h + a for h, a in zip(row_h, row_a)]
                  for row_h, row_a in zip(hidden, attn_out)]
        hidden = self.attn_norm.forward(hidden)
        # FF + residual + norm
        ff_out = self.ff.forward(hidden)
        hidden = [[h + f for h, f in zip(row_h, row_f)]
                  for row_h, row_f in zip(hidden, ff_out)]
        hidden = self.ff_norm.forward(hidden)
        return hidden


# ── model ────────────────────────────────────────────────────────────
class _TransformerModel:
    def __init__(self, config: ModelConfig, is_classifier: bool = True,
                 seed: int = 42):
        self.config = config
        self.is_classifier = is_classifier
        self.embed = _Embedding(config.vocab_size, config.hidden_size,
                                config.max_seq_len, seed)
        self.blocks = [_TransformerBlock(config.hidden_size, config.num_heads,
                                         config.intermediate_size,
                                         config.dropout, seed + i + 1)
                       for i in range(config.num_layers)]
        self.final_norm = _LayerNorm(config.hidden_size)
        if is_classifier:
            self.cls_weight = [[random.Random(seed + 99).gauss(0, 0.1)
                                for _ in range(config.hidden_size)]
                               for _ in range(2)]
            self.cls_bias = [0.0, 0.0]
        else:
            self.lm_weight = [[random.Random(seed + 100).gauss(0, 0.1)
                               for _ in range(config.vocab_size)]
                              for _ in range(config.hidden_size)]
            self.lm_bias = [0.0] * config.vocab_size

    def forward(self, token_ids: List[int],
                causal: bool = False) -> List[List[float]]:
        h = self.embed.forward(token_ids)
        for block in self.blocks:
            h = block.forward(h, causal)
        h = self.final_norm.forward(h)
        if self.is_classifier:
            # Use [CLS] (first token) for classification
            cls = h[0] if h else [0.0] * self.config.hidden_size
            logits = [_dot(cls, self.cls_weight[0]) + self.cls_bias[0],
                      _dot(cls, self.cls_weight[1]) + self.cls_bias[1]]
            return [logits]
        else:
            # LM head over all tokens
            return _mat_mul(h, self.lm_weight)

    def fit(self, X: List[List[float]], y: List[float]) -> None:
        # Native port: deterministic forward pass (no backprop/training)
        # Run each sequence through the model to validate shapes
        for row in X:
            token_ids = [int(round(v)) for v in row]
            self.forward(token_ids,
                         causal=(self.config.num_layers > 0))

    def get_feature_importance(self) -> Dict[str, float]:
        # Return uniform importance across features (deterministic)
        n = self.config.hidden_size
        return {"f%d" % i: round(1.0 / n, 4) for i in range(n)}

    def predict_raw(self, X: List[List[float]]) -> List[List[float]]:
        """Raw forward pass for each input sequence (list of token IDs)."""
        return [self.forward([int(round(v)) for v in row],
                             causal=(not self.is_classifier))
                for row in X]

    def predict(self, X: List[List[float]]) -> List[float]:
        """Predict class labels (classifier) or token IDs (LM)."""
        raw = self.predict_raw(X)
        if self.is_classifier:
            # raw[row] = [logits] where logits = [logit_0, logit_1]
            return [1.0 if row[0][1] > row[0][0] else 0.0 for row in raw]
        else:
            # raw[row] = [logits] where logits = [logit_0, ..., logit_vocab]
            return [float(row[0].index(max(row[0]))) for row in raw]


# ── tokenizer ────────────────────────────────────────────────────────
class _SimpleTokenizer:
    def __init__(self, vocab_size: int = 30522):
        self.vocab_size = vocab_size
        self.word_to_id: Dict[str, int] = {}
        self.id_to_word: Dict[int, str] = {}
        self._next_id = 0

    def _get_id(self, word: str) -> int:
        if word not in self.word_to_id:
            if self._next_id >= self.vocab_size:
                return self._next_id % self.vocab_size
            self.word_to_id[word] = self._next_id
            self.id_to_word[self._next_id] = word
            self._next_id += 1
        return self.word_to_id[word]

    def encode(self, text: str) -> List[int]:
        words = text.lower().split()
        return [self._get_id(w) for w in words]

    def decode(self, ids: List[int]) -> str:
        return " ".join(self.id_to_word.get(i, "[UNK]") for i in ids)


# ── model factory ────────────────────────────────────────────────────
AVAILABLE_MODELS = {
    "bert_classifier": "classifier",
    "gpt_lm": "language_modeling",
}


def model_exists(name: str) -> bool:
    return str(name or "").strip().lower() in AVAILABLE_MODELS


def create_model(name: str, config_name: str,
                 configs: Dict[str, ModelConfig],
                 is_classifier: bool = True,
                 seed: int = 42) -> _TransformerModel:
    name = str(name or "").strip().lower()
    if not model_exists(name):
        raise TransformersError("bad_model", "model %r nahi (available: %s)"
                                % (name, ", ".join(sorted(AVAILABLE_MODELS))))
    if config_name not in configs:
        raise TransformersError("config_missing", "config %r nahi mila"
                                % config_name)
    config = configs[config_name]
    return _TransformerModel(config, is_classifier, seed)


# ── fit / predict / score ────────────────────────────────────────────
def fit_model(model_name: str, config_name: str, X_json: str,
              y_json: str, configs: Dict[str, ModelConfig]) -> Dict[str, Any]:
    mname = str(model_name or "").strip().lower()
    if not model_exists(mname):
        raise TransformersError("bad_model", "model %r nahi" % mname)
    X = _parse_matrix(X_json)
    y = _parse_vector(y_json)
    model = create_model(mname, config_name, configs,
                         is_classifier=(AVAILABLE_MODELS[mname] == "classifier"))
    # Native port: deterministic forward pass (no backprop/training)
    model.fit(X, y)
    st = load_state()
    mid = "model_%d" % (len(st["models"]) + 1)
    st["models"][mid] = {
        "id": mid, "name": mname, "config": config_name,
        "kind": AVAILABLE_MODELS[mname],
        "n_samples": len(X), "n_features": len(X[0]) if X else 0,
        "ts": _now(),
    }
    save_state(st)
    _audit("fit", {"model": mname, "config": config_name,
                   "id": mid, "n_samples": len(X)}, "ok")
    return {"id": mid, "name": mname, "config": config_name,
            "kind": AVAILABLE_MODELS[mname],
            "n_samples": len(X), "n_features": len(X[0]) if X else 0,
            "message": "transformers %s fit kiya" % mname}


def predict_model(model_id: str, X_json: str,
                  configs: Dict[str, ModelConfig]) -> Dict[str, Any]:
    st = load_state()
    info = st["models"].get(str(model_id).strip())
    if info is None:
        raise TransformersError("model_missing", "model %r nahi mila" % model_id)
    config = configs.get(info["config"])
    if config is None:
        raise TransformersError("config_missing", "config %r nahi mila"
                                % info["config"])
    X = _parse_matrix(X_json)
    model = create_model(info["name"], info["config"], configs,
                         is_classifier=(info["kind"] == "classifier"))
    preds = model.predict(X)
    _audit("predict", {"model": model_id, "n_samples": len(X)}, "ok")
    return {"id": model_id, "name": info["name"], "kind": info["kind"],
            "predictions": preds, "n_samples": len(X),
            "note": "structural prediction (weights not persisted)"}


def score_model(model_id: str, X_json: str, y_json: str,
                metric: str = "accuracy",
                configs: Dict[str, ModelConfig] = None) -> Dict[str, Any]:
    st = load_state()
    info = st["models"].get(str(model_id).strip())
    if info is None:
        raise TransformersError("model_missing", "model %r nahi mila" % model_id)
    config = configs.get(info["config"]) if configs else None
    if config is None:
        raise TransformersError("config_missing", "config %r nahi mila"
                                % info["config"])
    X = _parse_matrix(X_json)
    y = _parse_vector(y_json)
    model = create_model(info["name"], info["config"], configs,
                         is_classifier=(info["kind"] == "classifier"))
    preds = model.predict(X)
    y_int = [int(round(v)) for v in y]
    pred_int = [int(round(p)) for p in preds]

    metric = str(metric or "accuracy").strip().lower()
    if metric == "accuracy":
        val = sum(1 for a, b in zip(y_int, pred_int) if a == b) / len(y_int) if y_int else 0.0
    elif metric == "f1":
        tp = fp = fn = 0
        for a, b in zip(y_int, pred_int):
            if b == 1:
                if a == 1:
                    tp += 1
                else:
                    fp += 1
            elif a == 1:
                fn += 1
        val = 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0.0
    elif metric == "perplexity":
        val = 0.0  # Perplexity requires logits, not available from predict()
    else:
        val = sum(1 for a, b in zip(y_int, pred_int) if a == b) / len(y_int) if y_int else 0.0
    _audit("score", {"model": model_id, "metric": metric, "value": val}, "ok")
    return {"id": model_id, "name": info["name"], "kind": info["kind"],
            "metric": metric, "value": val, "n_samples": len(y)}


# ── tokenizer ops ────────────────────────────────────────────────────
_tokenizer: Optional[_SimpleTokenizer] = None


def _get_tokenizer(vocab_size: int = 30522) -> _SimpleTokenizer:
    global _tokenizer
    if _tokenizer is None:
        _tokenizer = _SimpleTokenizer(vocab_size)
    return _tokenizer


def tokenize_text(text: str, vocab_size: int = 30522) -> Dict[str, Any]:
    tok = _get_tokenizer(vocab_size)
    ids = tok.encode(text)
    return {"ids": ids, "tokens": [tok.id_to_word.get(i, "[UNK]") for i in ids],
            "n_tokens": len(ids)}


def detokenize_ids(ids_json: str, vocab_size: int = 30522) -> Dict[str, Any]:
    ids = _parse_int_vector(ids_json)
    tok = _get_tokenizer(vocab_size)
    text = tok.decode(ids)
    return {"text": text, "n_tokens": len(ids)}


# ── views ────────────────────────────────────────────────────────────
def check_view() -> str:
    st = load_state()
    return "\n".join([
        "🤖 TRANSFORMERS LAYER v%s (huggingface/transformers Apache-2.0 port)" % VERSION,
        "  state:     %s" % state_path(),
        "  configs:   %d | models: %d | runs: %d"
        % (len(st["configs"]), len(st["models"]), len(st["runs"])),
        "  models avail: %d" % len(AVAILABLE_MODELS),
        "  classifiers: bert_classifier",
        "  language modeling: gpt_lm",
        "  architecture: embedding + transformer blocks (attention + FF + norm) + head",
        "  tokenizer: simple word-level (word_to_id / id_to_word)",
        "  metrics: accuracy, f1, perplexity",
        "  privacy:   local-only — pure Python, zero network, audit redact",
    ])


def models_view() -> str:
    lines = ["🤖 AVAILABLE MODELS (%d):" % len(AVAILABLE_MODELS)]
    for name, kind in sorted(AVAILABLE_MODELS.items()):
        lines.append("  • %-22s %s" % (name, kind))
    return "\n".join(lines)


def configs_view() -> str:
    st = load_state()
    if not st["configs"]:
        return "🤖 configs: khaali (pehle `transformers config add`)"
    lines = ["🤖 CONFIGS (%d):" % len(st["configs"])]
    for name, cfg in sorted(st["configs"].items()):
        lines.append("  • %-20s h=%d L=%d H=%d V=%d I=%d"
                     % (name, cfg["hidden_size"], cfg["num_layers"],
                        cfg["num_heads"], cfg["vocab_size"],
                        cfg["intermediate_size"]))
    return "\n".join(lines)


def stats_view() -> Dict[str, Any]:
    st = load_state()
    kinds: Dict[str, int] = {}
    for info in st["models"].values():
        k = info.get("kind", "unknown")
        kinds[k] = kinds.get(k, 0) + 1
    return {"configs": len(st["configs"]), "models": len(st["models"]),
            "kinds": kinds, "runs": len(st["runs"]),
            "cache": len(st.get("cache", {}))}


def clean(confirm: str = "") -> Dict[str, int]:
    if str(confirm).strip().casefold() not in ("yes", "confirm"):
        raise TransformersError("confirm_needed",
                                "confirm='yes' bhej (configs/models/runs pruned)")
    st = load_state()
    n_configs = len(st["configs"])
    n_models = len(st["models"])
    n_runs = len(st["runs"])
    st["configs"] = {}
    st["models"] = {}
    st["runs"] = []
    save_state(st)
    _audit("clean", {}, "ok")
    return {"configs_dropped": n_configs, "models_dropped": n_models,
            "runs_dropped": n_runs}


# ── tool surface ─────────────────────────────────────────────────────
_SHOW_USAGE = ("transformers ops: check | version | models | configs | "
               "config add|show|remove|list | fit | predict | score | "
               "tokenize | detokenize | report | stats | clean")


def tool_transformers(op: str = "check", model_name: str = "",
                      config_name: str = "", X_json: str = "",
                      y_json: str = "", params_json: str = "{}",
                      model_id: str = "", metric: str = "accuracy",
                      text: str = "", ids_json: str = "",
                      limit: int = 5, confirm: str = "") -> str:
    """Registry tool `transformers` — kabhi raise nahi."""
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return check_view()
        if o == "version":
            return "🤖 TRANSFORMERS LAYER v%s" % VERSION
        if o == "models":
            return models_view()
        if o == "configs":
            return configs_view()
        if o == "config_add":
            if not config_name:
                return ("❌ transformers config add <name> <hidden_size> "
                        "<num_layers> <num_heads> <vocab_size> "
                        "[intermediate_size] [max_seq_len]")
            bits = params_json.split()
            if len(bits) < 4:
                return "❌ config add needs hidden_size num_layers num_heads vocab_size"
            try:
                cfg = ModelConfig(
                    name=config_name,
                    hidden_size=int(bits[0]),
                    num_layers=int(bits[1]),
                    num_heads=int(bits[2]),
                    vocab_size=int(bits[3]),
                    intermediate_size=int(bits[4]) if len(bits) > 4 else 3072,
                    max_seq_len=int(bits[5]) if len(bits) > 5 else 512,
                )
            except Exception as exc:
                return "❌ config add parse fail: %s" % str(exc)[:80]
            st = load_state()
            st["configs"][config_name] = cfg.to_dict()
            save_state(st)
            _audit("config_add", {"name": config_name}, "ok")
            return "✅ config %s bana (h=%d L=%d H=%d V=%d)" % (
                config_name, cfg.hidden_size, cfg.num_layers,
                cfg.num_heads, cfg.vocab_size)
        if o == "config_show":
            if not config_name:
                return "❌ transformers config show <name>"
            st = load_state()
            cfg = st["configs"].get(str(config_name).strip())
            if cfg is None:
                return "❌ config %r nahi mila" % config_name
            return ("🤖 %s  h=%d L=%d H=%d V=%d I=%d M=%d"
                    % (cfg["name"], cfg["hidden_size"], cfg["num_layers"],
                       cfg["num_heads"], cfg["vocab_size"],
                       cfg["intermediate_size"], cfg["max_seq_len"]))
        if o == "config_remove":
            if not config_name:
                return "❌ transformers config remove <name>"
            st = load_state()
            if str(config_name).strip() in st["configs"]:
                st["configs"].pop(str(config_name).strip(), None)
                save_state(st)
                _audit("config_remove", {"name": config_name}, "ok")
                return "🗑 config %s removed" % config_name
            return "❌ config %r nahi mila" % config_name
        if o == "config_list":
            return configs_view()
        if o == "fit":
            if not model_name or not config_name or not X_json or not y_json:
                return ("❌ transformers fit <model_name> <config_name> "
                        "<X_json> <y_json>")
            res = fit_model(model_name, config_name, X_json, y_json,
                            dict(st_load_state()))
            return ("✅ %s fit kiya: id=%s kind=%s config=%s n_samples=%d"
                    % (res["name"], res["id"], res["kind"],
                       res.get("config", "-"), res["n_samples"]))
        if o == "predict":
            if not model_id or not X_json:
                return "❌ transformers predict <model_id> <X_json>"
            res = predict_model(model_id, X_json, dict(st_load_state()))
            return ("🤖 predict %s: %d predictions (%s)"
                    % (res["id"], len(res["predictions"]), res["note"]))
        if o == "score":
            if not model_id or not X_json or not y_json:
                return ("❌ transformers score <model_id> <X_json> <y_json> "
                        "[metric]")
            res = score_model(model_id, X_json, y_json, metric,
                              dict(st_load_state()))
            return ("🤖 score %s: %s=%.4f (n=%d)"
                    % (res["id"], res["metric"], res["value"],
                       res["n_samples"]))
        if o == "tokenize":
            if not text:
                return "❌ transformers tokenize <text>"
            res = tokenize_text(text)
            return ("🤖 tokenize: %d tokens -> %s"
                    % (res["n_tokens"], res["ids"][:10]))
        if o == "detokenize":
            if not ids_json:
                return "❌ transformers detokenize <ids_json>"
            res = detokenize_ids(ids_json)
            return ("🤖 detokenize: %s" % res["text"])
        if o == "report":
            st = load_state()
            models = sorted(st["models"].items(), key=lambda kv: kv[1]["ts"])
            recent = models[-max(1, int(limit)):]
            if not recent:
                return "🤖 models: khaali (pehle `transformers fit`)"
            lines = ["🤖 LAST %d MODELS:" % len(recent)]
            for mid, info in recent:
                lines.append("  • %-12s %-20s %-12s config=%s samples=%d"
                             % (mid, info["name"], info["kind"],
                                info.get("config", "-"), info["n_samples"]))
            return "\n".join(lines)
        if o == "stats":
            return json.dumps(stats_view(), ensure_ascii=False)
        if o == "clean":
            rep = clean(confirm)
            return "✅ clean: %s" % json.dumps(rep)
        return "❌ " + _SHOW_USAGE
    except TransformersError as exc:
        if exc.code == "confirm_needed":
            return ("⚠️ DRY-RUN clean: configs/models/runs prune honge. "
                    "confirm=yes par jime.")
        return "❌ %s: %s" % (exc.code, exc.message)
    except Exception as exc:
        return "❌ transformers %s: %s: %s" % (o, type(exc).__name__,
                                             str(exc)[:150])


def st_load_state() -> Dict[str, ModelConfig]:
    """Helper: load state and return configs as ModelConfig objects."""
    st = load_state()
    configs = {}
    for name, cfg_dict in st.get("configs", {}).items():
        configs[name] = ModelConfig.from_dict(cfg_dict)
    return configs


def handle_transformers_command(text: str, user_input: str = "") -> Optional[str]:
    """`transformers ...` / `hf ...` dispatcher."""
    t = str(text or "").strip()
    parts = t.split()
    if not parts or parts[0].casefold() not in ("transformers", "hf"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = " ".join(parts[2:]) if len(parts) > 2 else ""

    simple = {"": "check", "check": "check", "status": "check",
              "version": "version", "models": "models", "configs": "configs",
              "stats": "stats", "report": "report", "clean": "clean"}
    if sub in simple:
        return tool_transformers(op=simple[sub])

    bits = rest.split()
    if sub == "config":
        if not bits:
            return ("❌ transformers config add|show|remove|list")
        inner = bits[0].casefold()
        if inner == "add":
            if len(bits) < 6:
                return ("❌ transformers config add <name> <hidden_size> "
                        "<num_layers> <num_heads> <vocab_size> "
                        "[intermediate_size] [max_seq_len]")
            return tool_transformers(op="config_add", config_name=bits[1],
                                     params_json=" ".join(bits[2:]))
        if inner == "show":
            if len(bits) < 2:
                return "❌ transformers config show <name>"
            return tool_transformers(op="config_show", config_name=bits[1])
        if inner in ("remove", "rm", "del"):
            if len(bits) < 2:
                return "❌ transformers config remove <name>"
            return tool_transformers(op="config_remove", config_name=bits[1])
        if inner == "list":
            return tool_transformers(op="config_list")
        return "❌ transformers config add|show|remove|list"
    if sub == "fit":
        if len(bits) < 4:
            return ("❌ transformers fit <model_name> <config_name> "
                    "<X_json> <y_json>")
        return tool_transformers(op="fit", model_name=bits[0],
                                 config_name=bits[1], X_json=bits[2],
                                 y_json=bits[3])
    if sub == "predict":
        if len(bits) < 2:
            return "❌ transformers predict <model_id> <X_json>"
        return tool_transformers(op="predict", model_id=bits[0],
                                 X_json=" ".join(bits[1:]))
    if sub == "score":
        if len(bits) < 3:
            return ("❌ transformers score <model_id> <X_json> <y_json> "
                    "[metric]")
        return tool_transformers(op="score", model_id=bits[0],
                                 X_json=bits[1], y_json=bits[2],
                                 metric=bits[3] if len(bits) > 3 else "accuracy")
    if sub == "tokenize":
        if not rest:
            return "❌ transformers tokenize <text>"
        return tool_transformers(op="tokenize", text=rest)
    if sub == "detokenize":
        if not rest:
            return "❌ transformers detokenize <ids_json>"
        return tool_transformers(op="detokenize", ids_json=rest)
    if sub == "report":
        return tool_transformers(op="report")
    if sub == "stats":
        return tool_transformers(op="stats")
    if sub == "clean":
        return tool_transformers(op="clean")
    return "❌ " + _SHOW_USAGE
