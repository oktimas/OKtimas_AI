"""Final doc sync for the root-archive turn (ASCII only, byte exact)."""

EDITS = [
    ("AGENTS.md",
     "`import brain` ~0.06s (package init lazy) | poora suite **6847 tests \u2014 0 failures,\n  0 errors, 0 skipped**",
     "`import brain` ~0.06s (package init lazy) | poora suite **6900+ tests \u2014 0 failures,\n  0 errors, 0 skipped**"),
    ("AGENTS.md",
     "audit: `docs/OKTIMAS_AUDIT_2026-11-28.md`, env fix: `docs/LANGCHAIN_ENV_FIX_2026-12-05.md`",
     "audit: `docs/OKTIMAS_AUDIT_2026-11-28.md`, env fix: `docs/LANGCHAIN_ENV_FIX_2026-12-05.md`\n"
     "- **Root scripts archive:** 39 unreferenced one-off root scripts -> "
     "`_archive/root_scripts_2026-12-05/` (sha256 manifest);\n"
     "  restore: `python scripts/restore_root_scripts.py --restore-all`; root .py 102 -> 67"),
    ("docs/OKTIMAS_AUDIT_2026-11-28.md",
     "**DONE** \u2014 `Ran 6847 tests, failures=0 errors=0 skipped=0` (2026-12-05).",
     "**DONE** \u2014 `Ran 6923 tests, failures=0 errors=0 skipped=0` (2026-12-05, "
     "run log: `D:\\oktimas_scratch\\fails_archive.txt`)."),
    ("docs/LANGCHAIN_ENV_FIX_2026-12-05.md",
     "Ran 6847 tests in 415.1s\n    failures=0 errors=0 skipped=0",
     "Ran 6847 tests in 415.1s / 6923 tests in 429.6s\n    failures=0 errors=0 skipped=0"),
    ("memory-bank/OKTIMAS_MASTER_BLUEPRINT.md",
     "- **Saboot:** poori suite `6847 tests \u2014 0 failures, 0 errors, 0 skipped`",
     "- **Saboot:** poori suite `6923 tests \u2014 0 failures, 0 errors, 0 skipped`"),
]

for path, old, new in EDITS:
    data = open(path, "rb").read().decode("utf-8")
    count = data.count(old)
    if count != 1:
        print(f"SKIP {path}: pattern count={count}")
        continue
    open(path, "wb").write(data.replace(old, new).encode("utf-8"))
    print("updated", path)
