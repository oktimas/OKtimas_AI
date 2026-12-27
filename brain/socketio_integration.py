


def is_socketio_available() -> bool:
    """Return True when the underlying package is importable."""
    return bool(globals().get("_SOCKETIO_AVAILABLE", False))


def socketio_get_info() -> dict:
    """Return socketio integration info for discovery/registry."""
    return {
        "name": "Socketio",
        "url": "https://github.com/miguelgrinberg/python-socketio",
        "available": is_socketio_available(),
        "functions": sorted(
            n for n in globals() if n.startswith("socketio_") and callable(globals()[n])
        ),
    }
