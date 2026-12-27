"""recipe-scrapers — recipe extraction, native OKTIMAS integration (repo #38).

Upstream: https://github.com/hhursev/recipe-scrapers
License: **MIT** (verified via GitHub API 2026-12-06). Source is NOT vendored;
installed PyPI package ``recipe-scrapers==15.14.0`` is wrapped.

Reality check (honest): upstream only supports *known* recipe websites. For
arbitrary HTML we use ``extruct`` (installed as an upstream dependency) to read
schema.org Recipe JSON-LD — so offline extraction always works, and site-specific
scrapers are used when the domain is supported.

Ops
    extract_jsonld(html)           schema.org Recipe from HTML (offline)
    normalize_recipe(data)         compact recipe record (offline)
    scrape_html_text(html, url)    site scraper if supported, else JSON-LD (offline)
    scrape_url(url)                live fetch + scrape (opt-in network)
    to_markdown(recipe)            readable recipe card (offline)
    info()

Safety
    * Network opt-in per call (``allow_network=True``).
    * HTML capped at 5 MB; errors -> ``{"ok": False}``; never raises into the loop.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional
from urllib.parse import urlsplit

REPO = "https://github.com/hhursev/recipe-scrapers"
PACKAGE = "recipe-scrapers"
PINNED_VERSION = "15.14.0"
LICENSE = "MIT"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MIT (2026-12-06)"
MAX_HTML = 5_000_000

try:  # optional dependency
    import extruct  # type: ignore
    import recipe_scrapers  # type: ignore
    from recipe_scrapers import scrape_html as _upstream_scrape_html  # type: ignore

    AVAILABLE = True
    LOAD_ERROR: Optional[str] = None
    try:
        from importlib import metadata as _md

        INSTALLED_VERSION = _md.version("recipe-scrapers")
    except Exception:
        INSTALLED_VERSION = "unknown"
except BaseException as exc:  # pragma: no cover
    extruct = None  # type: ignore
    recipe_scrapers = None  # type: ignore
    _upstream_scrape_html = None  # type: ignore
    AVAILABLE = False
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    INSTALLED_VERSION = ""


def _text(value: Any, limit: int = 4000) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def _instructions(raw: Any) -> List[str]:
    out: List[str] = []
    if isinstance(raw, str):
        return [raw] if raw.strip() else []
    for item in raw or []:
        if isinstance(item, dict):
            text = item.get("text") or item.get("name") or ""
            if text:
                out.append(_text(text, 2000))
            nested = item.get("itemListElement")
            if nested:
                out.extend(_instructions(nested))
        elif isinstance(item, str) and item.strip():
            out.append(_text(item, 2000))
    return out


def _recipe_node(node: Any) -> Optional[Dict[str, Any]]:
    if isinstance(node, dict):
        kind = node.get("@type")
        kinds = kind if isinstance(kind, list) else [kind]
        if any(str(k).casefold() == "recipe" for k in kinds if k):
            return node
        for value in node.values():
            found = _recipe_node(value)
            if found:
                return found
    elif isinstance(node, list):
        for item in node:
            found = _recipe_node(item)
            if found:
                return found
    return None


def extract_jsonld(html: str) -> Dict[str, Any]:
    """Extract the schema.org Recipe node from HTML (offline)."""
    if not isinstance(html, str):
        return {"ok": False, "error": "html must be a string"}
    if len(html) > MAX_HTML:
        return {"ok": False, "error": f"html too large ({len(html)} > {MAX_HTML})"}
    if not AVAILABLE:
        return {"ok": False, "available": False, "error": f"recipe-scrapers not installed ({LOAD_ERROR})"}
    try:
        data = extruct.extract(html, syntaxes=["json-ld"], errors="ignore")
        node = _recipe_node(data.get("json-ld") or [])
        if not node:
            return {"ok": False, "error": "no schema.org Recipe JSON-LD found"}
        return {"ok": True, "recipe": node}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def normalize_recipe(data: Any) -> Dict[str, Any]:
    """Turn a schema.org Recipe node into a compact OKTIMAS record."""
    if not isinstance(data, dict):
        raise ValueError("recipe data must be a mapping")
    author = data.get("author")
    if isinstance(author, list):
        names = [_text(a.get("name"), 200) if isinstance(a, dict) else _text(a, 200)
                 for a in author]
        author_name = ", ".join(n for n in names if n)
    elif isinstance(author, dict):
        author_name = _text(author.get("name"), 200)
    else:
        author_name = _text(author, 200)
    image = data.get("image")
    if isinstance(image, list):
        image = image[0] if image else ""
    if isinstance(image, dict):
        image = image.get("url", "")
    ingredients = data.get("recipeIngredient") or data.get("ingredients") or []
    if isinstance(ingredients, str):
        ingredients = [ingredients]
    yield_raw = data.get("recipeYield") or data.get("yield") or ""
    if isinstance(yield_raw, list):
        yield_raw = yield_raw[0] if yield_raw else ""
    return {
        "title": _text(data.get("name") or data.get("title"), 500),
        "author": author_name,
        "ingredients": [_text(i, 500) for i in ingredients if _text(i, 500)][:100],
        "instructions": _instructions(data.get("recipeInstructions") or data.get("instructions"))[:100],
        "yield": _text(yield_raw, 80),
        "total_time": _text(data.get("totalTime") or data.get("total_time"), 40),
        "image": _text(image, 600),
        "url": _text(data.get("url"), 600),
        "description": _text(data.get("description"), 2000),
    }


def scrape_html_text(html: str, url: str = "") -> Dict[str, Any]:
    """Scrape a recipe from HTML: site scraper when supported, else JSON-LD."""
    if not isinstance(html, str):
        return {"ok": False, "error": "html must be a string"}
    if len(html) > MAX_HTML:
        return {"ok": False, "error": "html too large"}
    if url:
        host = urlsplit(url).netloc or url
        try:
            scraper = _upstream_scrape_html(html, org_url=url)
            record = normalize_recipe({
                "name": scraper.title(),
                "author": {"name": scraper.author()},
                "recipeIngredient": scraper.ingredients(),
                "recipeInstructions": scraper.instructions_list(),
                "recipeYield": scraper.yields(),
                "totalTime": scraper.total_time(),
                "image": scraper.image(),
                "url": url,
            })
            return {"ok": True, "source": f"site-scraper:{host}", **record}
        except Exception:
            pass  # unsupported domain or parse error -> JSON-LD fallback below
    found = extract_jsonld(html)
    if not found["ok"]:
        return found
    try:
        record = normalize_recipe(found["recipe"])
        return {"ok": True, "source": "json-ld", **record}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def scrape_url(url: str, *, allow_network: bool = False, scraper: Any = None) -> Dict[str, Any]:
    """Fetch and scrape a live recipe page (opt-in network)."""
    target = _text(url, 800)
    if not target.startswith(("http://", "https://")):
        return {"ok": False, "error": "url must be http(s)"}
    if not allow_network:
        return {"ok": False, "url": target,
                "error": "network disabled: pass allow_network=True (user-approved) to fetch a recipe page"}
    try:
        cls = scraper or recipe_scrapers.scrape_url
        page = cls(target)
        record = normalize_recipe({
            "name": page.title(), "author": {"name": page.author()},
            "recipeIngredient": page.ingredients(),
            "recipeInstructions": page.instructions_list(),
            "recipeYield": page.yields(), "totalTime": page.total_time(),
            "image": page.image(), "url": target,
        })
        return {"ok": True, "url": target, **record}
    except Exception as exc:
        return {"ok": False, "url": target, "error": f"{type(exc).__name__}: {exc}"}


def to_markdown(recipe: Dict[str, Any]) -> Dict[str, Any]:
    """Render a compact recipe card as markdown (offline)."""
    if not isinstance(recipe, dict):
        return {"ok": False, "error": "recipe must be a mapping"}
    lines = [f"# {_text(recipe.get('title'), 300) or 'Recipe'}"]
    if recipe.get("author"):
        lines.append(f"*By {_text(recipe.get('author'), 200)}*")
    meta = []
    if recipe.get("yield"):
        meta.append(f"Serves: {_text(recipe['yield'], 80)}")
    if recipe.get("total_time"):
        meta.append(f"Time: {_text(recipe['total_time'], 40)}")
    if meta:
        lines += ["", " — ".join(meta)]
    if recipe.get("ingredients"):
        lines += ["", "## Ingredients", ""]
        lines += [f"- {_text(i, 400)}" for i in recipe["ingredients"]]
    if recipe.get("instructions"):
        lines += ["", "## Instructions", ""]
        lines += [f"{n}. {_text(step, 1000)}" for n, step in enumerate(recipe["instructions"], 1)]
    return {"ok": True, "markdown": "\n".join(lines)}


def info() -> Dict[str, Any]:
    return {
        "number": 38,
        "name": "recipe-scrapers",
        "repo": REPO,
        "package": PACKAGE,
        "pinned_version": PINNED_VERSION,
        "installed_version": INSTALLED_VERSION,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": AVAILABLE,
        "load_error": LOAD_ERROR,
        "network_policy": "opt-in per call via allow_network=True",
        "offline_path": "schema.org Recipe JSON-LD via extruct (works for any HTML)",
        "site_scraper_note": "upstream site scrapers only work for supported domains",
        "ops": ["extract_jsonld", "normalize_recipe", "scrape_html_text",
                "scrape_url", "to_markdown", "info"],
        "native_tools": ["recipe_extract", "recipe_url", "recipe_markdown", "recipe_info"],
        "limits": {"max_html": MAX_HTML},
    }


def tool_extract(html: str, url: str = "") -> Dict[str, Any]:
    return scrape_html_text(html, url)


def tool_url(url: str, allow_network: bool = False) -> Dict[str, Any]:
    return scrape_url(url, allow_network=allow_network)


def tool_markdown(recipe: Any) -> Dict[str, Any]:
    return to_markdown(recipe)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "PACKAGE", "PINNED_VERSION", "LICENSE", "AVAILABLE",
           "INSTALLED_VERSION", "extract_jsonld", "normalize_recipe",
           "scrape_html_text", "scrape_url", "to_markdown", "info",
           "tool_extract", "tool_url", "tool_markdown", "tool_info"]
