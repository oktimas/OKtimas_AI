"""Stockfish — UCI engine protocol (600-list #115).

Upstream: https://github.com/official-stockfish/Stockfish
License: **GPL-3.0** (engine). No engine binary is bundled and no Stockfish source
is copied; this module independently implements the **UCI protocol** (public spec)
so OKTIMAS can drive any UCI engine it is given.

Ops (offline, deterministic)
    position_command(fen, moves)   build a `position ...` command
    go_command(depth, movetime)    build a `go ...` command
    parse_info(lines)              parse `info depth ... score cp ... pv ...`
    bestmove(line)                 parse `bestmove e2e4 ponder ...`
    info()
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

REPO = "https://github.com/official-stockfish/Stockfish"
LICENSE = "GPL-3.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == GPL-3.0 (2026-12-10); no engine bundled"
MAX_LINES = 5_000
MOVE_RE = re.compile(r"^[a-h][1-8][a-h][1-8][qrbn]?$")


def _text(value: Any, limit: int = 2000) -> str:
    s = "" if value is None else str(value)
    return s.strip()[:limit]


def position_command(fen: str = "", moves: Any = None) -> Dict[str, Any]:
    """Build a UCI `position` command (offline)."""
    parts = ["position"]
    fen_text = _text(fen, 120)
    if fen_text:
        if fen_text.lower() == "startpos":
            parts.append("startpos")
        else:
            if fen_text.count(" ") < 5:
                return {"ok": False, "error": "fen must have at least 6 fields"}
            parts += ["fen", fen_text]
    else:
        parts.append("startpos")
    if moves:
        if not isinstance(moves, (list, tuple)):
            return {"ok": False, "error": "moves must be a list"}
        clean: List[str] = []
        for move in moves[:400]:
            token = _text(move, 8)
            if token.lower() == "null":
                clean.append("0000")
                continue
            if not MOVE_RE.match(token):
                return {"ok": False, "error": f"invalid move: {token}"}
            clean.append(token)
        parts += ["moves"] + clean
    return {"ok": True, "command": " ".join(parts), "moves": len(clean) if moves else 0}


def go_command(depth: Any = 0, movetime_ms: Any = 0) -> Dict[str, Any]:
    """Build a UCI `go` command (offline)."""
    try:
        d = int(depth or 0)
        mt = int(movetime_ms or 0)
    except Exception:
        return {"ok": False, "error": "depth/movetime must be integers"}
    if d < 0 or mt < 0:
        return {"ok": False, "error": "values must be non-negative"}
    if d > 300 or mt > 600_000:
        return {"ok": False, "error": "depth/movetime out of range"}
    if not d and not mt:
        return {"ok": True, "command": "go infinite"}
    parts = ["go"]
    if d:
        parts += ["depth", str(d)]
    if mt:
        parts += ["movetime", str(mt)]
    return {"ok": True, "command": " ".join(parts)}


def parse_info(lines: Any) -> Dict[str, Any]:
    """Parse UCI info lines into an engine-evaluation summary (offline)."""
    if isinstance(lines, str):
        rows = lines.split("\n")
    elif isinstance(lines, (list, tuple)):
        rows = [str(x) for x in lines]
    else:
        return {"ok": False, "error": "lines must be a string or list"}
    depth = 0
    score_cp = None
    mate = None
    pv: List[str] = []
    nodes = nps = 0
    for row in rows[:MAX_LINES]:
        text = row.strip()
        if not text.startswith("info"):
            continue
        tokens = text.split()
        idx = 1
        while idx < len(tokens):
            token = tokens[idx]
            if token == "depth" and idx + 1 < len(tokens):
                try:
                    depth = max(depth, int(tokens[idx + 1]))
                except ValueError:
                    pass
                idx += 2
            elif token == "score" and idx + 2 < len(tokens):
                kind, value = tokens[idx + 1], tokens[idx + 2]
                try:
                    if kind == "cp":
                        score_cp = int(value)
                    elif kind == "mate":
                        mate = int(value)
                except ValueError:
                    pass
                idx += 3
            elif token == "nodes" and idx + 1 < len(tokens):
                try:
                    nodes = int(tokens[idx + 1])
                except ValueError:
                    pass
                idx += 2
            elif token == "nps" and idx + 1 < len(tokens):
                try:
                    nps = int(tokens[idx + 1])
                except ValueError:
                    pass
                idx += 2
            elif token == "pv":
                pv = tokens[idx + 1: idx + 12]
                break
            else:
                idx += 1
    return {"ok": True, "depth": depth, "score_cp": score_cp, "mate": mate,
            "nodes": nodes, "nps": nps, "pv": pv}


def bestmove(line: str) -> Dict[str, Any]:
    """Parse a `bestmove` line (offline)."""
    text = _text(line, 200)
    if not text.startswith("bestmove"):
        return {"ok": False, "error": "line must start with bestmove"}
    tokens = text.split()
    if len(tokens) < 2:
        return {"ok": False, "error": "bestmove line has no move"}
    move = tokens[1]
    if move == "(none)":
        return {"ok": True, "move": None, "ponder": None, "none": True}
    if not MOVE_RE.match(move):
        return {"ok": False, "error": f"invalid move: {move}"}
    ponder = None
    if "ponder" in tokens:
        idx = tokens.index("ponder")
        if idx + 1 < len(tokens) and MOVE_RE.match(tokens[idx + 1]):
            ponder = tokens[idx + 1]
    return {"ok": True, "move": move, "ponder": ponder, "none": False}


def info() -> Dict[str, Any]:
    return {
        "number": 115,
        "name": "Stockfish (UCI)",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["position_command", "go_command", "parse_info", "bestmove", "info"],
        "native_tools": ["uci_position", "uci_go", "uci_info", "uci_bestmove"],
        "limits": {"max_moves": 400, "max_lines": MAX_LINES},
        "note": "independent UCI protocol implementation; no engine binary bundled",
    }


def tool_position(fen: str = "", moves: Any = None) -> Dict[str, Any]:
    return position_command(fen, moves)


def tool_go(depth: Any = 0, movetime_ms: Any = 0) -> Dict[str, Any]:
    return go_command(depth, movetime_ms)


def tool_parse(lines: Any) -> Dict[str, Any]:
    return parse_info(lines)


def tool_bestmove(line: str) -> Dict[str, Any]:
    return bestmove(line)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "position_command", "go_command", "parse_info",
           "bestmove", "info", "tool_position", "tool_go", "tool_parse",
           "tool_bestmove", "tool_info"]
