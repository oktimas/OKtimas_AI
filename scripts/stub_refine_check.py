# -*- coding: utf-8 -*-
"""Refined stub check for the 137 candidates from stub_triage.json.

The first pass marked any module containing the word TODO/placeholder — that
catches real modules whose repo name is todo.txt / todo-tree etc. This pass
uses AST: a module is a TRUE stub only when
    * every function body is pass / ... / docstring / raise NotImplementedError
    * and it has no non-trivial classes
(or the file has no code at all).

Reads only the 137 candidate files (fast).
Writes docs/STUB_TRIAGE_REFINED.md + brain/data/stub_refined.json
"""
import ast
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRAIN = os.path.join(ROOT, "brain")
SRC = os.path.join(ROOT, "brain", "data", "stub_triage.json")
OUT_MD = os.path.join(ROOT, "docs", "STUB_TRIAGE_REFINED.md")
OUT_JSON = os.path.join(ROOT, "brain", "data", "stub_refined.json")


def trivial(node):
    body = list(node.body)
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
            and isinstance(body[0].value.value, str):
        body = body[1:]
    if not body:
        return True
    for st in body:
        if isinstance(st, ast.Pass):
            continue
        if isinstance(st, ast.Expr) and isinstance(st.value, ast.Constant) and st.value.value is Ellipsis:
            continue
        if isinstance(st, ast.Raise):
            exc = st.exc
            name = ""
            if isinstance(exc, ast.Call) and isinstance(exc.func, ast.Name):
                name = exc.func.id
            elif isinstance(exc, ast.Name):
                name = exc.id
            if name == "NotImplementedError":
                continue
        return False
    return True


def classify(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return {"verdict": "syntax_error", "funcs": 0, "nontrivial": 0}
    funcs = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    classes = [n for n in tree.body if isinstance(n, ast.ClassDef)]
    nontrivial = 0
    for f in funcs:
        if not trivial(f):
            nontrivial += 1
    for c in classes:
        for f in [m for m in c.body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))]:
            if not trivial(f):
                nontrivial += 1
    has_code = bool(funcs or classes)
    if not has_code:
        verdict = "empty_module"
    elif nontrivial == 0:
        verdict = "true_stub"
    else:
        verdict = "real_module"
    return {"verdict": verdict, "funcs": len(funcs), "classes": len(classes),
            "nontrivial": nontrivial, "lines": len(text.splitlines())}


def main():
    data = json.load(open(SRC, encoding="utf-8"))
    candidates = data.get("unused", []) + data.get("used", [])
    out = []
    for rec in candidates:
        name = rec["module"]
        path = os.path.join(BRAIN, name + ".py")
        if not os.path.isfile(path):
            continue
        info = classify(path)
        info.update({"module": name, "refs": rec.get("refs", 0),
                     "first_marks": rec.get("marks", [])})
        out.append(info)

    from collections import Counter
    verdicts = Counter(x["verdict"] for x in out)
    lines = ["# STUB TRIAGE — refined (AST) — %s" % __import__("time").strftime("%Y-%m-%d"),
             "", "| verdict | count |", "|---|---|"]
    for k, v in verdicts.most_common():
        lines.append("| %s | %d |" % (k, v))
    lines += ["", "## true stubs (unused)", "", "| module | lines | funcs |", "|---|---|---|"]
    true_unused = [x for x in out if x["verdict"] == "true_stub" and not x["refs"]]
    for x in true_unused:
        lines.append("| %s | %d | %d |" % (x["module"], x["lines"], x["funcs"]))
    lines += ["", "## true stubs (used — keep)", "", "| module | refs |", "|---|---|"]
    for x in out:
        if x["verdict"] == "true_stub" and x["refs"]:
            lines.append("| %s | %d |" % (x["module"], x["refs"]))
    with open(OUT_MD, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("verdicts:", dict(verdicts))
    print("true_stub unused:", [(x["module"], x["lines"]) for x in true_unused])
    print("wrote", OUT_MD)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
