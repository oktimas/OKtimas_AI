"""cline (cline/cline) bridge — Wave-6A Repo #4.

House-pattern: cline's core loop (plan → approve → execute → observe) as a
local step-runner with deny-list safety. Apache-2.0 inspired, clean-room.
Offline-safe: planning/tool-routing works without network.
"""
from __future__ import annotations

import os
import re

DENY = re.compile(
    r"(format\s+[cC]:|system32|rm\s+-rf|reg\s+add|del\s+/[sS]|mkfs|diskpart)",
    re.I)


def plan_steps(goal: str) -> list:
    """Break a coding goal into cline-style steps (pure heuristics)."""
    steps = ["read-relevant-files"]
    g = goal.lower()
    if any(w in g for w in ("fix", "bug", "error", "crash")):
        steps.append("locate-root-cause")
        steps.append("apply-minimal-fix")
        steps.append("run-tests")
    elif any(w in g for w in ("add", "feature", "implement", "create")):
        steps.append("design-touchpoints")
        steps.append("write-code")
        steps.append("write-test")
    elif any(w in g for w in ("refactor", "clean", "rename")):
        steps.append("map-dependencies")
        steps.append("safe-rename")
        steps.append("verify-imports")
    else:
        steps.append("analyze")
        steps.append("report")
    return steps


def execute_step(step: str, context: str = "") -> str:
    """Simulate approval-gated execution (never runs dangerous commands)."""
    if DENY.search(context):
        return "⛔ DENIED — dangerous command blocked (cline-style guard)"
    return "✅ step '%s' approved-plan (execution gated by OKTIMAS approval)" % step


def run(goal: str) -> str:
    steps = plan_steps(goal)
    lines = ["⚡ cline-bridge plan for: " + goal]
    for i, s in enumerate(steps, 1):
        lines.append("  %d. %s" % (i, s))
    lines.append("(each step requires approval before real execution — safety)")
    return "\n".join(lines)


if __name__ == "__main__":
    import sys
    print(run(" ".join(sys.argv[1:]) or "fix the login bug"))
