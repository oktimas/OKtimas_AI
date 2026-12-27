"""Creative + media stats toolkit for OKTIMAS.
Catalog/bridge integration for stats, media and creative repos:
statsmodels, Pingouin, JASP, jamovi, Jupyter, librosa, music21,
Basic Pitch, Magenta, Krita, Krita AI Diffusion, Mealie, Recipe Scrapers,
reveal.js, Excalidraw, Pyodide, MuseScore.

Integrated capabilities:
  - catalog() — list all tracked projects with role + license
  - find() — fuzzy search
  - descriptive_stats — pure-python stats summary (statsmodels-lite fallback)
  - recipe_search — recipe-scrapers style helper (site + ingredient matcher)
  - presentation_outline — reveal.js deck outline builder
  - register_capability / get_info — registry metadata

License: references + original glue code (MIT-style originals).
"""

from __future__ import annotations

import difflib
import logging
import math
import statistics
from typing import Any, Dict, List, Optional, Sequence

_logger = logging.getLogger("oktimas.creative_stats")

CATALOG: Dict[str, Dict[str, str]] = {
    "statsmodels": {"role": "Python statistical models", "license": "BSD-3", "url": "https://github.com/statsmodels/statsmodels"},
    "pingouin": {"role": "Statistical tests made easy", "license": "GPL-3", "url": "https://github.com/raphaelvallat/pingouin"},
    "jasp": {"role": "Statistical software (GUI, desktop)", "license": "AGPL", "url": "https://github.com/jasp-stats/jasp-desktop"},
    "jamovi": {"role": "Spreadsheet-style statistics app", "license": "AGPL", "url": "https://github.com/jamovi/jamovi"},
    "jupyter": {"role": "Interactive notebooks", "license": "BSD-3", "url": "https://github.com/jupyter/notebook"},
    "librosa": {"role": "Audio/music analysis in Python", "license": "ISC", "url": "https://github.com/librosa/librosa"},
    "music21": {"role": "Music theory / notation toolkit", "license": "BSD-3", "url": "https://github.com/cuthbertLab/music21"},
    "basic-pitch": {"role": "Spotify audio-to-MIDI converter", "license": "Apache-2.0", "url": "https://github.com/spotify/basic-pitch"},
    "magenta": {"role": "Google music/art ML research", "license": "Apache-2.0", "url": "https://github.com/magenta/magenta"},
    "krita": {"role": "Open-source painting app (desktop)", "license": "GPL", "url": "https://github.com/KDE/krita"},
    "krita-ai-diffusion": {"role": "Krita plugin for Stable Diffusion", "license": "GPL", "url": "https://github.com/Acly/krita-ai-diffusion"},
    "mealie": {"role": "Self-hosted recipe manager", "license": "AGPL", "url": "https://github.com/mealie-recipes/mealie"},
    "recipe-scrapers": {"role": "Scrape recipes from websites", "license": "MIT", "url": "https://github.com/hhursev/recipe-scrapers"},
    "reveal-js": {"role": "HTML presentation framework", "license": "MIT", "url": "https://github.com/hakimel/reveal.js"},
    "excalidraw": {"role": "Virtual whiteboard sketching", "license": "MIT", "url": "https://github.com/excalidraw/excalidraw"},
    "pyodide": {"role": "Python in the browser (WASM)", "license": "MPL-2.0", "url": "https://github.com/pyodide/pyodide"},
    "musescore": {"role": "Music notation software (desktop)", "license": "GPL", "url": "https://github.com/musescore/MuseScore"},
}


def catalog() -> Dict[str, Dict[str, str]]:
    return {k: dict(v) for k, v in CATALOG.items()}


def find(query: str) -> List[Dict[str, Any]]:
    q = (query or "").lower().replace("_", "-")
    names = list(CATALOG)
    close = difflib.get_close_matches(q, names, n=3, cutoff=0.4)
    out = []
    for n in close:
        item = dict(CATALOG[n])
        item["key"] = n
        out.append(item)
    if not out:
        for n, p in CATALOG.items():
            if q in n or q in p["role"].lower():
                item = dict(p)
                item["key"] = n
                out.append(item)
    return out


def descriptive_stats(values: Sequence[float]) -> Dict[str, Optional[float]]:
    """Pure-python fallback summary stats (works without statsmodels)."""
    vals = [float(v) for v in values]
    if not vals:
        return {}
    n = len(vals)
    mean = statistics.fmean(vals)
    sd = statistics.stdev(vals) if n > 1 else 0.0
    sv = sorted(vals)

    def pct(p: float) -> float:
        k = (n - 1) * p
        f = math.floor(k)
        c = min(f + 1, n - 1)
        return sv[f] + (sv[c] - sv[f]) * (k - f)

    return {
        "n": n,
        "mean": mean,
        "stdev": sd,
        "min": sv[0],
        "max": sv[-1],
        "median": pct(0.5),
        "p25": pct(0.25),
        "p75": pct(0.75),
        "sem": sd / math.sqrt(n) if n else 0.0,
    }


RECIPE_SITES = [
    "allrecipes.com", "seriouseats.com", "bbcgoodfood.com", "food.com",
    "epicurious.com", "budgetbytes.com", "cookingclassy.com",
]


def recipe_search(query: str, sites: Optional[List[str]] = None) -> Dict[str, Any]:
    """Recipe-scrapers style helper: match query to indexed sites."""
    sites = sites or RECIPE_SITES
    q = (query or "").lower()
    hits = [s for s in sites if any(w in s for w in q.split())] or sites[:3]
    return {
        "query": q,
        "candidate_sites": hits,
        "hint": "use recipe-scrapers python package to extract structured recipe from these sites",
        "url": "https://github.com/hhursev/recipe-scrapers",
    }


def presentation_outline(topic: str, sections: List[str]) -> Dict[str, Any]:
    """reveal.js deck outline: returns slide scaffold."""
    slides = [{"title": topic, "type": "title-slide"}]
    slides += [{"title": s, "type": "content-slide"} for s in sections]
    slides.append({"title": "Questions?", "type": "closing-slide"})
    return {
        "framework": "reveal.js",
        "url": "https://github.com/hakimel/reveal.js",
        "slides": slides,
    }


def register_capability() -> Dict[str, Any]:
    return {
        "name": "creative_stats_toolkit",
        "capabilities": ["catalog", "find", "descriptive_stats", "recipe_search", "presentation_outline"],
        "available": True,
        "projects": len(CATALOG),
        "license": "references + original glue",
    }


def get_info() -> Dict[str, Any]:
    return {"module": "brain.creative_stats", "available": True}
