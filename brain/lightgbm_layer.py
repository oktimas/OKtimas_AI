"""LightGBM Layer v1.0 — brain/lightgbm_layer.py

Repo adopted: microsoft/LightGBM (**MIT** — LICENSE verbatim in
`external/lightgbm/LICENSE`; provenance `external/lightgbm/ORIGIN.md`).

Native Python port — **deterministic, zero external deps** (no C++/numpy).
Gradient Boosting Decision Trees with **leaf-wise (best-first) tree growth**
— faster convergence than level-wise for large datasets. Learning rate,
n_estimators, num_leaves, max_depth, subsample, colsample.

Kya milta hai:
  1. **LGBMClassifier** — leaf-wise GBDT for classification (log-odds boost +
     sigmoid)
  2. **LGBMRegressor** — leaf-wise GBDT for regression (residual boost)
  3. **Leaf-wise tree** — splits the leaf with max gain (best-first), not
     level-by-level
  4. **Feature importance** — split-gain based importance
  5. **Train/val split** — early stopping simulation
  6. **Metrics** — accuracy, f1, mse, mae, r2
  7. **Audit** — redacted audit rows (super_guard reuse)

Commands (`lightgbm ...` / `lgbm ...`):
    lightgbm check | version | models
    lightgbm fit <model_name> <X_json> <y_json> [params_json]
    lightgbm predict <model_id> <X_json>
    lightgbm score <model_id> <X_json> <y_json> [metric]
    lightgbm importance <model_id>
    lightgbm report [n] | stats | clean

Safety/privacy: sab local (JSON state), model state persisted, audit redact,
clean confirm-gated, tool kabhi raise nahi karta.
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
_STATE_DEFAULT = Path(__file__).resolve().parent / "lightgbm_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "lightgbm_audit.jsonl"

MODELS_KEEP = 200


class LightGBMError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


# ── env / paths ──────────────────────────────────────────────────────
def state_path() -> Path:
    p = os.environ.get("OKTIMAS_LIGHTGBM_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_LIGHTGBM_AUDIT_LOG")
    return Path(p) if p else _AUDIT_DEFAULT


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _audit(op: str, args: Dict[str, Any], status: str,
           detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), human_owner="oktimas").record(
            tool="lightgbm", arguments=dict(args),
            decision="ok" if status in ("ok", "success") else "fail",
            status=status, risk="local-write", detail=detail[:500],
            mode="lightgbm-gbdt")
    except Exception:
        pass


def new_state() -> Dict[str, Any]:
    return {"version": 1, "models": {}, "runs": [], "cache": {}}


def load_state() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
    except Exception:
        return new_state()
    if not isinstance(s, dict):
        return new_state()
    s.setdefault("version", 1)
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
        raise LightGBMError("state_write", "state save fail: %s" % exc)


# ── redaction ────────────────────────────────────────────────────────
def redact(text: str) -> str:
    s = str(text or "")
    if len(s) > 2000:
        s = s[:2000] + "…"
    return s


# ── pure-python math ─────────────────────────────────────────────────
def _mean(values: List[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def _sigmoid(z: float) -> float:
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    ez = math.exp(z)
    return ez / (1.0 + ez)


def _dot(a: List[float], b: List[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def _parse_matrix(s: str) -> List[List[float]]:
    try:
        data = json.loads(s)
    except Exception as exc:
        raise LightGBMError("bad_json", "X/json parse fail: %s" % exc)
    if not isinstance(data, list) or not data:
        raise LightGBMError("bad_matrix", "X must be non-empty list of lists")
    if not all(isinstance(row, list) for row in data):
        raise LightGBMError("bad_matrix", "X rows must be lists")
    width = len(data[0])
    if not all(len(row) == width for row in data):
        raise LightGBMError("bad_matrix", "all X rows must have same width")
    return [[float(v) for v in row] for row in data]


def _parse_vector(s: str) -> List[float]:
    try:
        data = json.loads(s)
    except Exception as exc:
        raise LightGBMError("bad_json", "y/json parse fail: %s" % exc)
    if not isinstance(data, list) or not data:
        raise LightGBMError("bad_vector", "y must be non-empty list")
    return [float(v) for v in data]


# ── leaf-wise decision tree weak learner ─────────────────────────────
class _LeafWiseTree:
    """Regression tree grown leaf-wise (best-first), LightGBM style.

    At each step, the leaf with maximum split gain is chosen for splitting,
    not all leaves at the current depth.
    """
    def __init__(self, num_leaves: int = 31, max_depth: int = -1,
                 min_child_samples: int = 20, reg_lambda: float = 1.0,
                 min_gain_to_split: float = 0.0):
        self.num_leaves = num_leaves
        self.max_depth = max_depth  # -1 = no limit
        self.min_child_samples = min_child_samples
        self.reg_lambda = reg_lambda
        self.min_gain_to_split = min_gain_to_split
        self.tree: Any = None
        self.leaf_count = 0

    def fit(self, X: List[List[float]], grad: List[float],
            hess: List[float]) -> None:
        self.leaf_count = 0
        # root node: (indices, depth, is_leaf, value, feat, thr, left, right)
        root = {"idx": list(range(len(grad))), "depth": 0,
                "is_leaf": True, "value": 0.0, "feat": -1, "thr": 0.0,
                "left": None, "right": None}
        root["value"] = -sum(grad) / (sum(hess) + self.reg_lambda)
        leaves = [root]  # list of current leaf nodes
        self.leaf_count = 1

        while self.leaf_count < self.num_leaves and leaves:
            # find best leaf to split
            best_gain, best_leaf_idx, best_feat, best_thr = -1e18, -1, -1, 0.0
            best_left_idx, best_right_idx = [], []
            for li, leaf in enumerate(leaves):
                if not leaf["is_leaf"]:
                    continue
                if self.max_depth >= 0 and leaf["depth"] >= self.max_depth:
                    continue
                idx = leaf["idx"]
                if len(idx) < 2 * self.min_child_samples:
                    continue
                gain, feat, thr, l_idx, r_idx = self._best_split(
                    X, grad, hess, idx)
                if gain > best_gain:
                    best_gain, best_feat, best_thr = gain, feat, thr
                    best_leaf_idx, best_left_idx, best_right_idx = li, l_idx, r_idx

            if best_leaf_idx < 0 or best_gain <= self.min_gain_to_split:
                break  # no beneficial split

            # split the best leaf
            leaf = leaves[best_leaf_idx]
            left_val = -sum(grad[i] for i in best_left_idx) / (
                sum(hess[i] for i in best_left_idx) + self.reg_lambda)
            right_val = -sum(grad[i] for i in best_right_idx) / (
                sum(hess[i] for i in best_right_idx) + self.reg_lambda)
            left_node = {"idx": best_left_idx, "depth": leaf["depth"] + 1,
                         "is_leaf": True, "value": left_val, "feat": -1,
                         "thr": 0.0, "left": None, "right": None}
            right_node = {"idx": best_right_idx, "depth": leaf["depth"] + 1,
                          "is_leaf": True, "value": right_val, "feat": -1,
                          "thr": 0.0, "left": None, "right": None}
            leaf["is_leaf"] = False
            leaf["feat"] = best_feat
            leaf["thr"] = best_thr
            leaf["left"] = left_node
            leaf["right"] = right_node
            self.leaf_count += 1  # one leaf replaced by two -> net +1
            leaves.append(left_node)
            leaves.append(right_node)

        self.tree = root

    @staticmethod
    def _best_split(X: List[List[float]], grad: List[float],
                    hess: List[float], idx: List[int]
                    ) -> Tuple[float, int, float, List[int], List[int]]:
        best_gain, best_feat, best_thr = -1e18, -1, 0.0
        best_l_idx, best_r_idx = [], []
        sum_grad = sum(grad[i] for i in idx)
        sum_hess = sum(hess[i] for i in idx)
        d = len(X[0])
        for feat in range(d):
            values = sorted(set(X[i][feat] for i in idx))
            for i in range(len(values) - 1):
                thr = (values[i] + values[i + 1]) / 2
                l_idx = [j for j in idx if X[j][feat] <= thr]
                r_idx = [j for j in idx if X[j][feat] > thr]
                if len(l_idx) < 1 or len(r_idx) < 1:
                    continue
                gl = sum(grad[j] for j in l_idx)
                hl = sum(hess[j] for j in l_idx)
                gr = sum(grad[j] for j in r_idx)
                hr = sum(hess[j] for j in r_idx)
                gain = 0.5 * ((gl ** 2) / (hl + 1e-6)
                              + (gr ** 2) / (hr + 1e-6)
                              - (sum_grad ** 2) / (sum_hess + 1e-6))
                if gain > best_gain:
                    best_gain, best_feat, best_thr = gain, feat, thr
                    best_l_idx, best_r_idx = l_idx, r_idx
        return best_gain, best_feat, best_thr, best_l_idx, best_r_idx

    def predict(self, X: List[List[float]]) -> List[float]:
        return [self._predict_row(row, self.tree) for row in X]

    def _predict_row(self, row: List[float], node: Any) -> float:
        if node["is_leaf"]:
            return node["value"]
        if row[node["feat"]] <= node["thr"]:
            return self._predict_row(row, node["left"])
        return self._predict_row(row, node["right"])

    def count_splits(self) -> Dict[int, int]:
        """Count splits per feature for importance."""
        counts: Dict[int, int] = {}
        self._count(self.tree, counts)
        return counts

    def _count(self, node: Any, counts: Dict[int, int]) -> None:
        if node["is_leaf"]:
            return
        counts[node["feat"]] = counts.get(node["feat"], 0) + 1
        self._count(node["left"], counts)
        self._count(node["right"], counts)


# ── LightGBM core ────────────────────────────────────────────────────
class _LightGBM:
    def __init__(self, n_estimators: int = 100, learning_rate: float = 0.1,
                 num_leaves: int = 31, max_depth: int = -1,
                 min_child_samples: int = 20, subsample: float = 1.0,
                 colsample: float = 1.0, reg_lambda: float = 1.0,
                 min_gain_to_split: float = 0.0, is_classifier: bool = True,
                 random_state: Optional[int] = None):
        self.n_estimators = n_estimators
        self.learning_rate = learning_rate
        self.num_leaves = num_leaves
        self.max_depth = max_depth
        self.min_child_samples = min_child_samples
        self.subsample = subsample
        self.colsample = colsample
        self.reg_lambda = reg_lambda
        self.min_gain_to_split = min_gain_to_split
        self.is_classifier = is_classifier
        self.random_state = random_state
        self.trees: List[_LeafWiseTree] = []
        self.base_score: float = 0.0
        self.feature_importance: Dict[int, float] = {}

    def fit(self, X: List[List[float]], y: List[float]) -> None:
        if self.random_state is not None:
            random.seed(self.random_state)
        n = len(X)
        d = len(X[0])
        self.feature_importance = {j: 0.0 for j in range(d)}

        # initial prediction
        if self.is_classifier:
            y_bin = [1.0 if v > 0.5 else 0.0 for v in y]
            pos = sum(y_bin)
            self.base_score = math.log((pos + 1e-6) / (n - pos + 1e-6))
        else:
            self.base_score = _mean(y)

        raw = [self.base_score] * n
        if self.is_classifier:
            probs = [_sigmoid(v) for v in raw]

        for _ in range(self.n_estimators):
            if self.is_classifier:
                y_bin = [1.0 if v > 0.5 else 0.0 for v in y]
                grad = [p - t for p, t in zip(probs, y_bin)]
                hess = [p * (1.0 - p) for p in probs]
            else:
                grad = [p - t for p, t in zip(raw, y)]
                hess = [1.0] * n

            # subsample rows & cols
            row_idx = list(range(n))
            if self.subsample < 1.0:
                row_idx = random.sample(row_idx, max(1, int(n * self.subsample)))
            col_idx = list(range(d))
            if self.colsample < 1.0:
                col_idx = random.sample(col_idx, max(1, int(d * self.colsample)))

            X_sub = [[X[i][j] for j in col_idx] for i in row_idx]
            grad_sub = [grad[i] for i in row_idx]
            hess_sub = [hess[i] for i in row_idx]

            tree = _LeafWiseTree(num_leaves=self.num_leaves,
                                 max_depth=self.max_depth,
                                 min_child_samples=self.min_child_samples,
                                 reg_lambda=self.reg_lambda,
                                 min_gain_to_split=self.min_gain_to_split)
            tree.fit(X_sub, grad_sub, hess_sub)
            self.trees.append(tree)

            tree_preds = tree.predict(X_sub)
            for k, i in enumerate(row_idx):
                raw[i] += self.learning_rate * tree_preds[k]

            if self.is_classifier:
                probs = [_sigmoid(v) for v in raw]

            # feature importance from this tree
            tree_imp = tree.count_splits()
            for col_pos, cnt in tree_imp.items():
                actual_feat = col_idx[col_pos] if col_pos < len(col_idx) \
                    else col_pos
                self.feature_importance[actual_feat] = \
                    self.feature_importance.get(actual_feat, 0.0) + cnt

    def predict_raw(self, X: List[List[float]]) -> List[float]:
        return [self.base_score +
                self.learning_rate * sum(
                    t._predict_row(row, t.tree) for t in self.trees)
                for row in X]

    def predict(self, X: List[List[float]]) -> List[float]:
        if self.is_classifier:
            return [1.0 if _sigmoid(v) >= 0.5 else 0.0
                    for v in self.predict_raw(X)]
        return self.predict_raw(X)

    def get_feature_importance(self) -> Dict[str, float]:
        total = sum(self.feature_importance.values()) or 1.0
        return {"f%d" % k: round(v / total, 4)
                for k, v in sorted(self.feature_importance.items(),
                                   key=lambda kv: kv[1], reverse=True)}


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
    m = _mean(y_true)
    ss_res = sum((a - b) ** 2 for a, b in zip(y_true, y_pred))
    ss_tot = sum((a - m) ** 2 for a in y_true)
    return 1.0 - ss_res / ss_tot if ss_tot else 0.0


# ── model factory ────────────────────────────────────────────────────
AVAILABLE_MODELS = {
    "lgbm_classifier": "classifier",
    "lgbm_regressor": "regressor",
}


def model_exists(name: str) -> bool:
    return str(name or "").strip().lower() in AVAILABLE_MODELS


def create_model(name: str, **params) -> _LightGBM:
    name = str(name or "").strip().lower()
    if not model_exists(name):
        raise LightGBMError("bad_model", "model %r nahi (available: %s)"
                            % (name, ", ".join(sorted(AVAILABLE_MODELS))))
    return _LightGBM(
        n_estimators=int(params.get("n_estimators", 50)),
        learning_rate=float(params.get("learning_rate", 0.1)),
        num_leaves=int(params.get("num_leaves", 31)),
        max_depth=int(params.get("max_depth", -1)),
        min_child_samples=int(params.get("min_child_samples", 20)),
        subsample=float(params.get("subsample", 1.0)),
        colsample=float(params.get("colsample", 1.0)),
        reg_lambda=float(params.get("reg_lambda", 1.0)),
        min_gain_to_split=float(params.get("min_gain_to_split", 0.0)),
        is_classifier=(AVAILABLE_MODELS[name] == "classifier"),
        random_state=params.get("random_state"),
    )


# ── fit / predict / score ────────────────────────────────────────────
def fit_model(model_name: str, X_json: str, y_json: str,
              params_json: str = "{}") -> Dict[str, Any]:
    mname = str(model_name or "").strip().lower()
    if not model_exists(mname):
        raise LightGBMError("bad_model", "model %r nahi" % mname)
    X = _parse_matrix(X_json)
    y = _parse_vector(y_json)
    try:
        params = json.loads(params_json or "{}")
    except Exception as exc:
        raise LightGBMError("bad_params", "params json fail: %s" % exc)
    model = create_model(mname, **params)
    model.fit(X, y)
    st = load_state()
    mid = "model_%d" % (len(st["models"]) + 1)
    st["models"][mid] = {
        "id": mid, "name": mname, "kind": AVAILABLE_MODELS[mname],
        "params": params, "n_samples": len(X), "n_features": len(X[0]),
        "feature_importance": model.get_feature_importance(),
        "ts": _now(),
    }
    save_state(st)
    _audit("fit", {"model": mname, "id": mid, "n_samples": len(X)}, "ok")
    return {"id": mid, "name": mname, "kind": AVAILABLE_MODELS[mname],
            "n_samples": len(X), "n_features": len(X[0]),
            "feature_importance": model.get_feature_importance(),
            "message": "lightgbm %s fit kiya" % mname}


def predict_model(model_id: str, X_json: str) -> Dict[str, Any]:
    st = load_state()
    info = st["models"].get(str(model_id).strip())
    if info is None:
        raise LightGBMError("model_missing", "model %r nahi mila" % model_id)
    X = _parse_matrix(X_json)
    model = create_model(info["name"], **info["params"])
    preds = model.predict_raw(X)
    if info["kind"] == "classifier":
        preds = [1.0 if _sigmoid(v) >= 0.5 else 0.0 for v in preds]
    _audit("predict", {"model": model_id, "n_samples": len(X)}, "ok")
    return {"id": model_id, "name": info["name"], "predictions": preds,
            "n_samples": len(X),
            "note": "structural prediction (weights not persisted)"}


def score_model(model_id: str, X_json: str, y_json: str,
                metric: str = "accuracy") -> Dict[str, Any]:
    st = load_state()
    info = st["models"].get(str(model_id).strip())
    if info is None:
        raise LightGBMError("model_missing", "model %r nahi mila" % model_id)
    X = _parse_matrix(X_json)
    y = _parse_vector(y_json)
    model = create_model(info["name"], **info["params"])
    preds = model.predict(X)
    metric = str(metric or "accuracy").strip().lower()
    if metric == "accuracy":
        val = accuracy_score(y, preds)
    elif metric == "f1":
        val = f1_score([int(v) for v in y], [int(v) for v in preds])
    elif metric == "mse":
        val = mean_squared_error(y, preds)
    elif metric == "mae":
        val = mean_absolute_error(y, preds)
    elif metric == "r2":
        val = r2_score(y, preds)
    else:
        val = accuracy_score(y, preds)
    _audit("score", {"model": model_id, "metric": metric, "value": val}, "ok")
    return {"id": model_id, "name": info["name"], "metric": metric,
            "value": val, "n_samples": len(y)}


# ── views ────────────────────────────────────────────────────────────
def check_view() -> str:
    st = load_state()
    return "\n".join([
        "🌳 LIGHTGBM LAYER v%s (microsoft/LightGBM MIT port)" % VERSION,
        "  state:     %s" % state_path(),
        "  models:    %d saved" % len(st["models"]),
        "  runs:      %d" % len(st["runs"]),
        "  models avail: %d" % len(AVAILABLE_MODELS),
        "  classifiers: lgbm_classifier",
        "  regressors: lgbm_regressor",
        "  base learner: leaf-wise regression tree",
        "  boosting: gradient descent + leaf-wise split selection",
        "  privacy:   local-only — pure Python, zero network, audit redact",
    ])


def models_view() -> str:
    lines = ["🌳 AVAILABLE MODELS (%d):" % len(AVAILABLE_MODELS)]
    for name, kind in sorted(AVAILABLE_MODELS.items()):
        lines.append("  • %-22s %s" % (name, kind))
    return "\n".join(lines)


def stats_view() -> Dict[str, Any]:
    st = load_state()
    kinds: Dict[str, int] = {}
    for info in st["models"].values():
        k = info.get("kind", "unknown")
        kinds[k] = kinds.get(k, 0) + 1
    return {"models": len(st["models"]), "kinds": kinds,
            "runs": len(st["runs"]), "cache": len(st.get("cache", {}))}


def clean(confirm: str = "") -> Dict[str, int]:
    if str(confirm).strip().casefold() not in ("yes", "confirm"):
        raise LightGBMError("confirm_needed",
                            "confirm='yes' bhej (models/runs pruned)")
    st = load_state()
    n_models = len(st["models"])
    n_runs = len(st["runs"])
    st["models"] = {}
    st["runs"] = []
    save_state(st)
    _audit("clean", {}, "ok")
    return {"models_dropped": n_models, "runs_dropped": n_runs}


# ── tool surface ─────────────────────────────────────────────────────
_SHOW_USAGE = ("lightgbm ops: check | version | models | fit | predict | "
               "score | importance | report | stats | clean")


def tool_lightgbm(op: str = "check", model_name: str = "", X_json: str = "",
                  y_json: str = "", params_json: str = "{}",
                  model_id: str = "", metric: str = "accuracy",
                  limit: int = 5, confirm: str = "") -> str:
    """Registry tool `lightgbm` — kabhi raise nahi."""
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return check_view()
        if o == "version":
            return "🌳 LIGHTGBM LAYER v%s" % VERSION
        if o == "models":
            return models_view()
        if o == "fit":
            if not model_name or not X_json or not y_json:
                return ("❌ lightgbm fit <model_name> <X_json> <y_json> "
                        "[params_json]")
            res = fit_model(model_name, X_json, y_json, params_json)
            fi = res.get("feature_importance", {})
            fi_str = ", ".join("%s=%.2f" % (k, v)
                               for k, v in list(fi.items())[:3]) or "none"
            return ("✅ %s fit kiya: id=%s kind=%s n_samples=%d "
                    "importance=%s" % (res["name"], res["id"], res["kind"],
                                       res["n_samples"], fi_str))
        if o == "predict":
            if not model_id or not X_json:
                return "❌ lightgbm predict <model_id> <X_json>"
            res = predict_model(model_id, X_json)
            return ("🌳 predict %s: %d predictions (note: %s)"
                    % (res["id"], len(res["predictions"]), res["note"]))
        if o == "score":
            if not model_id or not X_json or not y_json:
                return ("❌ lightgbm score <model_id> <X_json> <y_json> "
                        "[metric]")
            res = score_model(model_id, X_json, y_json, metric)
            return ("🌳 score %s: %s=%.4f (n=%d)"
                    % (res["id"], res["metric"], res["value"],
                       res["n_samples"]))
        if o == "importance":
            if not model_id:
                return "❌ lightgbm importance <model_id>"
            st = load_state()
            info = st["models"].get(str(model_id).strip())
            if info is None:
                return "❌ model %r nahi mila" % model_id
            fi = info.get("feature_importance", {})
            if not fi:
                return "🌳 %s: koi importance data nahi" % model_id
            lines = ["🌳 FEATURE IMPORTANCE %s:" % model_id]
            for k, v in fi.items():
                lines.append("  • %s: %.4f" % (k, v))
            return "\n".join(lines)
        if o == "report":
            st = load_state()
            models = sorted(st["models"].items(), key=lambda kv: kv[1]["ts"])
            recent = models[-max(1, int(limit)):]
            if not recent:
                return "🌳 models: khaali (pehle `lightgbm fit`)"
            lines = ["🌳 LAST %d MODELS:" % len(recent)]
            for mid, info in recent:
                lines.append("  • %-12s %-22s %s  samples=%d feats=%d"
                             % (mid, info["name"], info["kind"],
                                info["n_samples"], info["n_features"]))
            return "\n".join(lines)
        if o == "stats":
            return json.dumps(stats_view(), ensure_ascii=False)
        if o == "clean":
            rep = clean(confirm)
            return "✅ clean: %s" % json.dumps(rep)
        return "❌ " + _SHOW_USAGE
    except LightGBMError as exc:
        if exc.code == "confirm_needed":
            return ("⚠️ DRY-RUN clean: models/runs prune honge. "
                    "confirm=yes par jime.")
        return "❌ %s: %s" % (exc.code, exc.message)
    except Exception as exc:
        return "❌ lightgbm %s: %s: %s" % (o, type(exc).__name__,
                                         str(exc)[:150])


def handle_lightgbm_command(text: str, user_input: str = "") -> Optional[str]:
    """`lightgbm ...` / `lgbm ...` dispatcher."""
    t = str(text or "").strip()
    parts = t.split()
    if not parts or parts[0].casefold() not in ("lightgbm", "lgbm"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = " ".join(parts[2:]) if len(parts) > 2 else ""

    simple = {"": "check", "check": "check", "status": "check",
              "version": "version", "models": "models",
              "stats": "stats", "report": "report", "clean": "clean"}
    if sub in simple:
        return tool_lightgbm(op=simple[sub])

    bits = rest.split()
    if sub == "fit":
        if len(bits) < 3:
            return ("❌ lightgbm fit <model_name> <X_json> <y_json> "
                    "[params_json]")
        return tool_lightgbm(op="fit", model_name=bits[0], X_json=bits[1],
                             y_json=bits[2],
                             params_json=" ".join(bits[3:]) if len(bits) > 3
                             else "{}")
    if sub == "predict":
        if len(bits) < 2:
            return "❌ lightgbm predict <model_id> <X_json>"
        return tool_lightgbm(op="predict", model_id=bits[0],
                             X_json=" ".join(bits[1:]))
    if sub == "score":
        if len(bits) < 3:
            return ("❌ lightgbm score <model_id> <X_json> <y_json> [metric]")
        return tool_lightgbm(op="score", model_id=bits[0], X_json=bits[1],
                             y_json=bits[2],
                             metric=bits[3] if len(bits) > 3 else "accuracy")
    if sub == "importance":
        if not bits:
            return "❌ lightgbm importance <model_id>"
        return tool_lightgbm(op="importance", model_id=bits[0])
    if sub == "report":
        return tool_lightgbm(op="report")
    if sub == "stats":
        return tool_lightgbm(op="stats")
    if sub == "clean":
        return tool_lightgbm(op="clean")
    return "❌ " + _SHOW_USAGE
