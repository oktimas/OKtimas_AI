# -*- coding: utf-8 -*-
"""Stub triage for OKTIMAS brain/ modules.

Kyun
    Audit ne 1,054 stub/basic modules nikale (tiny / NotImplemented / TODO /
    no functions). Mission ke liye sab se bara sawal: inme se kaun **unused**
    hai (quarantine) aur kaun **used** hai (fix ya rakhna).

Kaise (fast, single pass)
    1. brain/*.py scan: size, stub flags
    2. ek hi pass me sab brain/*.py + tests/*.py + scripts/*.py se import
       references collect karo (`from brain import X`, `from brain.X import`,
       `brain.X`, `"brain.X"`), aur registry tool names bhi
    3. stub module ka reference count: 0 -> unreferenced (quarantine candidate)
       >0 -> used (reported, never quarantined)

Usage
    python scripts/stub_triage.py                 # report only
    python scripts/stub_triage.py --apply           # move unreferenced -> _quarantine
Output
    docs/STUB_TRIAGE.md + brain/data/stub_triage.json
"""
import json
import os
import re
import shutil
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRAIN = os.path.join(ROOT, "brain")
TESTS = os.path.join(ROOT, "tests")
SCRIPTS = os.path.join(ROOT, "scripts")
OUT_MD = os.path.join(ROOT, "docs", "STUB_TRIAGE.md")
OUT_JSON = os.path.join(ROOT, "brain", "data", "stub_triage.json")
QDIR = os.path.join(ROOT, "_quarantine", "stubs_%s" % time.strftime("%Y-%m-%d"))
SKIP_DIRS = {".git", "node_modules", "_pylibs", "_quarantine", "_archive",
             "dist", "__pycache__", "external", "repos"}

IMPORT_PATTERNS = [
    re.compile(r"from\s+brain\s+import\s+([A-Za-z0-9_,\s]+)"),
    re.compile(r"from\s+brain\.([A-Za-z0-9_]+)\s+import"),
    re.compile(r"import\s+brain\.([A-Za-z0-9_]+)"),
    re.compile(r"brain\.([A-Za-z0-9_]+)"),
    re.compile(r"[\"']brain\.([A-Za-z0-9_]+)[\"']"),
]


def is_stub(path):
    try:
        size = os.path.getsize(path)
        text = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return None
    low = text.lower()
    marks = []
    if size < 800:
        marks.append("tiny")
    if "notimplemented" in low:
        marks.append("NotImplemented")
    if "todo" in low or "fixme" in low:
        marks.append("TODO")
    if "placeholder" in low or "stub" in low[:400] or "coming soon" in low:
        marks.append("placeholder")
    if not marks:
        return None
    return {"size": size, "marks": marks}


def collect_refs():
    refs = {}
    files = []
    for base in (BRAIN, TESTS, SCRIPTS):
        if not os.path.isdir(base):
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for fn in filenames:
                if fn.endswith(".py"):
                    files.append(os.path.join(dirpath, fn))
    for path in files:
        try:
            text = open(path, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        mod_self = os.path.splitext(os.path.basename(path))[0]
        for rx in IMPORT_PATTERNS:
            for m in rx.finditer(text):
                names = m.group(1) or ""
                for name in re.split(r"[,\s]+", names):
                    name = name.strip()
                    if not name or name == "*":
                        continue
                    if name == mod_self:
                        continue
                    refs[name] = refs.get(name, 0) + 1
    return refs, len(files)


def main():
    apply = "--apply" in sys.argv
    t0 = time.time()
    stubs = {}
    total = 0
    for name in sorted(os.listdir(BRAIN)):
        if not name.endswith(".py"):
            continue
        total += 1
        info = is_stub(os.path.join(BRAIN, name))
        if info:
            stubs[name[:-3]] = info
    print("brain modules: %d | stubs: %d (%.1fs)" % (total, len(stubs), time.time() - t0),
          flush=True)
    refs, nfiles = collect_refs()
    print("refs collected from %d files (%.1fs)" % (nfiles, time.time() - t0), flush=True)

    unused, used = [], []
    for mod, info in sorted(stubs.items()):
        hits = refs.get(mod, 0)
        rec = {"module": mod, "file": mod + ".py", **info, "refs": hits}
        (used if hits else unused).append(rec)

    report = {"generated": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
              "brain_modules": total, "stubs": len(stubs),
              "unused": unused, "used": used,
              "seconds": round(time.time() - t0, 1)}
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)

    lines = ["# STUB TRIAGE — %s" % report["generated"], "",
             "| metric | value |", "|---|---|",
             "| brain modules | %d |" % total,
             "| stub/basic modules | %d |" % len(stubs),
             "| **unused stubs (quarantine candidates)** | **%d** |" % len(unused),
             "| used stubs (keep/fix) | %d |" % len(used), ""]
    lines.append("## Unused stubs — quarantine candidates")
    lines.append("")
    lines.append("| module | size | marks |")
    lines.append("|---|---|---|")
    for r in unused[:200]:
        lines.append("| %s | %d | %s |" % (r["module"], r["size"], ",".join(r["marks"])))
    if len(unused) > 200:
        lines.append("| … +%d more | | |" % (len(unused) - 200))
    lines.append("")
    lines.append("## Used stubs (keep, fix later)")
    lines.append("")
    lines.append("| module | refs | marks |")
    lines.append("|---|---|---|")
    for r in sorted(used, key=lambda x: -x["refs"])[:100]:
        lines.append("| %s | %d | %s |" % (r["module"], r["refs"], ",".join(r["marks"])))
    with open(OUT_MD, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print("unused=%d used=%d -> %s" % (len(unused), len(used), OUT_MD), flush=True)

    if apply and unused:
        os.makedirs(QDIR, exist_ok=True)
        moved = []
        for r in unused:
            src = os.path.join(BRAIN, r["file"])
            dst = os.path.join(QDIR, r["file"])
            try:
                shutil.move(src, dst)
                moved.append(r["file"])
            except OSError:
                pass
        with open(os.path.join(QDIR, "MANIFEST.json"), "w", encoding="utf-8") as fh:
            json.dump({"date": time.strftime("%Y-%m-%d"),
                       "moved": moved, "count": len(moved)}, fh, indent=1)
        print("quarantined:", len(moved), "->", QDIR)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
