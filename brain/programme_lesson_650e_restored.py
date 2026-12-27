"""Restored 650e rows — canonical slugs that the batch really seeded.

The 650e manifest contains rows that the 650e canon block does not list (they were
seeded before the strict resolution pass rewrote the block).  They are real,
verified upstream repos with 650e metadata, so the programme must keep exposing
them instead of silently filtering them out of `empire_repos.specs()`.

Nothing here is new: every slug below was already in
`brain/data/empire_specs.json` with `list_id: "650e"`.
"""
from __future__ import annotations

LIST_ID = "650e"

RESTORED_SLUGS: tuple[str, ...] = (
    "AI-Engineer-Foundation/agent-protocol",
    "homanp/superagent",
    "farizrahman4u/loopgpt",
    "Lightning-AI/lightning-bolts",
    "aws-samples/bedrock-claude-chat",
)

__all__ = ["RESTORED_SLUGS", "LIST_ID"]
