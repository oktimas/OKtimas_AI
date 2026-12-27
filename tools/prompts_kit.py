"""Prompts & system-prompts kit — awesome-chatgpt-prompts / prompt-eng-guide /
x1xhlol system-prompts patterns (Wave prompt cluster).

Offline-safe reference + prompt-builder helpers.
"""
from __future__ import annotations

TECHNIQUES = {
    "zero-shot": "direct instruction, no examples — fast, good for simple tasks",
    "few-shot": "2-5 input→output examples — best for format control",
    "chain-of-thought": "'think step by step' — math/logic boost",
    "role-priming": "'You are a senior X' — domain tone boost",
    "self-consistency": "sample N answers, majority vote",
    "react": "Reason + Act loop with tool calls",
    "output-schema": "force JSON/schema output for parsing",
}


def techniques() -> str:
    return "⚡ Prompt techniques:\n" + "\n".join(
        "  • %-18s %s" % (k, v) for k, v in TECHNIQUES.items())


def build_prompt(role: str, task: str, style: str = "zero-shot",
                 examples: list = None) -> str:
    parts = ["You are %s." % role, "", "Task: %s" % task]
    if style == "few-shot" and examples:
        parts += ["", "Examples:"] + ["Input: %s\nOutput: %s" % (i, o)
                                      for i, o in examples]
    if style == "chain-of-thought":
        parts += ["", "Think step by step before answering."]
    if style == "output-schema":
        parts += ["", 'Respond ONLY with JSON: {"answer": "..."}']
    return "\n".join(parts)


if __name__ == "__main__":
    print(techniques())
    print()
    print(build_prompt("a senior Python engineer",
                       "review this function for bugs", "chain-of-thought"))
