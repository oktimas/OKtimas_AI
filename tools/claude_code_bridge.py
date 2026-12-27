"""claude-code (anthropics/claude-code) bridge — Wave-6A Repo #5.

House-pattern: agentic REPL loop concepts (context priming, tool-use cycle,
plan-mode) as local module. Clean-room, inspired by Anthropic's CLI agent.
Offline-safe.
"""
from __future__ import annotations


TOOLS = ["Read", "Write", "Edit", "Bash", "Glob", "Grep", "Task", "TodoWrite"]


def prime_context(task: str, files: list = None) -> str:
    """claude-code style: prime the model with minimal high-signal context."""
    heads = files or []
    lines = ["== PRIMED CONTEXT ==",
             "Task: " + task,
             "Files in play: " + (", ".join(heads) if heads else "(auto-discover)"),
             "Tools available: " + ", ".join(TOOLS),
             "Mode: plan-first, approve-before-write"]
    return "\n".join(lines)


def tool_loop(task: str, max_steps: int = 6) -> str:
    """Simulate the think→act→observe cycle with budgets (no real writes)."""
    plan = ["Glob: find entry files", "Grep: locate symbols",
            "Read: load context", "Edit: minimal change",
            "Bash: run tests", "Report: summarize diff"]
    out = ["⚡ claude-code-bridge: %s (budget %d steps)" % (task, max_steps)]
    for i, s in enumerate(plan[:max_steps], 1):
        out.append("  step %d: %s" % (i, s))
    return "\n".join(out)


if __name__ == "__main__":
    import sys
    print(tool_loop(" ".join(sys.argv[1:]) or "add dark mode toggle"))
