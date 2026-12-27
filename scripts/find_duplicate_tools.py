"""Find duplicate tool-name definitions across the whole project.

Why: `scripts/tool_census.py` reports 22 tools with BAD_SIGNATURE, but
`brain/tool_registry.TOOLS` shows those very tools with perfectly matching
params. That only happens when the same tool name is registered by more than one
module: the census ends up pairing one module's schema with another module's
function, and the agent silently calls the wrong code.

This scan lists every `"name": {"desc"...}` style tool definition per file and
reports names defined in more than one file.

Run: python scripts/find_duplicate_tools.py [--json out.json]
"""
from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# a tool definition looks like  "name": {  followed by "desc"/"params"/"func"
DEF = re.compile(r'^\s{0,8}"([a-z][a-z0-9_]{2,60})"\s*:\s*\{', re.M)
KEY_HINT = re.compile(r'"(desc|params|func)"\s*:')


def scan(path: Path) -> list[str]:
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return []
    names = []
    for m in DEF.finditer(text):
        window = text[m.end():m.end() + 400]
        if KEY_HINT.search(window):
            names.append(m.group(1))
    return names


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=str(ROOT / "repo_sync" / "state" / "duplicate_tools.json"))
    args = ap.parse_args()

    by_name: dict[str, list[str]] = defaultdict(list)
    files = 0
    for base in ("brain", "tools"):
        for p in (ROOT / base).rglob("*.py"):
            files += 1
            for name in scan(p):
                by_name[name].append(str(p.relative_to(ROOT)))

    dups = {k: v for k, v in by_name.items() if len(set(v)) > 1}
    print(f"files scanned      : {files}")
    print(f"distinct tool names: {len(by_name)}")
    print(f"duplicated names   : {len(dups)}")
    for name, paths in sorted(dups.items(), key=lambda kv: -len(set(kv[1])))[:25]:
        uniq = sorted(set(paths))
        print(f"  {name:38s} {len(uniq)}x  {', '.join(uniq[:3])}")
    Path(args.json).write_text(json.dumps(
        {k: sorted(set(v)) for k, v in dups.items()}, indent=1, sort_keys=True), encoding="utf-8")
    print(f"\nwrote {Path(args.json).relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
