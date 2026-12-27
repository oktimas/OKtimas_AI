"""Native offline ops for Hassan's seventh list (168 agent/SDK rows).

Two new domains (browser-automation, computer-use) wired to the shared engines;
no engine code is added here.
"""
from __future__ import annotations

from brain import empire_engines as _engines
from brain.empire_domains_lesson_168 import (
    OP_DETAIL,
    OP_ENGINE,
    OP_PARAMS,
    OP_TITLE,
)

OPS = _engines.build_ops(OP_ENGINE, OP_TITLE, OP_DETAIL, OP_PARAMS)
globals().update(OPS)


def op_count() -> int:
    return len(OPS)


__all__ = sorted(OPS) + ["op_count"]
