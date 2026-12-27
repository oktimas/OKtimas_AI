"""Native offline ops for Hassan's sixth list (650 docs/SDK rows).

The five engines live in `brain/empire_engines.py`; this module only wires the
four new domains declared in `brain/empire_domains_lesson_650b.py` to them, so
the batch adds no engine code at all.
"""
from __future__ import annotations

from brain import empire_engines as _engines
from brain.empire_domains_lesson_650b import (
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
