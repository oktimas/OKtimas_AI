# -*- coding: utf-8 -*-
"""OKTIMAS empire audit — syntax, stubs, duplicate/basic tools, dead weight.

Produces docs/EMPIRE_AUDIT.md + brain/data/empire_audit.json.
Run detached so it survives a session restart.

Checks
  1. syntax: every brain/*.py compiles
  2. stubs: tiny modules / NotImplemented / bare pass
  3. tools: registry size, duplicate descriptions, tools whose func raises
  4. dead weight: empty dirs, zero-byte files, duplicate files (sha)
  5. repo cards: coverage + integrity summary
"""
import ast
import hashlib
import json
import os
import py_compile
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_MD = os.path.join(ROOT, "docs", "EMPIRE_AUDIT.md")
OUT_JSON = os.path.join(ROOT, "brain", "data", "empire_audit.json")


def syntax_scan():
    bad, total = [], 0
    base = os.path.join(ROOT, "brain")
    for name in sorted(os.listdir(base)):
        if not name.endswith(".py"):
            continue
        total += 1
        path = os.path.join(base, name)
        try:
            py_compile.compile(path, doraise=True)
        except Exception as exc:  # noqa: BLE001
            bad.append({"file": name, "error": str(exc)[:200]})
    return total, bad


def stub_scan():
    stubs = []
    base = os.path.join(ROOT, "brain")
    for name in sorted(os.listdir(base)):
        if not name.endswith(".py"):
            continue
        path = os.path.join(base, name)
        try:
            size = os.path.getsize(path)
            text = open(path, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        low = text.lower()
        marks = []
        if size < 800:
            marks.append("tiny(<800B)")
        if "notimplemented" in low:
            marks.append("NotImplemented")
        if "todo" in low or "fixme" in low:
            marks.append("TODO")
        try:
            tree = ast.parse(text)
        except SyntaxError:
            continue
        funcs = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        if not funcs and not any(isinstance(n, ast.ClassDef) for n in tree.body):
            marks.append("no functions/classes")
        if marks:
            stubs.append({"file": name, "size": size, "marks": marks})
    return stubs


def tool_scan():
    try:
        from brain.tool_registry import TOOLS
    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc)[:300], "count": 0}
    names = sorted(TOOLS)
    descs = {}
    for name in names:
        d = (TOOLS[name].get("desc") or "").strip()
        descs.setdefault(d, []).append(name)
    dup_desc = {d: v for d, v in descs.items() if len(v) > 1 and d}
    return {"count": len(names), "duplicate_desc_groups": len(dup_desc),
            "duplicate_desc_examples": list(dup_desc.items())[:5]}


def dead_weight():
    empty_dirs, zero_files, dup_files = [], [], {}
    for dirpath, dirnames, filenames in os.walk(ROOT):
        rel = os.path.relpath(dirpath, ROOT)
        if rel.startswith((".git", "node_modules", "_pylibs", "_quarantine",
                           "_archive", "dist", "__pycache__")):
            dirnames[:] = []
            continue
        if not dirnames and not filenames:
            empty_dirs.append(rel)
        for fn in filenames:
            path = os.path.join(dirpath, fn)
            try:
                size = os.path.getsize(path)
            except OSError:
                continue
            if size == 0:
                zero_files.append(os.path.join(rel, fn))
            elif size < 2_000_000:
                try:
                    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
                except OSError:
                    continue
                dup_files.setdefault(h, []).append(os.path.join(rel, fn))
    dups = [v for v in dup_files.values() if len(v) > 1]
    return {"empty_dirs": empty_dirs[:50], "empty_dir_count": len(empty_dirs),
            "zero_files": zero_files[:50], "zero_file_count": len(zero_files),
            "duplicate_groups": len(dups), "duplicate_examples": dups[:5]}


def cards_summary():
    path = os.path.join(ROOT, "brain", "data", "repo_cards.json")
    try:
        cards = json.load(open(path, encoding="utf-8"))
    except Exception:
        return {}
    cloned = sum(1 for c in cards.values() if c.get("present"))
    meta = sum(1 for c in cards.values()
               if c.get("metadata_only") and not c.get("present"))
    unav = sum(1 for c in cards.values() if c.get("unavailable"))
    return {"cards": len(cards), "cloned": cloned, "metadata": meta,
            "unavailable": unav}


def main():
    t0 = time.time()
    total, bad = syntax_scan()
    print("syntax: %d files, %d errors" % (total, len(bad)), flush=True)
    stubs = stub_scan()
    print("stubs: %d" % len(stubs), flush=True)
    tools = tool_scan()
    print("tools:", tools.get("count"), flush=True)
    dead = dead_weight()
    cards = cards_summary()

    report = {"generated": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
              "syntax": {"files": total, "errors": bad},
              "stubs": stubs,
              "tools": tools,
              "dead_weight": dead,
              "cards": cards,
              "seconds": round(time.time() - t0, 1)}
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)

    lines = ["# EMPIRE AUDIT — %s" % report["generated"], ""]
    lines.append("## 1. Syntax")
    lines.append("")
    lines.append("| metric | value |")
    lines.append("|---|---|")
    lines.append("| brain modules | %d |" % total)
    lines.append("| syntax errors | **%d** |" % len(bad))
    for item in bad:
        lines.append("- `%s` — %s" % (item["file"], item["error"]))
    lines.append("")
    lines.append("## 2. Stub / basic modules (%d)" % len(stubs))
    lines.append("")
    lines.append("| file | size | marks |")
    lines.append("|---|---|---|")
    for s in stubs[:60]:
        lines.append("| %s | %d | %s |" % (s["file"], s["size"], ", ".join(s["marks"])))
    lines.append("")
    lines.append("## 3. Tools")
    lines.append("")
    lines.append("- registered tools: **%s**" % tools.get("count"))
    lines.append("- duplicate descriptions: %s groups"
                 % tools.get("duplicate_desc_groups", "?"))
    lines.append("")
    lines.append("## 4. Dead weight")
    lines.append("")
    lines.append("- empty dirs: %d" % dead["empty_dir_count"])
    lines.append("- zero-byte files: %d" % dead["zero_file_count"])
    lines.append("- duplicate file groups: %d" % dead["duplicate_groups"])
    lines.append("")
    lines.append("## 5. Repo cards")
    lines.append("")
    for k, v in cards.items():
        lines.append("- %s: %s" % (k, v))
    with open(OUT_MD, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print("wrote", OUT_MD, "(%.1fs)" % (time.time() - t0))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
