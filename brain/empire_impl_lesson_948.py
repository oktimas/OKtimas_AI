"""Native offline engines for Hassan's fifth list (948 rows).

Every op declared in `brain/empire_domains_lesson_948.py` resolves to a module
level callable generated here.  The five engines now live in the shared module
`brain/empire_engines.py` (extracted 2026-12-10 so the sixth list can reuse them
without copying code); behaviour and result shapes are unchanged.

    plan    staged, executable plan with effort estimate + readiness notes
    budget  transparent numeric estimate; the formula is printed in the result
    check   validates structured input (JSON / lines) and reports real issues
    matrix  capability/format matrix for planning, with support notes
    schema  field map (name, type, required, notes) for point/tag/doc models

Nothing here pretends to run an upstream program.  It is deterministic planning,
validation and estimation over the public contract of each repo — the same
native-offline tier used by the earlier batches.
"""
from __future__ import annotations

from typing import Any, Dict

from brain import empire_engines as _engines
from brain.empire_domains_lesson_948 import (
    OP_DETAIL,
    OP_ENGINE,
    OP_PARAMS,
    OP_TITLE,
)


def _dispatch(op: str, kw: Dict[str, Any]) -> Dict[str, Any]:
    return _engines.dispatch(
        OP_ENGINE.get(op, "plan"), op, OP_TITLE.get(op, op),
        OP_DETAIL.get(op, []), OP_PARAMS.get(op, []), kw,
    )


def _make(op: str):
    def generated(**kwargs: Any) -> Dict[str, Any]:
        return _dispatch(op, kwargs)

    generated.__name__ = op
    generated.__doc__ = "%s — %s" % (OP_TITLE.get(op, op), OP_ENGINE.get(op, "plan"))
    return generated


# expose one module-level callable per declared op (OP_IMPL points here)
for _op in OP_TITLE:
    globals()[_op] = _make(_op)

del _op


def op_count() -> int:
    return len(OP_TITLE)


__all__ = sorted(OP_TITLE) + ["op_count"]
