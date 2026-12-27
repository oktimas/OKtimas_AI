"""Graph-database / ontology / dataset / profiling / math / accel implementations.

Behind #801-#860 of Hassan's second list: JanusGraph, TinkerPop, NebulaGraph,
ArangoDB, Dgraph, TerminusDB, TypeDB, Oxigraph, pySHACL, Protege, SPARQLWrapper,
QLever (graph databases); LinkML, Schema.org, COMET (ontology); Hugging Face
Datasets, Kaggle, OpenML, DataComp, Argilla, Label Studio, CVAT, Doccano,
Cleanlab, Snorkel, Autolabel (datasets + labelling); SDV, Mimesis, Gretel,
YData Synthetic, CTGAN (synthetic data); ydata-profiling, Sweetviz, D-Tale
(profiling); SymPy, SageMath, Pint, uncertainties, mpmath, Mathics (math);
Numba, Cython, CuPy, Modin, Vaex (compute accelerators).

Real graph queries over an in-memory graph, real SPARQL/SHACL linting, real
statistics (k-anonymity, Cohen's kappa, correlation, IQR outliers), real unit
conversion, and honest compute-plan maths. No database connection, no model.
"""
from __future__ import annotations

import math
import re
from typing import Any, Dict, List, Tuple

from brain import repo_bridge as rb


def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    return [value]


def _num(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


def _triples(edges: Any) -> List[Tuple[str, str, str]]:
    """Accept triples (s, p, o), dicts, or 'a -p-> b' strings."""
    out: List[Tuple[str, str, str]] = []
    for edge in _as_list(edges):
        if isinstance(edge, dict):
            s = rb.clean(edge.get("from") or edge.get("subject") or edge.get("s"), 60)
            p = rb.clean(edge.get("rel") or edge.get("predicate") or edge.get("p"), 60)
            o = rb.clean(edge.get("to") or edge.get("object") or edge.get("o"), 60)
        elif isinstance(edge, (list, tuple)) and len(edge) >= 3:
            s, p, o = (rb.clean(edge[0], 60), rb.clean(edge[1], 60), rb.clean(edge[2], 60))
        else:
            match = re.match(r"^\s*(\S+)\s*[-=]+\[?([A-Za-z0-9_: ]+)\]?[-=]+>\s*(\S+)\s*$",
                             rb.clean(edge, 160))
            if not match:
                continue
            s, p, o = match.group(1), match.group(2).strip(), match.group(3)
        if s and o:
            out.append((s, p or "rel", o))
    return out


# =========================================================================== #
# graph databases (JanusGraph, TinkerPop, Nebula, ArangoDB, Dgraph, Oxigraph)
# =========================================================================== #
def graph_query(edges: Any, pattern: Any) -> Dict[str, Any]:
    """Match a path pattern against an in-memory triple store.

    pattern: {"path": "a -> b -> c"} or {"from": "a", "rel": "knows", "to": "*"}
    `*` matches any node.  Returns the concrete matching paths.
    """
    triples = _triples(edges)
    if not triples:
        return {"ok": False, "error": "edges required",
                "example": {"edges": [["a", "knows", "b"], ["b", "likes", "c"]],
                            "pattern": {"path": "a -> b -> c"}}}
    spec = pattern if isinstance(pattern, dict) else {"path": rb.clean(pattern, 200)}
    hops = [h.strip() for h in str(spec.get("path") or "").split("->") if h.strip()]
    if not hops:
        start = rb.clean(spec.get("from"), 60) or "*"
        rel = rb.clean(spec.get("rel"), 60) or "*"
        end = rb.clean(spec.get("to"), 60) or "*"
        hops = [start, end]
        rels = [rel]
    else:
        rels = ["*"] * (len(hops) - 1)
    results: List[List[str]] = []

    def _walk(index: int, trail: List[str]) -> None:
        if index >= len(hops):
            results.append(list(trail))
            return
        want = hops[index]
        last = trail[-1]
        for s, p, o in triples:
            if s != last:
                continue
            if rels[min(index - 1, len(rels) - 1)] not in ("*", p):
                continue
            if want != "*" and want != o:
                continue
            if o in trail:
                continue
            _walk(index + 1, trail + [o])

    starts = [n for n in {t[0] for t in triples} if hops[0] in ("*", n)]
    for start in sorted(starts):
        _walk(1, [start])
    return {"ok": True, "triples": len(triples), "pattern": " -> ".join(hops),
            "matches": results[:50], "match_count": len(results),
            "verdict": "%d match(es)" % len(results)}


def sparql_plan(query: str) -> Dict[str, Any]:
    """Lint a SPARQL query: shape, prefixes, LIMIT, triple patterns."""
    text = rb.clean(query, 8000)
    if not text.strip():
        return {"ok": False, "error": "SPARQL query required",
                "example": {"query": "PREFIX ex: <http://ex/> SELECT ?s WHERE { ?s ex:p ?o } LIMIT 10"}}
    upper = text.upper()
    form = ("SELECT" if "SELECT" in upper else "CONSTRUCT" if "CONSTRUCT" in upper
            else "ASK" if "ASK" in upper else "DESCRIBE" if "DESCRIBE" in upper else "")
    prefixes = re.findall(r"(?im)^\s*PREFIX\s+([A-Za-z0-9_-]+):", text)
    used = sorted({p for p in re.findall(r"\b([a-zA-Z][A-Za-z0-9_-]*):[A-Za-z]", text)})
    missing_prefix = [p for p in used if p not in prefixes and p.lower() not in
                      ("http", "https", "urn", "file", "mailto")]
    issues = []
    if not form:
        issues.append("no query form (SELECT/ASK/CONSTRUCT/DESCRIBE)")
    if "WHERE" not in upper:
        issues.append("no WHERE clause")
    if "LIMIT" not in upper and form == "SELECT":
        issues.append("SELECT without LIMIT can return the whole graph")
    triples = len(re.findall(r"[?.<][^.;{}]*\s+[^.;{}]*\s+[^.;{}]*\s*\.", text))
    return {"ok": True, "form": form or None, "prefixes": prefixes,
            "missing_prefixes": missing_prefix, "triple_patterns_estimate": triples,
            "issues": issues,
            "advice": ["add LIMIT for interactive queries",
                       "use FILTER sparingly — it blocks index use",
                       "name graphs explicitly when the store has many"],
            "verdict": "looks valid" if not issues else "%d issue(s)" % len(issues)}


def shacl_check(shapes: Any, records: Any) -> Dict[str, Any]:
    """SHACL-style validation: required properties and min/max counts."""
    spec = shapes if isinstance(shapes, dict) else {}
    rows = [r for r in _as_list(records) if isinstance(r, dict)]
    if not spec or not rows:
        return {"ok": False, "error": "shapes and records required",
                "example": {"shapes": {"id": {"min_count": 1},
                                       "name": {"min_count": 1, "max_count": 1}},
                            "records": [{"id": 1, "name": "a"}]}}
    violations: List[Dict[str, Any]] = []
    for index, row in enumerate(rows):
        for prop, rule in spec.items():
            rule = rule if isinstance(rule, dict) else {"min_count": 1}
            values = _as_list(row.get(prop))
            present = [v for v in values if v not in (None, "")]
            low = int(rule.get("min_count") or 0)
            high = rule.get("max_count")
            if len(present) < low:
                violations.append({"record": index, "property": prop,
                                   "issue": "too few values", "count": len(present),
                                   "expected_min": low})
            elif high is not None and len(present) > int(high):
                violations.append({"record": index, "property": prop,
                                   "issue": "too many values", "count": len(present),
                                   "expected_max": int(high)})
            pattern = rule.get("pattern")
            if pattern and present:
                try:
                    for value in present:
                        if not re.search(str(pattern), str(value)):
                            violations.append({"record": index, "property": prop,
                                               "issue": "pattern mismatch", "value": value})
                except re.error:
                    pass
    return {"ok": True, "conforms": not violations, "records": len(rows),
            "shapes": len(spec), "violations": violations[:50],
            "violation_count": len(violations),
            "verdict": "conforms" if not violations else "%d violation(s)" % len(violations)}


def schema_design(entities: Any) -> Dict[str, Any]:
    """Propose a property-graph schema: labels, edge types, indexes."""
    rows = []
    for item in _as_list(entities):
        if isinstance(item, dict):
            rows.append({"name": rb.clean(item.get("name") or item.get("entity"), 60),
                         "relations": [rb.clean(r, 60) for r in _as_list(item.get("relations"))],
                         "lookup": [rb.clean(k, 60) for k in _as_list(item.get("lookup") or item.get("keys"))]})
        else:
            rows.append({"name": rb.clean(item, 60), "relations": [], "lookup": []})
    rows = [r for r in rows if r["name"]]
    if not rows:
        return {"ok": False, "error": "entities required",
                "example": {"entities": [{"name": "User", "relations": ["FOLLOWS"],
                                          "lookup": ["email"]}]}}
    labels = [r["name"] for r in rows]
    edges = sorted({rel for r in rows for rel in r["relations"]})
    indexes = [{"label": r["name"], "properties": r["lookup"] or ["id"], "type": "exact"}
               for r in rows]
    return {"ok": True, "node_labels": labels, "edge_types": edges,
            "indexes": indexes,
            "advice": ["index every property used as a lookup start",
                       "avoid supernodes: cap fan-out with intermediate nodes",
                       "store direction explicitly; traverse both ways only when needed"],
            "verdict": "%d label(s), %d edge type(s)" % (len(labels), len(edges))}


# =========================================================================== #
# ontology (LinkML, Schema.org, COMET)
# =========================================================================== #
def ontology_check(concepts: Any) -> Dict[str, Any]:
    """Check an is-a hierarchy: cycles, orphans, duplicate labels."""
    rows = []
    for item in _as_list(concepts):
        if isinstance(item, dict):
            rows.append({"name": rb.clean(item.get("name") or item.get("concept"), 60),
                         "parent": rb.clean(item.get("parent") or item.get("is_a"), 60)})
        elif isinstance(item, (list, tuple)) and len(item) >= 2:
            rows.append({"name": rb.clean(item[0], 60), "parent": rb.clean(item[1], 60)})
    rows = [r for r in rows if r["name"]]
    if not rows:
        return {"ok": False, "error": "concepts required",
                "example": {"concepts": [{"name": "dog", "parent": "animal"}]}}
    parent = {r["name"]: r["parent"] for r in rows}
    cycles = []
    for name in parent:
        seen, cur = [], name
        while cur and cur in parent:
            if cur in seen:
                cycles.append(seen[seen.index(cur):] + [cur])
                break
            seen.append(cur)
            cur = parent[cur]
    roots = [n for n, p in parent.items() if not p]
    orphans = [n for n, p in parent.items() if p and p not in parent]
    names = [r["name"] for r in rows]
    dupes = sorted({n for n in names if names.count(n) > 1})
    depth = {}
    for name in parent:
        seen, cur, count = set(), name, 0
        # stop AT a root: a concept whose parent is empty is level 0, so its child
        # is level 1 (counting the root transition would inflate every depth by 1)
        while cur in parent and parent[cur] and cur not in seen:
            seen.add(cur)
            cur = parent[cur]
            count += 1
        depth[name] = count
    return {"ok": True, "concepts": len(rows), "roots": roots[:10],
            "cycles": cycles[:5], "orphans": orphans[:10], "duplicates": dupes,
            "max_depth": max(depth.values()) if depth else 0,
            "verdict": ("clean hierarchy" if not cycles and not orphans
                        else "%d cycle(s), %d orphan(s)" % (len(cycles), len(orphans)))}


def concept_relate(edges: Any, source: str, target: str) -> Dict[str, Any]:
    """Shortest concept path (BFS) between two nodes in a relation graph."""
    triples = _triples(edges)
    src, dst = rb.clean(source, 60), rb.clean(target, 60)
    if not triples or not src or not dst:
        return {"ok": False, "error": "edges, source and target required",
                "example": {"edges": [["dog", "is_a", "animal"]],
                            "source": "dog", "target": "animal"}}
    graph: Dict[str, set] = {}
    for s, _p, o in triples:
        graph.setdefault(s, set()).add(o)
    queue: List[List[str]] = [[src]]
    seen = {src}
    while queue:
        path = queue.pop(0)
        node = path[-1]
        if node == dst:
            return {"ok": True, "found": True, "path": path, "hops": len(path) - 1,
                    "verdict": "%d hop(s)" % (len(path) - 1)}
        for nxt in sorted(graph.get(node, ())):
            if nxt not in seen:
                seen.add(nxt)
                queue.append(path + [nxt])
    return {"ok": True, "found": False, "path": [],
            "verdict": "no relation path found"}


def schema_map(source: Any, target: Any) -> Dict[str, Any]:
    """Map fields between two schemas (exact, normalised, then fuzzy)."""
    src = [rb.clean(f if not isinstance(f, dict) else f.get("name"), 60) for f in _as_list(source)]
    dst = [rb.clean(f if not isinstance(f, dict) else f.get("name"), 60) for f in _as_list(target)]
    src, dst = [s for s in src if s], [d for d in dst if d]
    if not src or not dst:
        return {"ok": False, "error": "source and target fields required",
                "example": {"source": ["user_id", "fullName"], "target": ["id", "name"]}}

    def _norm(x: str) -> str:
        return re.sub(r"[^a-z0-9]", "", x.lower())

    mapping, used = [], set()
    for field in src:
        match = next((d for d in dst if d.lower() == field.lower()), None)
        if not match:
            match = next((d for d in dst if _norm(d) == _norm(field)), None)
        if not match:
            candidates = [(rb.jaccard(field, d), d) for d in dst if d not in used]
            best = max(candidates, default=(0.0, None))
            match = best[1] if best[0] >= 0.5 else None
        if match:
            used.add(match)
            mapping.append({"source": field, "target": match,
                            "confidence": 1.0 if field.lower() == match.lower() else 0.8})
    unmapped_src = [s for s in src if s not in {m["source"] for m in mapping}]
    unmapped_dst = [d for d in dst if d not in used]
    return {"ok": True, "source_fields": len(src), "target_fields": len(dst),
            "mapping": mapping, "unmapped_source": unmapped_src,
            "unmapped_target": unmapped_dst,
            "verdict": "%d mapped, %d left over" % (len(mapping),
                                                    len(unmapped_src) + len(unmapped_dst))}


# =========================================================================== #
# datasets + labelling (HF Datasets, Kaggle, Argilla, Label Studio, Snorkel…)
# =========================================================================== #
def dataset_card(meta: Any) -> Dict[str, Any]:
    """Audit a dataset card: which required sections are actually filled in."""
    info = meta if isinstance(meta, dict) else {}
    if not info:
        return {"ok": False, "error": "dataset metadata required",
                "example": {"name": "x", "description": "...", "license": "MIT",
                            "splits": {"train": 1000}}}
    required = {
        "name": "identity", "description": "what it is and why",
        "license": "usage rights", "splits": "size per split",
        "source": "where the data came from", "language": "language codes",
        "preprocessing": "how it was cleaned", "limitations": "known biases/gaps",
    }
    missing = [k for k in required if not info.get(k)]
    splits = info.get("splits") if isinstance(info.get("splits"), dict) else {}
    total = sum(_num(v) for v in splits.values())
    coverage = 1 - len(missing) / len(required)
    return {"ok": True, "complete": not missing, "sections_present": len(required) - len(missing),
            "sections_required": len(required), "missing": missing,
            "completeness_pct": round(100 * coverage, 1),
            "rows_total": int(total), "splits": splits,
            "verdict": "card complete" if not missing else "%d section(s) missing" % len(missing)}


def label_plan(items: Any, annotators: int = 2) -> Dict[str, Any]:
    """Plan a labelling round: sample size for precision, agreement target."""
    info = items if isinstance(items, dict) else {}
    pool = int(info.get("pool") or len(_as_list(items)) or 0)
    if not pool:
        return {"ok": False, "error": "pool size required",
                "example": {"pool": 10000, "target_precision": 0.95}}
    annotators_n = max(1, int(annotators or 2))
    target = rb.clamp(_num(info.get("target_precision"), 0.95), 0.5, 0.999, 0.95)
    # sample size for a proportion at 95% confidence
    z = 1.96
    p = target
    margin = 1 - target if target < 1 else 0.05
    n = (z ** 2 * p * (1 - p)) / (max(0.001, margin) ** 2)
    sample = int(min(pool, math.ceil(n)))
    labels = sample * annotators_n
    # expected agreement time: 20 s per label
    hours = labels * 20 / 3600
    return {"ok": True, "pool": pool, "sample": sample,
            "annotators": annotators_n, "labels_needed": labels,
            "target_precision": target,
            "min_kappa": 0.6 if annotators_n > 1 else None,
            "agreement_check": ("Cohen's kappa on a 200-item overlap set before the batch"
                                if annotators_n > 1 else "single annotator: review 10% manually"),
            "estimated_hours": round(hours, 1),
            "verdict": "label %d item(s)" % sample}


def kappa_check(pairs: Any) -> Dict[str, Any]:
    """Cohen's kappa between two annotators from (a, b) label pairs."""
    rows = [p for p in _as_list(pairs) if isinstance(p, (list, tuple)) and len(p) >= 2]
    if len(rows) < 5:
        return {"ok": False, "error": "at least 5 label pairs required",
                "example": {"pairs": [["yes", "yes"], ["no", "no"], ["yes", "no"]]}}
    n = len(rows)
    agree = sum(1 for a, b in rows if str(a) == str(b))
    po = agree / n
    labels_a = [str(a) for a, _ in rows]
    labels_b = [str(b) for _, b in rows]
    universe = sorted(set(labels_a) | set(labels_b))
    pe = sum((labels_a.count(l) / n) * (labels_b.count(l) / n) for l in universe)
    kappa = (po - pe) / (1 - pe) if pe < 1 else 1.0
    return {"ok": True, "pairs": n, "observed_agreement": round(po, 4),
            "expected_agreement": round(pe, 4), "kappa": round(kappa, 4),
            "band": ("almost perfect" if kappa >= 0.8 else "substantial" if kappa >= 0.6
                     else "moderate" if kappa >= 0.4 else "poor"),
            "verdict": "agreement %.2f (kappa %.2f)" % (po, kappa)}


# =========================================================================== #
# synthetic data (SDV, Mimesis, Gretel, YData Synthetic, CTGAN)
# =========================================================================== #
def synth_plan(columns: Any, rows: int = 1000) -> Dict[str, Any]:
    """Plan synthetic generation: per-column strategy and constraint notes."""
    cols = []
    for item in _as_list(columns):
        if isinstance(item, dict):
            cols.append({"name": rb.clean(item.get("name"), 60),
                         "type": rb.clean(item.get("type") or "float", 20).lower(),
                         "unique": int(item.get("unique") or 0)})
        else:
            cols.append({"name": rb.clean(item, 60), "type": "float", "unique": 0})
    cols = [c for c in cols if c["name"]]
    if not cols:
        return {"ok": False, "error": "columns required",
                "example": {"columns": [{"name": "age", "type": "int"},
                                        {"name": "city", "type": "category", "unique": 40}]}}
    total = max(1, int(rows or 1000))
    plan = []
    for col in cols:
        kind = col["type"]
        if kind in ("int", "integer", "float", "number"):
            strategy = "fit the marginal distribution, then re-sample"
        elif kind in ("category", "string", "object"):
            strategy = ("sample from the empirical frequencies"
                        if col["unique"] <= 50 else "generative model or faker with patterns")
        elif kind in ("date", "datetime"):
            strategy = "resample dates inside the observed range, keep the ordering"
        else:
            strategy = "inspect and choose explicitly"
        plan.append({"column": col["name"], "type": kind, "strategy": strategy})
    return {"ok": True, "rows": total, "columns": len(cols), "plan": plan,
            "constraints": ["keep foreign keys consistent with the parent table",
                            "preserve unique keys",
                            "never copy real personal data into the synthetic set"],
            "verdict": "%d rows x %d columns planned" % (total, len(cols))}


def fidelity_check(real: Any, synth: Any) -> Dict[str, Any]:
    """Compare real vs synthetic distributions (mean/std/quantile gaps)."""
    def _stats(values: Any) -> Dict[str, float]:
        xs = sorted(_num(v, 0.0) for v in _as_list(values))
        if not xs:
            return {"n": 0, "mean": 0.0, "std": 0.0, "p50": 0.0}
        mean = sum(xs) / len(xs)
        var = sum((x - mean) ** 2 for x in xs) / max(1, len(xs) - 1)
        return {"n": len(xs), "mean": mean, "std": math.sqrt(var),
                "p50": xs[len(xs) // 2]}

    a, b = _stats(real), _stats(synth)
    if not a["n"] or not b["n"]:
        return {"ok": False, "error": "real and synthetic values required"}
    def _gap(x: float, y: float) -> float:
        base = abs(x) or 1e-9
        return abs(x - y) / base
    gaps = {"mean": round(_gap(a["mean"], b["mean"]), 4),
            "std": round(_gap(a["std"], b["std"]), 4),
            "median": round(_gap(a["p50"], b["p50"]), 4)}
    worst = max(gaps.values())
    score = round(max(0.0, 1 - worst), 4)
    return {"ok": True, "real": {k: round(v, 4) for k, v in a.items()},
            "synthetic": {k: round(v, 4) for k, v in b.items()},
            "relative_gaps": gaps, "fidelity_score": score,
            "verdict": ("good fidelity" if score >= 0.9 else
                        "acceptable" if score >= 0.75 else "retrain the generator")}


def privacy_check(rows: Any, quasi_identifiers: Any = ()) -> Dict[str, Any]:
    """k-anonymity estimate over the quasi-identifier columns."""
    data = [r for r in _as_list(rows) if isinstance(r, dict)]
    if not data:
        return {"ok": False, "error": "rows required",
                "example": {"rows": [{"age": 30, "city": "Lahore", "name": "A"}],
                            "quasi_identifiers": ["age", "city"]}}
    qis = [rb.clean(q, 40) for q in _as_list(quasi_identifiers)] or \
          [c for c in data[0] if c.lower() not in ("name", "email", "phone", "id")]
    groups: Dict[Tuple, int] = {}
    for row in data:
        key = tuple(str(row.get(q, "")) for q in qis)
        groups[key] = groups.get(key, 0) + 1
    sizes = sorted(groups.values())
    k = sizes[0] if sizes else 0
    unique = sum(1 for v in sizes if v == 1)
    return {"ok": True, "rows": len(data), "quasi_identifiers": qis,
            "equivalence_classes": len(groups), "k_anonymity": k,
            "singleton_classes": unique,
            "risk": ("high" if k <= 1 else "medium" if k < 5 else "low"),
            "advice": ["generalise or bucket the quasi-identifiers",
                       "drop direct identifiers entirely",
                       "target k >= 5 for anything leaving the device"],
            "verdict": "k=%d (%d singleton row(s))" % (k, unique)}


# =========================================================================== #
# data profiling (ydata-profiling, Sweetviz, D-Tale)
# =========================================================================== #
def profile_table(rows: Any) -> Dict[str, Any]:
    """Column-wise profile: type, nulls, uniqueness and basic statistics."""
    data = [r for r in _as_list(rows) if isinstance(r, dict)]
    if not data:
        return {"ok": False, "error": "rows required",
                "example": {"rows": [{"id": 1, "city": "Lahore"}]}}
    columns: Dict[str, Dict[str, Any]] = {}
    for name in data[0].keys():
        values = [row.get(name) for row in data]
        present = [v for v in values if v not in (None, "")]
        numeric = [v for v in present if isinstance(v, (int, float)) and not isinstance(v, bool)]
        profile: Dict[str, Any] = {"dtype": "number" if len(numeric) == len(present) and present else
                                   "mixed" if numeric else "text",
                                   "nulls": len(values) - len(present),
                                   "null_pct": round(100 * (len(values) - len(present)) / len(values), 2),
                                   "unique": len({str(v) for v in present})}
        if numeric:
            ordered = sorted(float(v) for v in numeric)
            mean = sum(ordered) / len(ordered)
            profile.update({"min": ordered[0], "max": ordered[-1],
                            "mean": round(mean, 4),
                            "p50": ordered[len(ordered) // 2]})
        else:
            counts: Dict[str, int] = {}
            for value in present:
                counts[str(value)] = counts.get(str(value), 0) + 1
            profile["top_values"] = sorted(counts.items(), key=lambda kv: -kv[1])[:3]
        columns[name] = profile
    return {"ok": True, "rows": len(data), "columns": len(columns), "profile": columns,
            "verdict": "profiled %d column(s)" % len(columns)}


def eda_report(rows: Any) -> Dict[str, Any]:
    """Quick EDA: missingness + strongest numeric correlations."""
    data = [r for r in _as_list(rows) if isinstance(r, dict)]
    if len(data) < 3:
        return {"ok": False, "error": "at least 3 rows required"}
    columns = list(data[0].keys())
    numeric_cols = []
    for name in columns:
        values = [r.get(name) for r in data]
        if all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in values):
            numeric_cols.append(name)
    pairs = []
    for i, a in enumerate(numeric_cols):
        for b in numeric_cols[i + 1:]:
            xs = [float(r[a]) for r in data]
            ys = [float(r[b]) for r in data]
            ma, mb = sum(xs) / len(xs), sum(ys) / len(ys)
            cov = sum((x - ma) * (y - mb) for x, y in zip(xs, ys))
            va = sum((x - ma) ** 2 for x in xs) ** 0.5
            vb = sum((y - mb) ** 2 for y in ys) ** 0.5
            r = cov / (va * vb) if va and vb else 0.0
            pairs.append({"a": a, "b": b, "pearson": round(r, 4)})
    pairs.sort(key=lambda p: -abs(p["pearson"]))
    missing = {c: sum(1 for r in data if r.get(c) in (None, "")) for c in columns}
    return {"ok": True, "rows": len(data), "numeric_columns": numeric_cols,
            "correlations": pairs[:10], "missing": {k: v for k, v in missing.items() if v},
            "verdict": ("top pair %s~%s (r=%.2f)" % (pairs[0]["a"], pairs[0]["b"], pairs[0]["pearson"])
                        if pairs else "no numeric pairs")}


def outlier_scan(values: Any, method: str = "iqr") -> Dict[str, Any]:
    """Flag outliers with the IQR rule or a z-score cut."""
    xs = [(_num(v, 0.0), i) for i, v in enumerate(_as_list(values))]
    if len(xs) < 4:
        return {"ok": False, "error": "at least 4 numeric values required"}
    ordered = sorted(x for x, _ in xs)
    if rb.clean(method, 10).lower() == "z":
        mean = sum(ordered) / len(ordered)
        sd = (sum((x - mean) ** 2 for x in ordered) / max(1, len(ordered) - 1)) ** 0.5
        flags = [{"index": i, "value": x, "z": round((x - mean) / sd, 3)}
                 for x, i in xs if sd and abs((x - mean) / sd) > 3]
        rule = "|z| > 3"
    else:
        def _q(p: float) -> float:
            pos = p * (len(ordered) - 1)
            lo = int(math.floor(pos))
            hi = min(len(ordered) - 1, lo + 1)
            return ordered[lo] + (ordered[hi] - ordered[lo]) * (pos - lo)
        q1, q3 = _q(0.25), _q(0.75)
        iqr = q3 - q1
        low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        flags = [{"index": i, "value": x} for x, i in xs if x < low or x > high]
        rule = "outside [%.2f, %.2f] (1.5 IQR)" % (low, high)
    return {"ok": True, "values": len(xs), "rule": rule, "outliers": flags[:50],
            "outlier_count": len(flags),
            "verdict": "%d outlier(s)" % len(flags)}


# =========================================================================== #
# math + symbolic (SymPy, SageMath, Pint, uncertainties, mpmath, Mathics)
# =========================================================================== #
_UNITS = {
    "m": ("length", 1.0), "km": ("length", 1000.0), "cm": ("length", 0.01),
    "mm": ("length", 0.001), "in": ("length", 0.0254), "ft": ("length", 0.3048),
    "mi": ("length", 1609.344), "yd": ("length", 0.9144),
    "g": ("mass", 0.001), "kg": ("mass", 1.0), "mg": ("mass", 1e-6), "lb": ("mass", 0.45359237),
    "oz": ("mass", 0.028349523),
    "s": ("time", 1.0), "ms": ("time", 0.001), "min": ("time", 60.0), "h": ("time", 3600.0),
    "day": ("time", 86400.0),
    "b": ("data", 1.0), "kb": ("data", 1024.0), "mb": ("data", 1024.0 ** 2),
    "gb": ("data", 1024.0 ** 3), "tb": ("data", 1024.0 ** 4),
}


def units_check(value: float, unit: str, target: str = "") -> Dict[str, Any]:
    """Convert between compatible units; refuse incompatible dimensions."""
    src = rb.clean(unit, 12).lower()
    dst = rb.clean(target, 12).lower() or src
    amount = _num(value, 0.0)
    if src not in _UNITS:
        return {"ok": False, "error": "unknown unit %r" % src,
                "known": sorted(_UNITS)}
    if dst not in _UNITS:
        return {"ok": False, "error": "unknown target unit %r" % dst}
    dim_a, scale_a = _UNITS[src]
    dim_b, scale_b = _UNITS[dst]
    if dim_a != dim_b:
        return {"ok": True, "compatible": False,
                "verdict": "%s (%s) and %s (%s) measure different things"
                           % (src, dim_a, dst, dim_b)}
    converted = amount * scale_a / scale_b
    return {"ok": True, "compatible": True, "value": amount, "from": src, "to": dst,
            "result": round(converted, 10), "dimension": dim_a,
            "verdict": "%.4g %s = %.4g %s" % (amount, src, converted, dst)}


def symbolic_solve(expression: str, variable: str = "x") -> Dict[str, Any]:
    """Solve linear and quadratic equations written as 'ax^2 + bx + c = 0'."""
    text = rb.clean(expression, 200).replace(" ", "")
    var = rb.clean(variable, 8) or "x"
    if not text:
        return {"ok": False, "error": "expression required",
                "example": {"expression": "2x^2 - 8 = 0", "variable": "x"}}
    if "=" in text:
        left, _, right = text.partition("=")
        text = "(%s)-(%s)" % (left or "0", right or "0")
    # extract coefficients by sampling the polynomial at three points is fragile;
    # instead require a simple polynomial form
    pattern = re.compile(r"([+-]?\d*\.?\d*)\*?%s(?:\^(\d+))?" % re.escape(var))
    coeffs: Dict[int, float] = {0: 0.0}
    consumed = 0.0
    for match in pattern.finditer(text):
        raw, power = match.group(1), match.group(2)
        coef = -1.0 if raw == "-" else (1.0 if raw in ("", "+") else float(raw))
        deg = int(power) if power else 1
        coeffs[deg] = coeffs.get(deg, 0.0) + coef
        consumed += 1
    constant = re.sub(pattern, "0", text)
    try:
        const_val = eval(re.sub(r"[^0-9+\-*/().]", "", constant) or "0", {"__builtins__": {}}) if constant.strip() else 0
    except Exception:
        const_val = 0.0
    coeffs[0] = coeffs.get(0, 0.0) + float(const_val or 0.0)
    a = coeffs.get(2, 0.0)
    b = coeffs.get(1, 0.0)
    c = coeffs.get(0, 0.0)
    if not consumed and not c:
        return {"ok": False, "error": "could not parse a polynomial in %r" % var}
    if abs(a) > 1e-12:
        disc = b * b - 4 * a * c
        if disc < 0:
            return {"ok": True, "type": "quadratic", "discriminant": round(disc, 6),
                    "roots": [], "real": False,
                    "verdict": "no real roots (discriminant < 0)"}
        sq = math.sqrt(disc)
        roots = sorted({round((-b + sq) / (2 * a), 8), round((-b - sq) / (2 * a), 8)})
        return {"ok": True, "type": "quadratic", "a": a, "b": b, "c": c,
                "discriminant": round(disc, 6), "roots": roots, "real": True,
                "verdict": "%d real root(s)" % len(roots)}
    if abs(b) > 1e-12:
        return {"ok": True, "type": "linear", "a": b, "b": c,
                "roots": [round(-c / b, 8)], "real": True,
                "verdict": "one root"}
    return {"ok": True, "type": "constant", "roots": [],
            "verdict": "identity" if abs(c) < 1e-12 else "no solution"}


def precision_plan(digits: int = 15, operations: int = 1000) -> Dict[str, Any]:
    """Float precision plan: epsilon, error growth and when to switch to Decimal."""
    bits = max(1, int(digits or 15))
    eps = 2.0 ** -(bits * 3.32) if bits <= 15 else 1e-15
    ops = max(1, int(operations or 1000))
    drift = eps * math.sqrt(ops)
    use_decimal = drift > 1e-9 or bits > 15
    return {"ok": True, "float_digits": bits, "epsilon": eps,
            "operations": ops, "expected_drift": drift,
            "use_decimal": use_decimal,
            "advice": (["use Decimal or integer cents for money",
                        "avoid subtracting nearly equal floats",
                        "compare with a tolerance, never with =="] if use_decimal else
                       ["float64 is fine for this workload"]),
            "verdict": "float ok" if not use_decimal else "switch to Decimal"}


# =========================================================================== #
# compute accelerators (Numba, Cython, CuPy, Modin, Vaex)
# =========================================================================== #
def jit_plan(code_meta: Any) -> Dict[str, Any]:
    """Decide between JIT, vectorisation and plain Python from the profile."""
    info = code_meta if isinstance(code_meta, dict) else {}
    loops = int(info.get("loops") or 0)
    calls = int(info.get("calls") or 0)
    numeric_heavy = bool(info.get("numeric", True))
    vectorisable = bool(info.get("vectorisable", False))
    if not loops and not calls:
        return {"ok": False, "error": "loops or calls required",
                "example": {"loops": 2, "calls": 1_000_000, "numeric": True,
                            "vectorisable": True}}
    if vectorisable:
        choice, why = "numpy vectorisation", "operation is element-wise"
        speedup = "10-100x"
    elif numeric_heavy and loops >= 2:
        choice, why = "numba @njit", "tight numeric loops"
        speedup = "5-50x"
    elif loops >= 2:
        choice, why = "cython typed loop", "python-level loops with mixed types"
        speedup = "2-10x"
    else:
        choice, why = "no change", "the work is in library calls, not your loop"
        speedup = "1x"
    return {"ok": True, "loops": loops, "calls": calls, "choice": choice, "why": why,
            "expected_speedup": speedup,
            "rules": ["profile before optimising", "keep the pure-Python fallback for tests",
                      "JIT warm-up counts: measure steady state"],
            "verdict": "use %s" % choice}


def vector_plan(array_meta: Any) -> Dict[str, Any]:
    """Memory/chunking plan for a large array computation."""
    info = array_meta if isinstance(array_meta, dict) else {}
    shape = [int(x) for x in _as_list(info.get("shape")) if _num(x, 0) > 0]
    dtype = int(info.get("itemsize") or 8)
    if not shape:
        return {"ok": False, "error": "shape required",
                "example": {"shape": [1_000_000, 512], "itemsize": 4}}
    elements = 1
    for dim in shape:
        elements *= dim
    total_mb = elements * dtype / (1024 ** 2)
    chunk_rows = max(1, int((256 * 1024 ** 2) / max(1, dtype * (elements // shape[0] or 1))))
    return {"ok": True, "shape": shape, "itemsize": dtype, "elements": elements,
            "memory_mb": round(total_mb, 2), "chunk_rows": chunk_rows,
            "advice": (["fits in RAM — process at once"] if total_mb <= 1024 else
                       ["process in row chunks of %d" % chunk_rows,
                        "keep results in float32 if precision allows",
                        "write incrementally to disk instead of materialising"]),
            "verdict": "%.1f MB" % total_mb}


def dataframe_scale_plan(data_meta: Any) -> Dict[str, Any]:
    """Pick a dataframe engine (pandas/modin/vaex/polars) from size + shape."""
    info = data_meta if isinstance(data_meta, dict) else {}
    rows = int(info.get("rows") or 0)
    cols = int(info.get("cols") or 0)
    bytes_per_cell = int(info.get("bytes_per_cell") or 8)
    if not rows or not cols:
        return {"ok": False, "error": "rows and cols required",
                "example": {"rows": 50_000_000, "cols": 40}}
    memory_gb = rows * cols * bytes_per_cell / (1024 ** 3)
    if memory_gb < 1:
        engine, why = "pandas", "fits comfortably in memory"
    elif memory_gb < 8:
        engine, why = "polars (or pandas with dtypes trimmed)", "needs a faster engine"
    elif memory_gb < 64:
        engine, why = "modin / dask", "larger than comfortable in one process"
    else:
        engine, why = "vaex / out-of-core + columnar files", "too large to materialise"
    return {"ok": True, "rows": rows, "cols": cols, "memory_gb": round(memory_gb, 3),
            "engine": engine, "why": why,
            "savings": ["downcast floats to float32 (-50%)",
                        "categoricals for repeated strings",
                        "read only the needed columns",
                        "store as parquet/arrow, not csv"],
            "verdict": "%s (%.1f GB)" % (engine, memory_gb)}


__all__ = ["graph_query", "sparql_plan", "shacl_check", "schema_design",
           "ontology_check", "concept_relate", "schema_map",
           "dataset_card", "label_plan", "kappa_check",
           "synth_plan", "fidelity_check", "privacy_check",
           "profile_table", "eda_report", "outlier_scan",
           "units_check", "symbolic_solve", "precision_plan",
           "jit_plan", "vector_plan", "dataframe_scale_plan"]