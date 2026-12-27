# -*- coding: utf-8 -*-
"""Tarot Notes — native skill + tool integration for OKTIMAS.

Upstream : https://github.com/daman-ovo-0404/tarot-skill
License  : MIT + NO CLAUDE License (MITNC-1.0, SPDX LicenseRef-MITNC-1.0),
           Copyright (c) 2026 tarot-skill contributors — full text kept at
           ``skills/tarot/LICENSE`` (must travel with every copy; Section 2
           excludes Anthropic PBC/Affiliates from any licence grant).
Artwork  : the 78 card illustrations are NOT covered by the code licence;
           ``skills/tarot/assets/deck-v0.1/ARTWORK.md`` allows displaying and
           distributing them as part of the Tarot Notes skill only.
Skill    : ``skills/tarot/SKILL.md`` (auto-discovered by brain.skill_hub).
Tests    : ``tests/test_tarot_integration.py``.

What OKTIMAS gets
-----------------
* The real Claude-Agent-Skill tree (SKILL.md, scripts, references, 78-card
  artwork deck, upstream tests) installed at ``skills/tarot/`` so the skill
  hub indexes and activates it like any other skill.
* A native Python bridge (this module) that loads the skill's own
  ``scripts/draw.py`` and ``scripts/self_draw.py`` and exposes them as the
  ``tarot`` registry tool:

  - ``draw``    : reproducible weighted/uniform draw (no replacement)
  - ``prepare`` : shuffle once, return a public commitment, wait for user picks
  - ``reveal``  : flip the user's chosen slots against the saved session
  - ``replay``  : verify any completed spread from its seed + commitment
  - ``spreads`` : the 6 spreads and their positions
  - ``cards``   : the 78-card engine keys
  - ``info``    : upstream / licence / paths

All computation is local.  No network call, no LLM call, no file writes
except the upstream session blob in the OS temp dir (deleted after reveal).
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
import threading
from pathlib import Path
from typing import Any, Dict, List, Tuple

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = "https://github.com/daman-ovo-0404/tarot-skill"
LICENSE = "MITNC-1.0 (MIT + NO CLAUDE) + separate artwork notice"
DEFAULT_SKILL_DIR = ROOT / "skills" / "tarot"

OPS = ("info", "draw", "prepare", "reveal", "replay", "spreads", "cards")

_LOCK = threading.Lock()
_CACHE: Dict[str, Any] = {}


# --------------------------------------------------------------------------
# skill loading
# --------------------------------------------------------------------------
def skill_dir() -> Path:
    return Path(os.environ.get("OKTIMAS_TAROT_DIR") or DEFAULT_SKILL_DIR)


def is_available() -> bool:
    d = skill_dir()
    return (d / "SKILL.md").is_file() and (d / "scripts" / "draw.py").is_file()


def _load_file(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, str(path))
    if spec is None or spec.loader is None:
        raise ImportError("cannot load %s" % path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _modules() -> Tuple[Any, Any]:
    """Load the skill's real draw.py + self_draw.py (cached per skill dir)."""
    d = str(skill_dir().resolve())
    with _LOCK:
        if _CACHE.get("dir") == d:
            return _CACHE["draw"], _CACHE["self_draw"]
        scripts = Path(d) / "scripts"
        if not (scripts / "draw.py").is_file():
            raise FileNotFoundError("tarot skill scripts not found at %s" % scripts)
        draw_mod = _load_file(scripts / "draw.py", "_oktimas_tarot_draw")
        # self_draw.py does `import draw`; bind our module object temporarily
        # so we never pollute sys.modules with a generic "draw" name.
        saved = sys.modules.get("draw")
        sys.modules["draw"] = draw_mod
        try:
            self_draw_mod = _load_file(scripts / "self_draw.py", "_oktimas_tarot_self_draw")
        finally:
            if saved is None:
                sys.modules.pop("draw", None)
            else:
                sys.modules["draw"] = saved
        _CACHE.update({"dir": d, "draw": draw_mod, "self_draw": self_draw_mod})
        return draw_mod, self_draw_mod


def _norm_seed(seed: Any):
    if seed is None or seed == "":
        return None
    if isinstance(seed, bool):
        raise ValueError("seed must be an integer")
    return int(seed)


def _norm_picks(picks: Any) -> List[int]:
    if isinstance(picks, (list, tuple)):
        return [int(x) for x in picks]
    text = str(picks or "").replace(",", " ").replace("/", " ").split()
    if not text:
        raise ValueError("picks are required (e.g. '17,3,52')")
    return [int(x) for x in text]


def _norm_mode(draw_mod, mode: Any):
    m = str(mode or "").strip().lower()
    if m in ("", "none", "default", "auto"):
        return None  # upstream legacy algorithm, omits "mode" like old records
    if m not in draw_mod.MODES:
        raise ValueError("unknown mode '%s' (allowed: %s)" % (mode, ", ".join(draw_mod.MODES)))
    return m


def _visual(result: Dict[str, Any], draw_mod, deck: str) -> Dict[str, Any]:
    if str(deck or "").strip().lower() == "visual":
        draw_mod.apply_deck(result, "visual")
    return result


# --------------------------------------------------------------------------
# public operations
# --------------------------------------------------------------------------
def spreads() -> Dict[str, Any]:
    draw_mod, _ = _modules()
    out: Dict[str, Any] = {}
    for key, (name, raw) in draw_mod.SPREADS.items():
        positions = [item.split(",")[0] for item in raw.split("|")]
        out[key] = {"name": name, "count": len(positions), "positions": positions}
    return out


def cards() -> List[str]:
    draw_mod, _ = _modules()
    return list(draw_mod.CARDS)


def draw(
    spread: str = "three",
    question: str = "",
    seed: Any = None,
    mode: str = "uniform",
    time_factor: str = "",
    deck: str = "visual",
) -> Dict[str, Any]:
    draw_mod, _ = _modules()
    spread = str(spread or "three")
    if spread not in draw_mod.SPREADS:
        raise ValueError("unknown spread '%s' (allowed: %s)" %
                         (spread, ", ".join(draw_mod.SPREADS)))
    tf = str(time_factor or "").strip().lower() or None
    if tf is not None and tf not in draw_mod.TIME:
        raise ValueError("unknown time_factor '%s'" % time_factor)
    norm_mode = _norm_mode(draw_mod, mode)
    result = draw_mod.draw_cards(
        spread, question or "", seed=_norm_seed(seed), time_factor=tf,
        mode=norm_mode,
    )
    return _visual(result, draw_mod, deck)


def prepare(spread: str = "three", time_factor: str = "") -> Dict[str, Any]:
    draw_mod, self_draw_mod = _modules()
    spread = str(spread or "three")
    if spread not in draw_mod.SPREADS:
        raise ValueError("unknown spread '%s'" % spread)
    tf = str(time_factor or "").strip().lower() or None
    if tf is not None and tf not in draw_mod.TIME:
        raise ValueError("unknown time_factor '%s'" % time_factor)
    return self_draw_mod.prepare(spread, tf)


def reveal(commitment: str, picks: Any, question: str = "", deck: str = "visual") -> Dict[str, Any]:
    draw_mod, self_draw_mod = _modules()
    commitment = str(commitment or "").strip()
    path = self_draw_mod.state_path(commitment)  # validates 64-hex commitment
    if not path.is_file():
        raise ValueError(
            "Session unavailable. Replay with the original seed or ask before a new shuffle."
        )
    state = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(state, dict) or set(state) != {"spread", "seed", "time_factor"}:
        raise ValueError("Invalid session data")
    result = self_draw_mod.reveal(
        **state, commitment=commitment, picks=_norm_picks(picks), question=question or ""
    )
    _visual(result, draw_mod, deck)
    try:
        path.unlink()
    except OSError:
        pass
    return result


def replay(
    spread: str,
    seed: Any,
    time_factor: str,
    commitment: str,
    picks: Any,
    question: str = "",
    deck: str = "visual",
) -> Dict[str, Any]:
    draw_mod, self_draw_mod = _modules()
    norm_seed = _norm_seed(seed)
    if norm_seed is None:
        raise ValueError("seed is required for replay")
    return _visual(
        self_draw_mod.reveal(
            str(spread), norm_seed, str(time_factor), str(commitment),
            _norm_picks(picks), question or "",
        ),
        draw_mod, deck,
    )


def tarot_run(
    op: str = "info",
    *,
    spread: str = "three",
    question: str = "",
    seed: Any = "",
    mode: str = "uniform",
    time_factor: str = "",
    deck: str = "visual",
    commitment: str = "",
    picks: Any = "",
) -> Dict[str, Any]:
    """Dispatch one tarot op; returns a JSON-serialisable dict."""
    op = (op or "info").strip().lower()
    try:
        if op == "info":
            d = skill_dir()
            draw_mod, _ = _modules() if is_available() else (None, None)
            sp = spreads() if draw_mod is not None else {}
            return {
                "ok": True,
                "op": "info",
                "upstream": UPSTREAM,
                "license": LICENSE,
                "skill_dir": str(d),
                "skill_md": str(d / "SKILL.md"),
                "card_count": len(draw_mod.CARDS) if draw_mod else 0,
                "spread_count": len(sp),
                "spreads": sorted(sp),
                "modes": list(getattr(draw_mod, "MODES", ())) if draw_mod else [],
                "ops": list(OPS),
                "network": False,
            }
        if not is_available():
            return {"ok": False, "op": op, "error": "tarot skill not found at %s" % skill_dir()}
        if op == "spreads":
            return {"ok": True, "spreads": spreads()}
        if op == "cards":
            names = cards()
            return {"ok": True, "count": len(names), "cards": names}
        if op == "draw":
            return {"ok": True, "result": draw(
                spread=spread, question=question, seed=seed, mode=mode,
                time_factor=time_factor, deck=deck)}
        if op == "prepare":
            return {"ok": True, "receipt": prepare(spread=spread, time_factor=time_factor)}
        if op == "reveal":
            return {"ok": True, "result": reveal(
                commitment=commitment, picks=picks, question=question, deck=deck)}
        if op == "replay":
            return {"ok": True, "result": replay(
                spread=spread, seed=seed, time_factor=time_factor,
                commitment=commitment, picks=picks, question=question, deck=deck)}
        return {"ok": False, "op": op, "error": "unknown tarot op '%s' (allowed: %s)" %
                (op, ", ".join(OPS))}
    except Exception as exc:  # noqa: BLE001 — tool boundary must stay honest, never crash
        return {"ok": False, "op": op, "error": str(exc)}


# --------------------------------------------------------------------------
# registry tool
# --------------------------------------------------------------------------
def tool_tarot(
    op: str = "info",
    spread: str = "three",
    question: str = "",
    seed: str = "",
    mode: str = "uniform",
    time_factor: str = "",
    deck: str = "visual",
    commitment: str = "",
    picks: str = "",
) -> str:
    """Agent-facing tool: JSON string result."""
    return json.dumps(
        tarot_run(op, spread=spread, question=question, seed=seed, mode=mode,
                  time_factor=time_factor, deck=deck, commitment=commitment,
                  picks=picks),
        ensure_ascii=False,
    )


def tool_spec() -> Dict[str, Any]:
    return {
        "func": tool_tarot,
        "desc": (
            "Tarot Notes skill (daman-ovo-0404/tarot-skill, MITNC-1.0 + artwork "
            "notice) — 78-card tarot engine, 6 spreads (single/three/diamond/"
            "moon/horseshoe/celtic), true-random or user-picked draws, "
            "reproducible replay. op: info | spreads | cards | draw (spread, "
            "question, seed, mode=uniform|limited|legacy|'' , time_factor, "
            "deck=visual|text) | prepare (spread -> commitment, wait for user "
            "picks) | reveal (commitment, picks='17,3,52') | replay (spread, "
            "seed, time_factor, commitment, picks). Local only, no network."
        ),
        "params": ["op", "spread", "question", "seed", "mode", "time_factor",
                   "deck", "commitment", "picks"],
    }


__all__ = [
    "ROOT", "UPSTREAM", "LICENSE", "OPS", "skill_dir", "is_available",
    "spreads", "cards", "draw", "prepare", "reveal", "replay",
    "tarot_run", "tool_tarot", "tool_spec",
]
