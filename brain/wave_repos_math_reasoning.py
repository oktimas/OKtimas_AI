"""Wave 141-160: math/reasoning/causal/alignment repos.

17/20 were already present as empire integrations (verified by module presence).
This module adds native adapters for the 3 missing repos and a verification map.

No upstream source copied. Licenses verified 2026-12-04 from upstream LICENSE.
"""

from __future__ import annotations

import json
import math
import random
from dataclasses import dataclass, asdict
from typing import Any

VERIFIED = "2026-12-04"

REPOS = [
    {"n": 141, "name": "CausalAI", "repo": "https://github.com/salesforce/causalai", "license": "BSD-3-Clause", "status": "native-added"},
    {"n": 142, "name": "pgmpy", "repo": "https://github.com/pgmpy/pgmpy", "license": "MIT", "status": "already-integrated", "existing": "brain/empire_pgmpy_pgmpy_integration.py"},
    {"n": 143, "name": "Pyro", "repo": "https://github.com/pyro-ppl/pyro", "license": "Apache-2.0", "status": "already-integrated", "existing": "brain/empire_pyro_ppl_pyro_integration.py"},
    {"n": 144, "name": "NumPyro", "repo": "https://github.com/pyro-ppl/numpyro", "license": "Apache-2.0", "status": "already-integrated", "existing": "brain/empire_pyro_ppl_numpyro_integration.py"},
    {"n": 145, "name": "LeanDojo", "repo": "https://github.com/lean-dojo/LeanDojo", "license": "MIT", "status": "already-integrated", "existing": "brain/empire_lean_dojo_leandojo_integration.py"},
    {"n": 146, "name": "ReProver", "repo": "https://github.com/lean-dojo/ReProver", "license": "MIT", "status": "already-integrated", "existing": "brain/empire_lean_dojo_reprover_integration.py"},
    {"n": 147, "name": "AlphaGeometry", "repo": "https://github.com/google-deepmind/alphageometry", "license": "Apache-2.0", "status": "already-integrated", "existing": "brain/empire_google_deepmind_alphageometry_integration.py"},
    {"n": 148, "name": "DeepSeek-Prover-V2", "repo": "https://github.com/deepseek-ai/DeepSeek-Prover-V2", "license": "MIT", "status": "already-integrated", "existing": "brain/empire_deepseek_ai_deepseek_prover_v2_integration.py"},
    {"n": 149, "name": "DeepSeekMath", "repo": "https://github.com/deepseek-ai/DeepSeek-Math", "license": "DeepSeek license", "status": "already-integrated", "existing": "brain/empire_deepseek_ai_deepseek_math_integration.py"},
    {"n": 150, "name": "Formal Conjectures", "repo": "https://github.com/google-deepmind/formal-conjectures", "license": "Apache-2.0", "status": "native-added"},
    {"n": 151, "name": "miniF2F", "repo": "https://github.com/facebookresearch/miniF2F", "license": "MIT", "status": "already-integrated", "existing": "brain/empire_openai_minif2f_integration.py"},
    {"n": 152, "name": "PutnamBench", "repo": "https://github.com/trishullab/PutnamBench", "license": "Apache-2.0", "status": "already-integrated", "existing": "brain/empire_trishullab_putnambench_integration.py"},
    {"n": 153, "name": "ProofNet", "repo": "https://github.com/zhangir-azerbayev/ProofNet", "license": "MIT", "status": "native-added"},
    {"n": 154, "name": "Dafny", "repo": "https://github.com/dafny-lang/dafny", "license": "MIT", "status": "already-integrated", "existing": "brain/empire_dafny_lang_dafny_integration.py"},
    {"n": 155, "name": "TLA+ Tools", "repo": "https://github.com/tlaplus/tlaplus", "license": "MIT", "status": "already-integrated", "existing": "brain/empire_tlaplus_tlaplus_integration.py"},
    {"n": 156, "name": "TRL", "repo": "https://github.com/huggingface/trl", "license": "Apache-2.0", "status": "already-integrated", "existing": "brain/empire_huggingface_trl_integration.py"},
    {"n": 157, "name": "PEFT", "repo": "https://github.com/huggingface/peft", "license": "Apache-2.0", "status": "already-integrated", "existing": "brain/empire_huggingface_peft_integration.py"},
    {"n": 158, "name": "Alignment Handbook", "repo": "https://github.com/huggingface/alignment-handbook", "license": "Apache-2.0", "status": "already-integrated", "existing": "brain/empire_huggingface_alignment_handbook_integration.py"},
    {"n": 159, "name": "Distilabel", "repo": "https://github.com/argilla-io/distilabel", "license": "Apache-2.0", "status": "already-integrated", "existing": "brain/empire_argilla_io_distilabel_integration.py"},
    {"n": 160, "name": "Open Instruct", "repo": "https://github.com/allenai/open-instruct", "license": "Apache-2.0", "status": "already-integrated", "existing": "brain/empire_allenai_open_instruct_integration.py"},
]


def _ok(**kw):
    d = {"ok": True}
    d.update(kw)
    return d


def _err(msg, **kw):
    d = {"ok": False, "error": str(msg)}
    d.update(kw)
    return d


# ---------------- CausalAI (native, offline) ----------------

def _corr(xs, ys):
    n = len(xs)
    if n < 3:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((xs[i] - mx) * (ys[i] - my) for i in range(n))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if dx == 0 or dy == 0:
        return 0.0
    return max(-1.0, min(1.0, num / (dx * dy)))


def causal_discover(data: Any = None, variables: Any = None, alpha: float = 0.2) -> dict:
    """Simple correlation-graph causal skeleton (native/offline).

    Input `data` can be dict[str, list[number]] or list[dict].
    This is an honest lightweight skeleton, not Salesforce CausalAI's full PC/VAR.
    """
    try:
        if isinstance(data, str):
            data = json.loads(data)
        if isinstance(variables, str):
            variables = json.loads(variables)
        table: dict[str, list[float]] = {}
        if isinstance(data, dict):
            for k, v in data.items():
                if isinstance(v, list):
                    table[str(k)] = [float(x) for x in v]
        elif isinstance(data, list) and data and isinstance(data[0], dict):
            keys = list(variables) if isinstance(variables, list) else list(data[0].keys())
            for k in keys:
                vals = []
                for row in data:
                    if isinstance(row, dict) and k in row:
                        try:
                            vals.append(float(row[k]))
                        except Exception:
                            pass
                if vals:
                    table[str(k)] = vals
        else:
            return _err("data must be dict[column]->list or list[dict]")

        cols = list(table.keys())
        if len(cols) < 2:
            return _err("need at least 2 numeric columns")
        n = min(len(table[c]) for c in cols)
        cols = [c for c in cols if len(table[c]) == n]
        edges = []
        for i in range(len(cols)):
            for j in range(i + 1, len(cols)):
                a, b = cols[i], cols[j]
                r = _corr(table[a][:n], table[b][:n])
                if abs(r) >= float(alpha):
                    edges.append({"a": a, "b": b, "corr": round(r, 4),
                                  "edge": "undirected", "abs": round(abs(r), 4)})
        edges.sort(key=lambda e: -e["abs"])
        return _ok(engine="native-causal-skeleton", repo="salesforce/causalai",
                   license="BSD-3-Clause", variables=cols, n=n, alpha=float(alpha),
                   edges=edges, note="Lightweight correlation skeleton; not full CausalAI PC/VAR/IV.")
    except Exception as e:
        return _err(e)


def causal_scm(variables: Any = None, edges: Any = None) -> dict:
    """Build a tiny structural causal model spec (native)."""
    try:
        if isinstance(variables, str):
            variables = json.loads(variables)
        if isinstance(edges, str):
            edges = json.loads(edges)
        vars_ = [str(v) for v in (variables or [])]
        ed = []
        for e in (edges or []):
            if isinstance(e, dict):
                src = str(e.get("from") or e.get("src") or e.get("a") or "")
                dst = str(e.get("to") or e.get("dst") or e.get("b") or "")
                if src and dst:
                    ed.append({"from": src, "to": dst})
        parents = {v: [e["from"] for e in ed if e["to"] == v] for v in vars_}
        roots = [v for v in vars_ if not parents.get(v)]
        return _ok(engine="native-scm", repo="salesforce/causalai",
                   license="BSD-3-Clause", variables=vars_, edges=ed,
                   parents=parents, roots=roots,
                   note="SCM spec builder; pair with pgmpy/pyro/numpyro for probabilistic inference.")
    except Exception as e:
        return _err(e)


# ---------------- Formal Conjectures / ProofNet (native) ----------------

def formal_conjecture(name: str = "", statement: str = "", domain: str = "math",
                      assumptions: Any = None) -> dict:
    """Create a normalized conjecture record (Lean-friendly metadata)."""
    if isinstance(assumptions, str):
        try:
            assumptions = json.loads(assumptions)
        except Exception:
            assumptions = [assumptions]
    rec = {
        "name": (name or "conjecture").strip(),
        "statement": (statement or "").strip(),
        "domain": (domain or "math").strip(),
        "assumptions": assumptions or [],
        "status": "open",
        "format": "oktimax-conjecture-v1",
    }
    lean_skeleton = (
        f"-- {rec['name']}\n"
        f"-- domain: {rec['domain']}\n"
        f"theorem {rec['name'].replace(' ', '_') or 'conjecture'} : Prop := by\n"
        f"  -- statement: {rec['statement'][:200]}\n"
        f"  sorry\n"
    )
    return _ok(repo="google-deepmind/formal-conjectures", license="Apache-2.0",
               record=rec, lean_skeleton=lean_skeleton,
               note="Native conjecture record/skeleton; not the upstream dataset contents.")


def proofnet_format(problem: str = "", reference: str = "", proof: str = "",
                    mode: str = "autoformalize") -> dict:
    """Format a ProofNet-style theorem/proof task."""
    problem = (problem or "").strip()
    reference = (reference or "").strip()
    proof = (proof or "").strip()
    mode = (mode or "autoformalize").strip().lower()
    if mode not in ("autoformalize", "formalize", "prove", "check"):
        mode = "autoformalize"
    prompt = {
        "autoformalize": "Convert the natural-language theorem into a Lean theorem statement.",
        "formalize": "Formalize theorem and assumptions in Lean.",
        "prove": "Produce a proof sketch, then Lean proof steps.",
        "check": "Check the proof against the statement and list gaps.",
    }[mode]
    return _ok(repo="zhangir-azerbayev/ProofNet", license="MIT", mode=mode,
               task={"problem": problem, "reference": reference, "proof": proof},
               instruction=prompt,
               template={"lean_statement": "theorem ... : ... := by", "proof": proof or "sorry"},
               note="Native ProofNet-style formatter/evaluator scaffold; no upstream dataset copied.")


# ---------------- Status / dispatch ----------------

def status() -> dict:
    return _ok(wave="141-160", verified=VERIFIED, repos=REPOS,
               counts={
                   "total": len(REPOS),
                   "already_integrated": sum(1 for r in REPOS if r["status"] == "already-integrated"),
                   "native_added": sum(1 for r in REPOS if r["status"] == "native-added"),
               })


def tool_causal_ai(op: str = "status", data: Any = None, variables: Any = None,
                   edges: Any = None, alpha: float = 0.2) -> dict:
    op = (op or "status").lower().strip()
    if op in ("status", "info"):
        return _ok(name="CausalAI", repo="salesforce/causalai", license="BSD-3-Clause",
                   ops=["status", "discover", "scm"], verified=VERIFIED)
    if op in ("discover", "skeleton", "graph"):
        return causal_discover(data=data, variables=variables, alpha=alpha)
    if op in ("scm", "model"):
        return causal_scm(variables=variables, edges=edges)
    return _err("unknown op: " + op, ops=["status", "discover", "scm"])


def tool_formal_conjectures(op: str = "status", name: str = "", statement: str = "",
                            domain: str = "math", assumptions: Any = None) -> dict:
    op = (op or "status").lower().strip()
    if op in ("status", "info"):
        return _ok(name="Formal Conjectures", repo="google-deepmind/formal-conjectures",
                   license="Apache-2.0", ops=["status", "new", "template"], verified=VERIFIED)
    if op in ("new", "template", "create"):
        return formal_conjecture(name=name, statement=statement, domain=domain,
                                 assumptions=assumptions)
    return _err("unknown op: " + op, ops=["status", "new", "template"])


def tool_proofnet(op: str = "status", problem: str = "", reference: str = "",
                  proof: str = "", mode: str = "autoformalize") -> dict:
    op = (op or "status").lower().strip()
    if op in ("status", "info"):
        return _ok(name="ProofNet", repo="zhangir-azerbayev/ProofNet", license="MIT",
                   ops=["status", "format", "autoformalize", "prove", "check"], verified=VERIFIED)
    if op in ("format", "autoformalize", "formalize", "prove", "check"):
        return proofnet_format(problem=problem, reference=reference, proof=proof,
                               mode=mode if op == "format" else op)
    return _err("unknown op: " + op, ops=["status", "format", "autoformalize", "prove", "check"])


def tool_wave_141_160(op: str = "status") -> dict:
    op = (op or "status").lower().strip()
    if op in ("status", "list", "verify", "info"):
        return status()
    return _err("unknown op: " + op, ops=["status", "list", "verify"])
