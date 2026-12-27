"""Print the exact shape of empire_repos.route_task() so tests match reality."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import empire_repos as er  # noqa: E402


def main() -> int:
    rt = er.route_task("serve a quantized llama model behind a gateway", k=5)
    print("type:", type(rt).__name__)
    if isinstance(rt, dict):
        for k, v in rt.items():
            head = json.dumps(v, default=str)[:300] if not callable(v) else "<callable>"
            print(f"  {k}: {head}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
