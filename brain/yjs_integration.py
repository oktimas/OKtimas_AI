


def is_yjs_available() -> bool:
    """Return True when the underlying package is importable."""
    return bool(globals().get("_YJS_AVAILABLE", False))


def yjs_get_info() -> dict:
    """Return yjs integration info for discovery/registry."""
    return {
        "name": "Yjs",
        "url": "https://github.com/yjs/yjs",
        "available": is_yjs_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("yjs_") and callable(globals()[n])
        ),
    }
