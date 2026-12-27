"""python-chess — chess rules engine, native OKTIMAS integration (repo #117).

Upstream: https://github.com/niklasf/python-chess
License: **MIT** (verified via GitHub API 2026-12-10). Installed package
``chess==2.0.0`` is wrapped in OKTIMAS-native offline ops; no source vendored.

Ops (offline, real rules engine)
    fen_summary(fen)      validate a FEN + legal moves / check / piece counts
    parse_pgn(text)       standard PGN -> games with headers and result
    info()

Safety
    * Fully offline; pure-Python engine.
    * Input caps (2 MB PGN, 200 games); errors -> {"ok": False}.
"""

from __future__ import annotations

import io
import re
from typing import Any, Dict, List

REPO = "https://github.com/niklasf/python-chess"
PACKAGE = "chess"
PINNED_VERSION = "2.0.0"
LICENSE = "MIT"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MIT (2026-12-10)"
MAX_TEXT = 2_000_000
MAX_GAMES = 200

try:  # optional dependency
    import chess  # type: ignore
    import chess.pgn  # type: ignore

    AVAILABLE = True
    LOAD_ERROR = None
    try:
        from importlib import metadata as _md

        INSTALLED_VERSION = _md.version("chess")
    except Exception:
        INSTALLED_VERSION = getattr(chess, "__version__", "unknown")
except BaseException as exc:  # pragma: no cover
    chess = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""


def _text(value: Any, limit: int = 200) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def fen_summary(fen: str) -> Dict[str, Any]:
    """Validate a FEN and summarise the position (offline)."""
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"python-chess not installed ({LOAD_ERROR})"}
    text = _text(fen, 120)
    if not text:
        return {"ok": False, "error": "fen is required"}
    try:
        board = chess.Board(text)
    except Exception as exc:
        return {"ok": False, "error": f"invalid FEN: {exc}"}
    pieces: Dict[str, int] = {}
    for _, piece in board.piece_map().items():
        key = f"{'white' if piece.color else 'black'}_{piece.symbol().lower()}"
        pieces[key] = pieces.get(key, 0) + 1
    board_ok = board.is_valid()
    return {"ok": bool(board_ok), "valid": bool(board_ok),
            "turn": "white" if board.turn else "black",
            "legal_moves": board.legal_moves.count(),
            "is_check": bool(board.is_check()),
            "is_checkmate": bool(board.is_checkmate()),
            "is_stalemate": bool(board.is_stalemate()),
            "is_game_over": bool(board.is_game_over()),
            "fullmove": board.fullmove_number,
            "pieces": pieces,
            "fen": board.fen()}


def parse_pgn(payload: str) -> Dict[str, Any]:
    """Parse PGN text into compact game summaries (offline)."""
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"python-chess not installed ({LOAD_ERROR})"}
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    if len(payload) > MAX_TEXT:
        return {"ok": False, "error": f"payload too large (> {MAX_TEXT} bytes)"}
    games: List[Dict[str, Any]] = []
    stream = io.StringIO(payload)
    while len(games) < MAX_GAMES:
        try:
            game = chess.pgn.read_game(stream)
        except Exception as exc:
            if not games:
                return {"ok": False, "error": f"invalid PGN: {exc}"}
            break
        if game is None:
            break
        headers = {_text(k, 40): _text(v, 200) for k, v in game.headers.items()}
        moves = 0
        try:
            moves = len(list(game.mainline_moves()))
        except Exception:
            moves = 0
        games.append({
            "white": headers.get("White", ""),
            "black": headers.get("Black", ""),
            "result": headers.get("Result", "*"),
            "event": headers.get("Event", ""),
            "date": headers.get("Date", ""),
            "eco": headers.get("ECO", ""),
            "moves": moves,
        })
    if not games:
        return {"ok": False, "error": "no games found in PGN"}
    return {"ok": True, "count": len(games), "games": games}


def info() -> Dict[str, Any]:
    return {
        "number": 117,
        "name": "python-chess",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "offline": True,
        "ops": ["fen_summary", "parse_pgn", "info"],
        "native_tools": ["chess_fen", "chess_pgn", "chess_info"],
        "note": "real chess rules via the installed MIT package",
    }


def tool_fen(fen: str) -> Dict[str, Any]:
    return fen_summary(fen)


def tool_pgn(payload: str) -> Dict[str, Any]:
    return parse_pgn(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE",
           "INSTALLED_VERSION", "fen_summary", "parse_pgn", "info",
           "tool_fen", "tool_pgn", "tool_info"]
