# -*- coding: utf-8 -*-
"""OKtimas Study Kit — auto-healed module (batch consolidation).

Registered slugs: ['architecture-decision-record', 'awesome-code-review', 'awesome-interview-questions', 'awesome-low-level-design', 'awesome-sindresorhus', 'awesome-system-design-resources', 'build-your-own-radar', 'build-your-own-x', 'clean-code-javascript', 'clean-code-python', 'code-with-engineering-playbook', 'danger', 'data-science-interviews', 'eng-practices', 'interactive-coding-challenges', 'interviews-kdn251', 'leetcode-patterns', 'machine-learning-interview', 'neetcode-leetcode', 'pmd', 'pr-agent', 'pre-commit', 'professional-programming', 'reviewdog', 'semgrep', 'super-linter', 'system-design-karanpratapsingh']

Never raises — silent-failure, capability-probed design (Python 3.15)."""
from __future__ import annotations

import importlib.util, json, sys, os, datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

SLUGS = ['architecture-decision-record', 'awesome-code-review', 'awesome-interview-questions', 'awesome-low-level-design', 'awesome-sindresorhus', 'awesome-system-design-resources', 'build-your-own-radar', 'build-your-own-x', 'clean-code-javascript', 'clean-code-python', 'code-with-engineering-playbook', 'danger', 'data-science-interviews', 'eng-practices', 'interactive-coding-challenges', 'interviews-kdn251', 'leetcode-patterns', 'machine-learning-interview', 'neetcode-leetcode', 'pmd', 'pr-agent', 'pre-commit', 'professional-programming', 'reviewdog', 'semgrep', 'super-linter', 'system-design-karanpratapsingh']

def _avail(mod: str) -> bool:
    try:
        return importlib.util.find_spec(mod) is not None
    except Exception:
        return False

HEAVY_DEFER = []

def kit_status() -> dict:
    return {
        "kit": "Study Kit",
        "slugs": sorted(SLUGS),
        "heavy_defer": list(HEAVY_DEFER),
        "generated": "batch-heal",
    }

def run_capability_probe() -> dict:
    """Safe probe: report which optional deps exist; never executes repo code."""
    out = {"kit": "Study Kit", "ok": True, "deps": {}}
    for dep in ['faker', 'sympy']:
        out["deps"][dep] = _avail(dep)
    out["ts"] = datetime.datetime.utcnow().isoformat() + "Z"
    return out

if __name__ == "__main__":
    print(json.dumps(kit_status(), indent=1))
