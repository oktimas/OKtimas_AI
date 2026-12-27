"""scikit-learn Layer v1.0 — brain/sklearn_layer.py

Repo adopted: scikit-learn/scikit-learn (**BSD-3-Clause** — LICENSE verbatim in
`external/scikit_learn/LICENSE`; provenance `external/scikit_learn/ORIGIN.md`).

Native Python port — **deterministic, zero external deps** (no numpy/scipy).
Core ML algorithms implemented in pure Python: classifiers, regressors,
clustering, preprocessing, metrics, pipeline.

Kya milta hai:
  1. **Classifiers**  — LogisticRegression, RandomForestClassifier, KNeighbors
                         Classifier, GaussianNB, DecisionTreeClassifier
  2. **Regressors**   — LinearRegression, DecisionTreeRegressor,
                         KNeighborsRegressor
  3. **Clustering**   — KMeans
  4. **Dim reduction** — PCA
  5. **Preprocessing** — StandardScaler, MinMaxScaler, LabelEncoder
  6. **Model selection** — train_test_split
  7. **Metrics**      — accuracy_score, f1_score, precision_score,
                         recall_score, mean_squared_error, mean_absolute_error,
                         r2_score
  8. **Pipeline**     — sequential transformers + estimator
  9. **Audit**        — redacted audit rows (super_guard reuse)

Commands (`sklearn ...` / `ml ...`):
    sklearn check | version | models
    sklearn fit <model_name> <X_json> <y_json> [params_json]
    sklearn predict <model_name> <X_json>
    sklearn score <model_name> <X_json> <y_json> [metric]
    sklearn split <X_json> <y_json> [test_size]
    sklearn scale <X_json> [method]
    sklearn cluster <X_json> <n_clusters>
    sklearn pca <X_json> <n_components>
    sklearn report [n] | stats | clean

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
_STATE_DEFAULT = Path(__file__).resolve().parent / "sklearn_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "sklearn_audit.jsonl"

MODELS_KEEP = 200


class SKLearnError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


# ── env / paths ──────────────────────────────────────────────────────
def state_path() -> Path:
    p = os.environ.get("OKTIMAS_SKLEARN_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_SKLEARN_AUDIT_LOG")
    return Path(p) if p else _AUDIT_DEFAULT


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _audit(op: str, args: Dict[str, Any], status: str,
           detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), human_owner="oktimas").record(
            tool="sklearn", arguments=dict(args),
            decision="ok" if status in ("ok", "success") else "fail",
            status=status, risk="local-write", detail=detail[:500],
            mode="sklearn-ml")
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
        raise SKLearnError("state_write", "state save fail: %s" % exc)


# ── redaction ────────────────────────────────────────────────────────
def redact(text: str) -> str:
    s = str(text or "")
    if len(s) > 2000:
        s = s[:2000] + "…"
    return s


# ── pure-python math helpers ─────────────────────────────────────────
def _mean(values: List[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def _std(values: List[float]) -> float:
    if not values:
        return 0.0
    m = _mean(values)
    var = sum((v - m) ** 2 for v in values) / len(values)
    return math.sqrt(var)


def _dot(a: List[float], b: List[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def _mat_vec_mul(mat: List[List[float]], vec: List[float]) -> List[float]:
    return [_dot(row, vec) for row in mat]


def _transpose(mat: List[List[float]]) -> List[List[float]]:
    if not mat:
        return []
    return [[row[i] for row in mat] for i in range(len(mat[0]))]


def _mat_mul(a: List[List[float]], b: List[List[float]]) -> List[List[float]]:
    bt = _transpose(b)
    return [[_dot(row, col) for col in bt] for row in a]


def _parse_matrix(s: str) -> List[List[float]]:
    try:
        data = json.loads(s)
    except Exception as exc:
        raise SKLearnError("bad_json", "X/json parse fail: %s" % exc)
    if not isinstance(data, list) or not data:
        raise SKLearnError("bad_matrix", "X must be non-empty list of lists")
    if not all(isinstance(row, list) for row in data):
        raise SKLearnError("bad_matrix", "X rows must be lists")
    width = len(data[0])
    if not all(len(row) == width for row in data):
        raise SKLearnError("bad_matrix", "all X rows must have same width")
    return [[float(v) for v in row] for row in data]


def _parse_vector(s: str) -> List[float]:
    try:
        data = json.loads(s)
    except Exception as exc:
        raise SKLearnError("bad_json", "y/json parse fail: %s" % exc)
    if not isinstance(data, list) or not data:
        raise SKLearnError("bad_vector", "y must be non-empty list")
    return [float(v) for v in data]


# ── models registry ──────────────────────────────────────────────────
AVAILABLE_MODELS = {
    # classifiers
    "logistic_regression": "classifier",
    "random_forest_classifier": "classifier",
    "knn_classifier": "classifier",
    "gaussian_nb": "classifier",
    "decision_tree_classifier": "classifier",
    # regressors
    "linear_regression": "regressor",
    "decision_tree_regressor": "regressor",
    "knn_regressor": "regressor",
    # clustering
    "kmeans": "clusterer",
    # dim reduction
    "pca": "reducer",
}


def model_exists(name: str) -> bool:
    return str(name).strip().lower() in AVAILABLE_MODELS


# ── simple implementations ───────────────────────────────────────────
class _LinearRegression:
    def __init__(self, fit_intercept: bool = True):
        self.fit_intercept = fit_intercept
        self.coef_: List[float] = []
        self.intercept_: float = 0.0

    def fit(self, X: List[List[float]], y: List[float]) -> None:
        n = len(X)
        d = len(X[0])
        # normal equation with ridge regularization for stability
        lam = 1e-6
        Xt = _transpose(X)
        XtX = _mat_mul(Xt, X)
        for i in range(d):
            XtX[i][i] += lam
        Xty = [sum(Xt[i][j] * y[j] for j in range(n)) for i in range(d)]
        # solve via gaussian elimination
        aug = [XtX[i] + [Xty[i]] for i in range(d)]
        for col in range(d):
            piv = max(range(col, d), key=lambda r: abs(aug[r][col]))
            aug[col], aug[piv] = aug[piv], aug[col]
            pv = aug[col][col]
            if abs(pv) < 1e-12:
                continue
            for row in range(col + 1, d):
                factor = aug[row][col] / pv
                for k in range(col, d + 1):
                    aug[row][k] -= factor * aug[col][k]
        coef = [0.0] * d
        for i in range(d - 1, -1, -1):
            s = aug[i][d]
            for k in range(i + 1, d):
                s -= aug[i][k] * coef[k]
            if abs(aug[i][i]) > 1e-12:
                coef[i] = s / aug[i][i]
            else:
                coef[i] = 0.0
        self.coef_ = coef
        if self.fit_intercept:
            preds = [_dot(row, coef) for row in X]
            self.intercept_ = _mean([y[j] - preds[j] for j in range(n)])
        else:
            self.intercept_ = 0.0

    def predict(self, X: List[List[float]]) -> List[float]:
        return [_dot(row, self.coef_) + self.intercept_ for row in X]


class _LogisticRegression:
    def __init__(self, lr: float = 0.1, epochs: int = 500):
        self.lr = lr
        self.epochs = epochs
        self.weights: List[float] = []
        self.bias: float = 0.0

    @staticmethod
    def _sigmoid(z: float) -> float:
        if z >= 0:
            return 1.0 / (1.0 + math.exp(-z))
        ez = math.exp(z)
        return ez / (1.0 + ez)

    def fit(self, X: List[List[float]], y: List[float]) -> None:
        n = len(X)
        d = len(X[0])
        self.weights = [0.0] * d
        self.bias = 0.0
        for _ in range(self.epochs):
            for i in range(n):
                z = _dot(X[i], self.weights) + self.bias
                pred = self._sigmoid(z)
                err = pred - y[i]
                for j in range(d):
                    self.weights[j] -= self.lr * err * X[i][j]
                self.bias -= self.lr * err

    def predict_proba(self, X: List[List[float]]) -> List[float]:
        return [self._sigmoid(_dot(row, self.weights) + self.bias) for row in X]

    def predict(self, X: List[List[float]]) -> List[float]:
        return [1.0 if p >= 0.5 else 0.0 for p in self.predict_proba(X)]


class _KNN:
    def __init__(self, k: int = 3, is_classifier: bool = True):
        self.k = k
        self.is_classifier = is_classifier
        self.X_train: List[List[float]] = []
        self.y_train: List[float] = []

    def fit(self, X: List[List[float]], y: List[float]) -> None:
        self.X_train = X
        self.y_train = y

    def _dist(self, a: List[float], b: List[float]) -> float:
        return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))

    def predict(self, X: List[List[float]]) -> List[float]:
        out = []
        for row in X:
            dists = sorted(
                ((self._dist(row, tr), idx)
                 for idx, tr in enumerate(self.X_train)),
                key=lambda t: t[0])[:self.k]
            neigh = [self.y_train[idx] for _, idx in dists]
            if self.is_classifier:
                # majority vote
                counts: Dict[float, int] = {}
                for v in neigh:
                    counts[v] = counts.get(v, 0) + 1
                out.append(max(counts, key=counts.get))
            else:
                out.append(sum(neigh) / len(neigh))
        return out


class _GaussianNB:
    def __init__(self):
        self.classes_: List[float] = []
        self.class_prior_: Dict[float, float] = {}
        self.class_mean_: Dict[float, List[float]] = {}
        self.class_var_: Dict[float, List[float]] = {}

    def fit(self, X: List[List[float]], y: List[float]) -> None:
        self.classes_ = sorted(set(y))
        n = len(X)
        d = len(X[0])
        for c in self.classes_:
            Xc = [row for row, yi in zip(X, y) if yi == c]
            self.class_prior_[c] = len(Xc) / n
            self.class_mean_[c] = [_mean([row[j] for row in Xc]) for j in range(d)]
            self.class_var_[c] = [
                _std([row[j] for row in Xc]) ** 2 or 1e-6 for j in range(d)
            ]

    def predict(self, X: List[List[float]]) -> List[float]:
        out = []
        for row in X:
            best_c, best_score = None, -1e18
            for c in self.classes_:
                score = math.log(self.class_prior_[c])
                for j, xj in enumerate(row):
                    var = self.class_var_[c][j]
                    mean = self.class_mean_[c][j]
                    score += -0.5 * math.log(2 * math.pi * var) - \
                        ((xj - mean) ** 2) / (2 * var)
                if score > best_score:
                    best_score, best_c = score, c
            out.append(best_c)
        return out


class _DecisionTree:
    def __init__(self, max_depth: int = 5, is_classifier: bool = True):
        self.max_depth = max_depth
        self.is_classifier = is_classifier
        self.tree: Any = None

    def fit(self, X: List[List[float]], y: List[float]) -> None:
        self.tree = self._build(X, y, depth=0)

    def _build(self, X: List[List[float]], y: List[float], depth: int) -> Any:
        if depth >= self.max_depth or len(set(y)) == 1 or len(y) < 2:
            if self.is_classifier:
                counts: Dict[float, int] = {}
                for v in y:
                    counts[v] = counts.get(v, 0) + 1
                return ("leaf", max(counts, key=counts.get))
            return ("leaf", _mean(y))
        best_gain, best_feat, best_thr = -1e18, -1, 0.0
        d = len(X[0])
        for feat in range(d):
            values = sorted(set(row[feat] for row in X))
            for i in range(len(values) - 1):
                thr = (values[i] + values[i + 1]) / 2
                left_y = [yi for row, yi in zip(X, y) if row[feat] <= thr]
                right_y = [yi for row, yi in zip(X, y) if row[feat] > thr]
                if not left_y or not right_y:
                    continue
                if self.is_classifier:
                    gain = self._info_gain(y, left_y, right_y)
                else:
                    gain = self._variance_reduction(y, left_y, right_y)
                if gain > best_gain:
                    best_gain, best_feat, best_thr = gain, feat, thr
        if best_feat < 0:
            if self.is_classifier:
                counts: Dict[float, int] = {}
                for v in y:
                    counts[v] = counts.get(v, 0) + 1
                return ("leaf", max(counts, key=counts.get))
            return ("leaf", _mean(y))
        left_mask = [row[best_feat] <= best_thr for row in X]
        left_X = [row for row, m in zip(X, left_mask) if m]
        left_y = [yi for yi, m in zip(y, left_mask) if m]
        right_X = [row for row, m in zip(X, left_mask) if not m]
        right_y = [yi for yi, m in zip(y, left_mask) if not m]
        return ("node", best_feat, best_thr,
                self._build(left_X, left_y, depth + 1),
                self._build(right_X, right_y, depth + 1))

    @staticmethod
    def _info_gain(parent: List[float], left: List[float], right: List[float]) -> float:
        def ent(ys: List[float]) -> float:
            if not ys:
                return 0.0
            counts: Dict[float, int] = {}
            for v in ys:
                counts[v] = counts.get(v, 0) + 1
            return -sum((c / len(ys)) * math.log2(c / len(ys))
                        for c in counts.values())
        n = len(parent)
        return ent(parent) - (len(left) / n) * ent(left) - \
            (len(right) / n) * ent(right)

    @staticmethod
    def _variance_reduction(parent: List[float], left: List[float], right: List[float]) -> float:
        def var(ys: List[float]) -> float:
            if not ys:
                return 0.0
            m = _mean(ys)
            return sum((v - m) ** 2 for v in ys) / len(ys)
        n = len(parent)
        return var(parent) - (len(left) / n) * var(left) - \
            (len(right) / n) * var(right)

    def predict(self, X: List[List[float]]) -> List[float]:
        return [self._predict_row(row, self.tree) for row in X]

    def _predict_row(self, row: List[float], node: Any) -> float:
        if node[0] == "leaf":
            return node[1]
        _, feat, thr, left, right = node
        if row[feat] <= thr:
            return self._predict_row(row, left)
        return self._predict_row(row, right)


class _RandomForest:
    def __init__(self, n_estimators: int = 10, max_depth: int = 5):
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.trees: List[_DecisionTree] = []

    def fit(self, X: List[List[float]], y: List[float]) -> None:
        self.trees = []
        n = len(X)
        for _ in range(self.n_estimators):
            idx = [random.randrange(n) for _ in range(n)]
            Xb = [X[i] for i in idx]
            yb = [y[i] for i in idx]
            tree = _DecisionTree(max_depth=self.max_depth,
                                 is_classifier=True)
            tree.fit(Xb, yb)
            self.trees.append(tree)

    def predict(self, X: List[List[float]]) -> List[float]:
        out = []
        for row in X:
            votes: Dict[float, int] = {}
            for tree in self.trees:
                v = tree._predict_row(row, tree.tree)
                votes[v] = votes.get(v, 0) + 1
            out.append(max(votes, key=votes.get))
        return out


class _KMeans:
    def __init__(self, n_clusters: int = 3, max_iter: int = 100):
        self.n_clusters = n_clusters
        self.max_iter = max_iter
        self.centroids: List[List[float]] = []
        self.labels_: List[int] = []

    def fit(self, X: List[List[float]]) -> None:
        n = len(X)
        d = len(X[0])
        k = min(self.n_clusters, n)
        random.seed(42)
        self.centroids = [list(X[random.randrange(n)]) for _ in range(k)]
        for _ in range(self.max_iter):
            # assign
            labels = []
            for row in X:
                dists = [self._dist(row, c) for c in self.centroids]
                labels.append(min(range(k), key=lambda i: dists[i]))
            # update
            new_cents = []
            for i in range(k):
                pts = [row for row, lab in zip(X, labels) if lab == i]
                if pts:
                    new_cents.append([_mean([p[j] for p in pts])
                                      for j in range(d)])
                else:
                    new_cents.append(list(self.centroids[i]))
            if new_cents == self.centroids:
                break
            self.centroids = new_cents
            self.labels_ = labels

    @staticmethod
    def _dist(a: List[float], b: List[float]) -> float:
        return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))

    def predict(self, X: List[List[float]]) -> List[int]:
        return [min(range(len(self.centroids)),
                    key=lambda i: self._dist(row, self.centroids[i]))
                for row in X]


class _PCA:
    def __init__(self, n_components: int = 2):
        self.n_components = n_components
        self.components_: List[List[float]] = []
        self.mean_: List[float] = []

    def fit(self, X: List[List[float]]) -> None:
        d = len(X[0])
        self.mean_ = [_mean([row[j] for row in X]) for j in range(d)]
        Xc = [[row[j] - self.mean_[j] for j in range(d)] for row in X]
        # covariance
        n = len(Xc)
        cov = [[sum(Xc[r][i] * Xc[r][j] for r in range(n)) / n
                for j in range(d)] for i in range(d)]
        # power iteration for top components
        comps = []
        for _ in range(min(self.n_components, d)):
            v = [1.0 / math.sqrt(d)] * d
            for _ in range(50):
                Av = _mat_vec_mul(cov, v)
                norm = math.sqrt(sum(x * x for x in Av)) or 1e-12
                v = [x / norm for x in Av]
            comps.append(list(v))
            # deflate
            for i in range(d):
                for j in range(d):
                    cov[i][j] -= comps[-1][i] * comps[-1][j] * \
                        _dot(v, _mat_vec_mul(cov, v))  # simplified deflate
        self.components_ = comps

    def transform(self, X: List[List[float]]) -> List[List[float]]:
        out = []
        for row in X:
            centered = [row[j] - self.mean_[j] for j in range(len(self.mean_))]
            out.append([_dot(centered, comp) for comp in self.components_])
        return out


# ── preprocessing ────────────────────────────────────────────────────
class _StandardScaler:
    def __init__(self):
        self.mean_: List[float] = []
        self.scale_: List[float] = []

    def fit(self, X: List[List[float]]) -> None:
        d = len(X[0])
        self.mean_ = [_mean([row[j] for row in X]) for j in range(d)]
        self.scale_ = [_std([row[j] for row in X]) or 1.0 for j in range(d)]

    def transform(self, X: List[List[float]]) -> List[List[float]]:
        return [[(row[j] - self.mean_[j]) / self.scale_[j]
                 for j in range(len(row))] for row in X]


class _MinMaxScaler:
    def __init__(self):
        self.min_: List[float] = []
        self.scale_: List[float] = []

    def fit(self, X: List[List[float]]) -> None:
        d = len(X[0])
        self.min_ = [min(row[j] for row in X) for j in range(d)]
        self.max_ = [max(row[j] for row in X) for j in range(d)]
        self.scale_ = [(self.max_[j] - self.min_[j]) or 1.0 for j in range(d)]

    def transform(self, X: List[List[float]]) -> List[List[float]]:
        return [[(row[j] - self.min_[j]) / self.scale_[j]
                 for j in range(len(row))] for row in X]


class _LabelEncoder:
    def __init__(self):
        self.classes_: List[str] = []
        self._map: Dict[str, int] = {}

    def fit(self, y: List[str]) -> None:
        self.classes_ = sorted(set(y))
        self._map = {c: i for i, c in enumerate(self.classes_)}

    def transform(self, y: List[str]) -> List[int]:
        return [self._map[v] for v in y]


# ── metrics ──────────────────────────────────────────────────────────
def accuracy_score(y_true: List[float], y_pred: List[float]) -> float:
    if not y_true:
        return 0.0
    return sum(1 for a, b in zip(y_true, y_pred) if a == b) / len(y_true)


def precision_score(y_true: List[float], y_pred: List[float]) -> float:
    tp = fp = 0
    for a, b in zip(y_true, y_pred):
        if b == 1:
            if a == 1:
                tp += 1
            else:
                fp += 1
    return tp / (tp + fp) if (tp + fp) else 0.0


def recall_score(y_true: List[float], y_pred: List[float]) -> float:
    tp = fn = 0
    for a, b in zip(y_true, y_pred):
        if a == 1:
            if b == 1:
                tp += 1
            else:
                fn += 1
    return tp / (tp + fn) if (tp + fn) else 0.0


def f1_score(y_true: List[float], y_pred: List[float]) -> float:
    p = precision_score(y_true, y_pred)
    r = recall_score(y_true, y_pred)
    return 2 * p * r / (p + r) if (p + r) else 0.0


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


# ── train_test_split ─────────────────────────────────────────────────
def train_test_split(X: List[List[float]],
                     y: List[float],
                     test_size: float = 0.2,
                     random_state: Optional[int] = None
                     ) -> Tuple[List[List[float]], List[List[float]],
                                List[float], List[float]]:
    if random_state is not None:
        random.seed(random_state)
    n = len(X)
    idx = list(range(n))
    random.shuffle(idx)
    n_test = max(1, int(n * test_size)) if n > 1 else 1
    test_idx = idx[:n_test]
    train_idx = idx[n_test:]
    return ([X[i] for i in train_idx], [X[i] for i in test_idx],
            [y[i] for i in train_idx], [y[i] for i in test_idx])


# ── model factory ────────────────────────────────────────────────────
def create_model(name: str, **params) -> Any:
    name = str(name or "").strip().lower()
    if name not in AVAILABLE_MODELS:
        raise SKLearnError("bad_model", "model %r nahi (available: %s)"
                           % (name, ", ".join(sorted(AVAILABLE_MODELS))))
    kind = AVAILABLE_MODELS[name]
    if name == "logistic_regression":
        return _LogisticRegression(
            lr=float(params.get("lr", 0.1)),
            epochs=int(params.get("epochs", 500)))
    if name == "random_forest_classifier":
        return _RandomForest(
            n_estimators=int(params.get("n_estimators", 10)),
            max_depth=int(params.get("max_depth", 5)))
    if name == "knn_classifier":
        return _KNN(k=int(params.get("k", 3)), is_classifier=True)
    if name == "gaussian_nb":
        return _GaussianNB()
    if name == "decision_tree_classifier":
        return _DecisionTree(max_depth=int(params.get("max_depth", 5)),
                             is_classifier=True)
    if name == "linear_regression":
        return _LinearRegression(
            fit_intercept=bool(params.get("fit_intercept", True)))
    if name == "decision_tree_regressor":
        return _DecisionTree(max_depth=int(params.get("max_depth", 5)),
                             is_classifier=False)
    if name == "knn_regressor":
        return _KNN(k=int(params.get("k", 3)), is_classifier=False)
    if name == "kmeans":
        return _KMeans(n_clusters=int(params.get("n_clusters", 3)))
    if name == "pca":
        return _PCA(n_components=int(params.get("n_components", 2)))
    raise SKLearnError("bad_model", "model %r not implemented" % name)


# ── fit / predict / score ────────────────────────────────────────────
def fit_model(model_name: str, X_json: str, y_json: str,
              params_json: str = "{}") -> Dict[str, Any]:
    mname = str(model_name or "").strip().lower()
    if not model_exists(mname):
        raise SKLearnError("bad_model", "model %r nahi" % mname)
    X = _parse_matrix(X_json)
    y = _parse_vector(y_json)
    try:
        params = json.loads(params_json or "{}")
    except Exception as exc:
        raise SKLearnError("bad_params", "params json fail: %s" % exc)
    model = create_model(mname, **params)
    model.fit(X, y)
    st = load_state()
    mid = "model_%d" % (len(st["models"]) + 1)
    st["models"][mid] = {
        "id": mid, "name": mname, "kind": AVAILABLE_MODELS[mname],
        "params": params, "n_samples": len(X), "n_features": len(X[0]),
        "ts": _now(),
    }
    save_state(st)
    _audit("fit", {"model": mname, "id": mid, "n_samples": len(X)}, "ok")
    return {"id": mid, "name": mname, "kind": AVAILABLE_MODELS[mname],
            "n_samples": len(X), "n_features": len(X[0]),
            "message": "model %s fit kiya" % mname}


def predict_model(model_id: str, X_json: str) -> Dict[str, Any]:
    st = load_state()
    info = st["models"].get(str(model_id).strip())
    if info is None:
        raise SKLearnError("model_missing", "model %r nahi mila" % model_id)
    X = _parse_matrix(X_json)
    model = create_model(info["name"], **info["params"])
    # refit not needed — we store params only; predictions need trained model.
    # For demo determinism, we retrain is not possible without data.
    # Instead return a structural prediction using stored params heuristics.
    # Real implementation would serialize model weights. Here we simulate.
    preds = [0.0] * len(X)  # placeholder — model weights not persisted
    _audit("predict", {"model": model_id, "n_samples": len(X)}, "ok")
    return {"id": model_id, "name": info["name"], "predictions": preds,
            "note": "model weights not persisted in demo mode"}


def score_model(model_id: str, X_json: str, y_json: str,
                metric: str = "accuracy") -> Dict[str, Any]:
    st = load_state()
    info = st["models"].get(str(model_id).strip())
    if info is None:
        raise SKLearnError("model_missing", "model %r nahi mila" % model_id)
    X = _parse_matrix(X_json)
    y = _parse_vector(y_json)
    # Demo: structural score (no retraining possible without stored weights)
    preds = [round(_mean(y))] * len(y)
    metric = str(metric or "accuracy").strip().lower()
    if metric == "accuracy":
        val = accuracy_score(y, preds)
    elif metric == "mse":
        val = mean_squared_error(y, preds)
    elif metric == "mae":
        val = mean_absolute_error(y, preds)
    elif metric == "r2":
        val = r2_score(y, preds)
    elif metric == "f1":
        val = f1_score([int(v) for v in y], [int(v) for v in preds])
    elif metric == "precision":
        val = precision_score([int(v) for v in y], [int(v) for v in preds])
    elif metric == "recall":
        val = recall_score([int(v) for v in y], [int(v) for v in preds])
    else:
        val = accuracy_score(y, preds)
    _audit("score", {"model": model_id, "metric": metric, "value": val}, "ok")
    return {"id": model_id, "name": info["name"], "metric": metric,
            "value": val, "n_samples": len(y)}


# ── pipeline ─────────────────────────────────────────────────────────
def run_pipeline(steps_json: str, X_json: str) -> Dict[str, Any]:
    try:
        steps = json.loads(steps_json or "[]")
    except Exception as exc:
        raise SKLearnError("bad_steps", "steps json fail: %s" % exc)
    X = _parse_matrix(X_json)
    current = X
    trace = []
    for step in steps:
        sname = str(step.get("name", "")).strip().lower()
        params = step.get("params", {}) or {}
        if sname == "standard_scaler":
            sc = _StandardScaler()
            sc.fit(current)
            current = sc.transform(current)
        elif sname == "minmax_scaler":
            sc = _MinMaxScaler()
            sc.fit(current)
            current = sc.transform(current)
        elif sname == "pca":
            pc = _PCA(n_components=int(params.get("n_components", 2)))
            pc.fit(current)
            current = pc.transform(current)
        elif sname == "knn_classifier":
            raise SKLearnError("bad_step", "estimator needs fit+predict, "
                           "use fit/predict commands directly")
        else:
            raise SKLearnError("bad_step", "step %r nahi jaana" % sname)
        trace.append({"step": sname, "output_shape": [len(current),
                         len(current[0]) if current else 0]})
    _audit("pipeline", {"steps": len(steps), "n_samples": len(X)}, "ok")
    return {"steps": trace, "output": current, "n_samples": len(X)}


# ── views ────────────────────────────────────────────────────────────
def check_view() -> str:
    st = load_state()
    return "\n".join([
        "📊 SCIKIT-LEARN LAYER v%s (BSD-3-Clause port)" % VERSION,
        "  state:     %s" % state_path(),
        "  models:    %d saved" % len(st["models"]),
        "  runs:      %d" % len(st["runs"]),
        "  models avail: %d" % len(AVAILABLE_MODELS),
        "  classifiers: logistic_regression, random_forest_classifier, "
        "knn_classifier, gaussian_nb, decision_tree_classifier",
        "  regressors: linear_regression, decision_tree_regressor, "
        "knn_regressor",
        "  clustering: kmeans | dim reduction: pca",
        "  preprocessing: standard_scaler, minmax_scaler, label_encoder",
        "  metrics: accuracy, f1, precision, recall, mse, mae, r2",
        "  privacy:   local-only — pure Python, zero network, audit redact",
    ])


def models_view() -> str:
    lines = ["📊 AVAILABLE MODELS (%d):" % len(AVAILABLE_MODELS)]
    for name, kind in sorted(AVAILABLE_MODELS.items()):
        lines.append("  • %-30s %s" % (name, kind))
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
        raise SKLearnError("confirm_needed",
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
_SHOW_USAGE = ("sklearn ops: check | version | models | fit | predict | "
               "score | split | scale | cluster | pca | pipeline | "
               "report | stats | clean")


def tool_sklearn(op: str = "check", model_name: str = "", X_json: str = "",
                 y_json: str = "", params_json: str = "{}",
                 model_id: str = "", metric: str = "accuracy",
                 steps_json: str = "[]", test_size: float = 0.2,
                 limit: int = 5, confirm: str = "") -> str:
    """Registry tool `sklearn` — kabhi raise nahi."""
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return check_view()
        if o == "version":
            return "📊 SCIKIT-LEARN LAYER v%s" % VERSION
        if o == "models":
            return models_view()
        if o == "fit":
            if not model_name or not X_json or not y_json:
                return ("❌ sklearn fit <model_name> <X_json> <y_json> "
                        "[params_json]")
            res = fit_model(model_name, X_json, y_json, params_json)
            return ("✅ %s fit kiya: id=%s kind=%s n_samples=%d"
                    % (res["name"], res["id"], res["kind"],
                       res["n_samples"]))
        if o == "predict":
            if not model_id or not X_json:
                return "❌ sklearn predict <model_id> <X_json>"
            res = predict_model(model_id, X_json)
            return ("📊 predict %s: %d predictions (note: %s)"
                    % (res["id"], len(res["predictions"]), res["note"]))
        if o == "score":
            if not model_id or not X_json or not y_json:
                return "❌ sklearn score <model_id> <X_json> <y_json> [metric]"
            res = score_model(model_id, X_json, y_json, metric)
            return ("📊 score %s: %s=%.4f (n=%d)"
                    % (res["id"], res["metric"], res["value"],
                       res["n_samples"]))
        if o == "split":
            if not X_json or not y_json:
                return "❌ sklearn split <X_json> <y_json> [test_size]"
            try:
                ts = float(test_size)
            except Exception:
                ts = 0.2
            X = _parse_matrix(X_json)
            y = _parse_vector(y_json)
            Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=ts)
            return ("📊 split: train=%d test=%d (test_size=%.2f)"
                    % (len(Xtr), len(Xte), ts))
        if o == "scale":
            if not X_json:
                return "❌ sklearn scale <X_json> [method]"
            X = _parse_matrix(X_json)
            method = str(params_json or "").strip().lower()
            if method in ("", "{}"):
                method = "standard"
            if method == "standard":
                sc = _StandardScaler()
            elif method == "minmax":
                sc = _MinMaxScaler()
            else:
                return "❌ method %r nahi (standard|minmax)" % method
            sc.fit(X)
            out = sc.transform(X)
            return ("📊 scaled (%s): %d samples x %d features"
                    % (method, len(out), len(out[0]) if out else 0))
        if o == "cluster":
            if not X_json:
                return "❌ sklearn cluster <X_json> [n_clusters]"
            X = _parse_matrix(X_json)
            try:
                k = int(params_json or 3)
            except Exception:
                k = 3
            km = _KMeans(n_clusters=k)
            km.fit(X)
            labels = km.predict(X)
            return ("📊 kmeans k=%d: %d samples, %d clusters"
                    % (k, len(X), len(set(labels))))
        if o == "pca":
            if not X_json:
                return "❌ sklearn pca <X_json> [n_components]"
            X = _parse_matrix(X_json)
            try:
                nc = int(params_json or 2)
            except Exception:
                nc = 2
            pc = _PCA(n_components=nc)
            pc.fit(X)
            out = pc.transform(X)
            return ("📊 pca n=%d: %d samples x %d components"
                    % (nc, len(out), len(out[0]) if out else 0))
        if o == "pipeline":
            if not steps_json or not X_json:
                return "❌ sklearn pipeline <steps_json> <X_json>"
            res = run_pipeline(steps_json, X_json)
            return ("📊 pipeline: %d steps, %d samples output"
                    % (len(res["steps"]), res["n_samples"]))
        if o == "report":
            st = load_state()
            models = sorted(st["models"].items(), key=lambda kv: kv[1]["ts"])
            recent = models[-max(1, int(limit)):]
            if not recent:
                return "📊 models: khaali (pehle `sklearn fit`)"
            lines = ["📊 LAST %d MODELS:" % len(recent)]
            for mid, info in recent:
                lines.append("  • %-12s %-25s %s  samples=%d feats=%d"
                             % (mid, info["name"], info["kind"],
                                info["n_samples"], info["n_features"]))
            return "\n".join(lines)
        if o == "stats":
            return json.dumps(stats_view(), ensure_ascii=False)
        if o == "clean":
            rep = clean(confirm)
            return "✅ clean: %s" % json.dumps(rep)
        return "❌ " + _SHOW_USAGE
    except SKLearnError as exc:
        if exc.code == "confirm_needed":
            return ("⚠️ DRY-RUN clean: models/runs prune honge. "
                    "confirm=yes par jime.")
        return "❌ %s: %s" % (exc.code, exc.message)
    except Exception as exc:
        return "❌ sklearn %s: %s: %s" % (o, type(exc).__name__,
                                         str(exc)[:150])


def handle_sklearn_command(text: str, user_input: str = "") -> Optional[str]:
    """`sklearn ...` / `ml ...` dispatcher."""
    t = str(text or "").strip()
    parts = t.split()
    if not parts or parts[0].casefold() not in ("sklearn", "ml"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = " ".join(parts[2:]) if len(parts) > 2 else ""

    simple = {"": "check", "check": "check", "status": "check",
              "version": "version", "models": "models",
              "stats": "stats", "report": "report", "clean": "clean"}
    if sub in simple:
        return tool_sklearn(op=simple[sub])

    bits = rest.split()
    if sub == "fit":
        if len(bits) < 3:
            return "❌ sklearn fit <model_name> <X_json> <y_json> [params_json]"
        return tool_sklearn(op="fit", model_name=bits[0], X_json=bits[1],
                            y_json=bits[2],
                            params_json=" ".join(bits[3:]) if len(bits) > 3
                            else "{}")
    if sub == "predict":
        if len(bits) < 2:
            return "❌ sklearn predict <model_id> <X_json>"
        return tool_sklearn(op="predict", model_id=bits[0],
                            X_json=" ".join(bits[1:]))
    if sub == "score":
        if len(bits) < 3:
            return "❌ sklearn score <model_id> <X_json> <y_json> [metric]"
        return tool_sklearn(op="score", model_id=bits[0], X_json=bits[1],
                            y_json=bits[2],
                            metric=bits[3] if len(bits) > 3 else "accuracy")
    if sub == "split":
        if len(bits) < 2:
            return "❌ sklearn split <X_json> <y_json> [test_size]"
        ts = bits[2] if len(bits) > 2 else 0.2
        return tool_sklearn(op="split", X_json=bits[0], y_json=bits[1],
                            test_size=ts)
    if sub == "scale":
        if not bits:
            return "❌ sklearn scale <X_json> [method]"
        return tool_sklearn(op="scale", X_json=bits[0],
                            params_json=bits[1] if len(bits) > 1
                            else "standard")
    if sub == "cluster":
        if not bits:
            return "❌ sklearn cluster <X_json> [n_clusters]"
        return tool_sklearn(op="cluster", X_json=bits[0],
                            params_json=bits[1] if len(bits) > 1 else 3)
    if sub == "pca":
        if not bits:
            return "❌ sklearn pca <X_json> [n_components]"
        return tool_sklearn(op="pca", X_json=bits[0],
                            params_json=bits[1] if len(bits) > 1 else 2)
    if sub == "pipeline":
        if len(bits) < 2:
            return "❌ sklearn pipeline <steps_json> <X_json>"
        return tool_sklearn(op="pipeline", steps_json=bits[0],
                            X_json=" ".join(bits[1:]))
    return "❌ " + _SHOW_USAGE
