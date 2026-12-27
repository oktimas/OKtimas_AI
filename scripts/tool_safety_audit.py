#!/usr/bin/env python
"""Tool safety audit — which side-effect tools carry an approval gate?

Read-only measurement over `brain.tool_registry.TOOLS` (no calls made, no
network). It looks for tools whose NAME implies a side effect (send, pay,
delete, exec, write, publish, deploy, install …) and checks whether the tool
declares an approval-ish parameter (approved / confirm / allow / dry_run) or
mentions approval in its description.

A missing gate in this report is NOT proof a tool is unsafe (a tool may call
super_guard or its own gate internally); it is a **review queue** of the
highest-risk surface. Every hit should be looked at before the agent gets
broad autonomy.

Outputs docs/TOOL_SAFETY_AUDIT.md + .json
Usage: python scripts/tool_safety_audit.py
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

OUT_MD = ROOT / "docs" / "TOOL_SAFETY_AUDIT.md"
OUT_JSON = ROOT / "docs" / "TOOL_SAFETY_AUDIT.json"

#: side-effect verb → risk bucket
RISK_RULES = [
    ("money", r"pay|purchase|checkout|refund|transfer|withdraw|deposit|order|buy|sell|trade|invoice|payout|charge"),
    ("destructive", r"delete|remove|purge|wipe|destroy|drop_|truncate|kill|terminate|reset|format|erase|unlink"),
    ("send", r"send|post|tweet|publish|email|mail|notify|broadcast|sms|message"),
    ("exec", r"exec|shell|cmd|command|terminal|subprocess|run_|script|deploy|install|uninstall"),
    ("write", r"write|save|create|update|edit|modify|insert|append|patch|upload|set_"),
    ("system", r"registry|regedit|shutdown|reboot|service|firewall|user_|account|permission|sudo|admin|credential|secret|key_|token"),
]
APPROVAL_PARAM = re.compile(r"^(approved|approve|confirm|confirm_|allow|dry_run|force|i_understand|yes)$", re.I)
APPROVAL_TEXT = re.compile(
    r"\b(approv\w*|confirm\w*|consent\w*|tier[ _-]?[23]|dry[- ]run|explicit|"
    r"write gate|read[- ]only|gate[sd]?|opt[- ]in|requires? .*allow|blocked)\b",
    re.I)


def main() -> int:
    from brain import tool_registry as tr

    tools = tr.TOOLS
    buckets: dict[str, list[dict]] = {b: [] for b, _ in RISK_RULES}
    gated_total = ungated_total = 0

    for name, spec in tools.items():
        low = name.lower()
        matched = [b for b, pat in RISK_RULES if re.search(pat, low)]
        if not matched:
            continue
        params = list(spec.get("params") or [])
        desc = str(spec.get("desc", ""))
        has_param = any(APPROVAL_PARAM.match(str(p)) for p in params)
        has_text = bool(APPROVAL_TEXT.search(desc))
        gated = has_param or has_text
        if gated:
            gated_total += 1
        else:
            ungated_total += 1
        for b in matched:
            buckets[b].append({
                "name": name, "gated": gated, "param_gate": has_param,
                "text_gate": has_text, "params": params[:8],
                "desc": desc[:140],
            })

    summary = {
        "tools_total": len(tools),
        "side_effect_named": len({t["name"] for b in buckets.values() for t in b}),
        "gated": gated_total,
        "ungated": ungated_total,
        "by_bucket": {b: len(v) for b, v in buckets.items()},
        "ungated_by_bucket": {b: sum(1 for t in v if not t["gated"]) for b, v in buckets.items()},
    }
    OUT_JSON.write_text(json.dumps({"summary": summary,
                                    "buckets": {b: v[:400] for b, v in buckets.items()}},
                                   indent=1), encoding="utf-8")

    lines = [
        "# Tool safety audit — side-effect tools and their gates",
        "",
        "_read-only measurement over brain.tool_registry.TOOLS; nothing was called_",
        "",
        "## Summary",
        "",
        "| metric | value |",
        "|---|---|",
        f"| tools total | {summary['tools_total']:,} |",
        f"| side-effect-named tools | {summary['side_effect_named']:,} |",
        f"| … with an approval-ish param OR approval text | **{gated_total}** |",
        f"| … **without any visible gate (review queue)** | **{ungated_total}** |",
        "",
        "## By risk bucket",
        "",
        "| bucket | tools | ungated (review) |",
        "|---|---|---|",
    ]
    for b, _ in RISK_RULES:
        lines.append(f"| {b} | {len(buckets[b])} | {summary['ungated_by_bucket'][b]} |")

    lines += ["", "## Ungated review queue (money + destructive first)", ""]
    for b in ("money", "destructive"):
        rows = [t for t in buckets[b] if not t["gated"]]
        if not rows:
            continue
        lines += [f"### {b} — {len(rows)} tool(s)", "",
                  "| tool | params | desc |", "|---|---|---|"]
        for t in sorted(rows, key=lambda x: x["name"])[:40]:
            lines.append(f"| `{t['name']}` | {', '.join(t['params'][:5]) or '—'} | "
                         f"{t['desc'][:80]} |")
        lines.append("")

    # also show a few gated examples so the report is balanced
    for b in ("send", "exec", "write"):
        rows = [t for t in buckets[b] if t["gated"]]
        if rows:
            lines.append(f"### {b} — gated examples ({len(rows)} total)")
            lines.append(", ".join(f"`{t['name']}`" for t in rows[:12]))
            lines.append("")

    lines += [
        "## How to read this",
        "",
        "- A tool may enforce safety internally (super_guard / its own gate); a missing",
        "  param does not prove it is unsafe. This list is a **review queue**, highest",
        "  risk first.",
        "- `brain/super_guard.py` currently defaults to **monitor** (log-only) mode;",
        "  enforce mode is opt-in via `OKTIMAS_SUPER_GUARD_MODE=enforce`.",
        "- Recommended next step: for every `money`/`destructive` ungated hit, confirm",
        "  the internal gate exists; if not, add the approval param before autonomy.",
    ]
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"TOOL_SAFETY_AUDIT.md  -> {OUT_MD}")
    print(f"TOOL_SAFETY_AUDIT.json-> {OUT_JSON}")
    for k, v in summary.items():
        print(f"  {k:26} {v}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
