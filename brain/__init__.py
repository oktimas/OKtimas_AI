
import os
import sys


# --- silent-failure logging (auto-added) ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.silent")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _sf_log(file, lineno, exc):
    _sf_logger.warning("silent failure at %s:%s %s: %s", file, lineno, type(exc).__name__, exc)


if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception as _e:
        _sf_log(__file__, 0, _e)
if hasattr(sys.stderr, "reconfigure"):
    try:
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception as _e:
        _sf_log(__file__, 0, _e)

# Brain Module Initializer
#
# 2026-11-28: ye imports pehle EAGER thay — `import brain` 5.1s le raha tha
# (ai_engine -> providers, speech_engine -> TTS/STT models). Poore repo me in
# re-exports ka `from brain import X` istemal zero hai, is liye ab PEP 562
# lazy `__getattr__` se same API milti hai magar cost sirf pehli need par.
_LAZY_ATTRS = {
    "AIEngine": ("brain.ai_engine", "AIEngine"),
    "MemorySystem": ("brain.memory", "MemorySystem"),
    "repo_score": ("brain.feature_decision", "repo_score"),
    "repo_compare": ("brain.feature_decision", "repo_compare"),
    "handle_repo_command": ("brain.feature_decision", "handle_repo_command"),
    "_normalize_task": ("brain.feature_decision", "_normalize_task"),
    "stt": ("brain.speech_engine", "stt"),
    "tts": ("brain.speech_engine", "tts"),
    "diarize": ("brain.speech_engine", "diarize"),
    "SpeechEngine": ("brain.speech_engine", "SpeechEngine"),
}


def __getattr__(name):
    """`from brain import AIEngine` — pehli access par import, phir cache."""
    target = _LAZY_ATTRS.get(name)
    if target is None:
        raise AttributeError(f"module 'brain' has no attribute {name!r}")
    import importlib

    module_name, attr = target
    value = getattr(importlib.import_module(module_name), attr)
    globals()[name] = value
    return value


def __dir__():
    return sorted(set(globals()) | set(_LAZY_ATTRS))


# --- Empire adapter factory (Stage 2, 2026-12-19/20) ------------------------
# Thousands of generated `brain/empire_<ident>_integration.py` files were one
# template + one SPEC dict each.  The factory synthesizes the same module
# contract on import from the manifest and sits at the FRONT of sys.meta_path,
# so regenerated template files are shadowed by one code path.  A custom
# (non-template) adapter file is never shadowed — the finder falls through to
# the normal PathFinder for it.
try:
    import importlib as _importlib
    _importlib.import_module("brain.empire_factory").install()
except Exception:  # never let an optional optimization break `import brain`
    pass


