"""OKTIMAS security package."""

try:  # source may still be an offline OneDrive placeholder
    from .hifz_mode import HifzMode
except (ImportError, OSError):  # pragma: no cover - optional module
    HifzMode = None

try:
    from .theft_guard import TheftGuard
except (ImportError, OSError):  # pragma: no cover - optional module
    TheftGuard = None
