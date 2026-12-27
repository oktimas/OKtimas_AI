


def is_automerge_available() -> bool:
    """Return True when the underlying package is importable."""
    return bool(globals().get("_AUTOMERGE_AVAILABLE", False))


def automerge_get_info() -> dict:
    """Return automerge integration info for discovery/registry."""
    return {
        "name": "Automerge",
        "url": "https://github.com/automerge/automerge",
        "available": is_automerge_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("automerge_") and callable(globals()[n])
        ),
    }
