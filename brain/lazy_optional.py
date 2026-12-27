"""Probe an optional third-party package on FIRST USE instead of at import.

Why this exists: importing a heavy optional dependency at module scope makes every
agent boot pay for it.  Measured on 2026-12-06 with ``-X importtime``: the HumanLayer
SDK alone pulled ~12 s of startup (it drags pandas/numpy/pyarrow/opentelemetry with
it), matplotlib ~2.4 s, prophet ~1.8 s, logfire ~1.2 s.  None of them are needed to
build the tool registry.

Usage in a bridge module::

    from brain.lazy_optional import OptionalModule

    _matplotlib = OptionalModule("matplotlib")

    def is_matplotlib_available() -> bool:
        return _matplotlib.available()          # imports on first call, then caches

    def _pyplot():
        return _matplotlib.get("pyplot")        # None when unavailable

The contract stays honest: ``available()`` always reflects reality *when asked*,
``error`` holds the import failure, and nothing is imported at boot.
"""
from __future__ import annotations

from typing import Any, Optional


class OptionalModule:
    """Lazily imported optional module with a cached availability probe."""

    __slots__ = ("name", "attr", "_state", "_obj", "error")

    def __init__(self, module_name: str, attr: Optional[str] = None) -> None:
        self.name = str(module_name)
        self.attr = attr
        self._state: Optional[bool] = None
        self._obj: Any = None
        self.error = ""

    # -- probing -------------------------------------------------------- #
    def _probe(self) -> bool:
        if self._state is not None:
            return self._state
        try:
            import importlib
            module = importlib.import_module(self.name)
            self._obj = getattr(module, self.attr) if self.attr else module
            self._state = True
        except BaseException as exc:  # noqa: BLE001 - any failure means "unavailable"
            self._obj = None
            self._state = False
            self.error = "%s: %s" % (type(exc).__name__, exc)
        return bool(self._state)

    # -- public API ----------------------------------------------------- #
    def available(self) -> bool:
        """True when the package imports (probes once, then caches)."""
        return self._probe()

    def get(self, sub: Optional[str] = None) -> Any:
        """The module (or its bound attribute), or None when unavailable."""
        if not self._probe():
            return None
        if sub:
            try:
                return getattr(self._obj, sub)
            except Exception as exc:  # noqa: BLE001
                self.error = "%s: %s" % (type(exc).__name__, exc)
                return None
        return self._obj

    def probed(self) -> bool:
        """True when a probe already ran (useful for boot-time logging)."""
        return self._state is not None

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        state = {None: "deferred", True: "available", False: "missing"}[self._state]
        return "<OptionalModule %s (%s)>" % (self.name, state)


__all__ = ["OptionalModule"]