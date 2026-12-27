"""Wave-8 implementations for batch #161-#852 (#511-#560).

Behind these repos:

  dataviz        Bokeh, Seaborn, Panel, HoloViews, Datashader, plotnine,
                 Vega-Lite, Vega, Observable Plot, Chart.js, Recharts, Nivo,
                 visx, Perspective, AG Grid, Handsontable, Tabulator, Glide Data
                 Grid, Frappe Gantt, FullCalendar
  design-system  Lucide, Tabler, Heroicons, Iconify, Simple Icons, daisyUI,
                 Radix, Headless UI, MUI, Ant Design, Chakra, Mantine, HeroUI,
                 Element Plus, Vuetify, PrimeVue, Naive UI, Semi Design,
                 Fluent UI, Carbon, Polaris, Primer, Blueprint, React Spectrum,
                 Ark UI, Magic UI, Refine, React Admin, Teable, Grist, Tailwind,
                 Bootstrap

House code, stdlib only, offline.  Nothing renders a chart or ships a component:
every op produces a spec, a cost estimate or an audit the agent can inspect
first.  Accessibility and contrast are computed for real, not asserted.
"""
from __future__ import annotations

import math
import re
from typing import Any, Dict, List

from brain import repo_bridge as rb


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    if isinstance(value, str):
        text = value.strip()
        if text.startswith("["):
            try:
                import json
                parsed = json.loads(text)
                if isinstance(parsed, list):
                    return parsed
            except Exception:
                pass
        return [text] if text else []
    return [value]


def _num(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


def _int(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except Exception:
        return default


def _missing(what: str, example: Any) -> Dict[str, Any]:
    return {"ok": False, "error": what + " required", "example": example}


def _round(value: float, digits: int = 2) -> float:
    return round(float(value), digits)


# =========================================================================== #
# colours (real WCAG math)
# =========================================================================== #
def _hex_to_rgb(value: str):
    text = str(value or "").strip().lstrip("#")
    if len(text) == 3:
        text = "".join(c * 2 for c in text)
    if len(text) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", text):
        return None
    return tuple(int(text[i:i + 2], 16) for i in (0, 2, 4))


def _relative_luminance(rgb) -> float:
    def channel(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(x) for x in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast_ratio(fg: str, bg: str):
    a, b = _hex_to_rgb(fg), _hex_to_rgb(bg)
    if a is None or b is None:
        return None
    la, lb = _relative_luminance(a), _relative_luminance(b)
    lighter, darker = max(la, lb), min(la, lb)
    return (lighter + 0.05) / (darker + 0.05)


# =========================================================================== #
# dataviz
# =========================================================================== #
_CHART_KINDS = {
    "line": {"min_series": 1, "max_series": 8, "needs_time": True},
    "bar": {"min_series": 1, "max_series": 3, "needs_time": False},
    "scatter": {"min_series": 1, "max_series": 6, "needs_time": False},
    "area": {"min_series": 1, "max_series": 4, "needs_time": True},
    "heatmap": {"min_series": 1, "max_series": 1, "needs_time": False},
    "histogram": {"min_series": 1, "max_series": 1, "needs_time": False},
    "pie": {"min_series": 1, "max_series": 1, "needs_time": False},
    "gantt": {"min_series": 1, "max_series": 1, "needs_time": True},
    "calendar": {"min_series": 1, "max_series": 1, "needs_time": True},
}


def chart_spec(kind: str = "", series: Any = None, x: str = "",
               y: str = "", categories: Any = None) -> Dict[str, Any]:
    """Pick a chart type and emit a minimal, honest spec for it."""
    name = rb.clean(kind or "", 30).lower()
    series_list = [s if isinstance(s, dict) else {"name": rb.clean(s, 60)}
                   for s in _as_list(series)]
    cats = [rb.clean(c, 40) for c in _as_list(categories) if rb.clean(c, 40)]
    if not name or not series_list:
        return _missing("kind and series",
                        {"kind": "line", "series": [{"name": "requests"}],
                         "x": "date", "y": "count"})
    spec = _CHART_KINDS.get(name)
    if spec is None:
        return {"ok": False, "error": "unknown chart kind %r" % name,
                "known": sorted(_CHART_KINDS)}
    problems = []
    if len(series_list) > spec["max_series"]:
        problems.append("%d series is past the readable limit (%d) for %s"
                        % (len(series_list), spec["max_series"], name))
    if spec["needs_time"] and not rb.clean(x, 60):
        problems.append("%s needs a time axis (x)" % name)
    if name == "pie" and cats and len(cats) > 6:
        problems.append("a pie with more than 6 slices is unreadable")
    return {
        "ok": True, "kind": name, "x": rb.clean(x, 60) or "index",
        "y": rb.clean(y, 60) or "value",
        "series": [s.get("name") or "series%d" % (i + 1)
                   for i, s in enumerate(series_list)],
        "categories": cats,
        "spec": {"type": name, "encoding": {"x": rb.clean(x, 60) or "index",
                                            "y": rb.clean(y, 60) or "value"}},
        "problems": problems,
        "verdict": "spec ready" if not problems else "%d problem(s)" % len(problems)}


def data_reduction_plan(points: int = 0, kind: str = "line",
                        width_px: int = 0) -> Dict[str, Any]:
    """Plan downsampling: a chart cannot show more points than pixels."""
    n = max(0, _int(points, 0))
    width = max(0, _int(width_px, 0))
    if n <= 0:
        return _missing("points", {"points": 1000000, "kind": "line",
                                   "width_px": 1200})
    if width <= 0:
        width = 1200
    chart = rb.clean(kind or "line", 20).lower()
    usable = max(50, width * 2)      # ~2 points per pixel is visually useful
    if n <= usable:
        return {"ok": True, "points": n, "width_px": width,
                "needed": "none", "reduced_points": n,
                "verdict": "plot as-is"}
    if chart in ("line", "area"):
        method, ratio = "lttb (largest-triangle-three-buckets)", usable
    elif chart == "scatter":
        method, ratio = "density hexbin or reservoir sample", min(n, usable * 2)
    else:
        method, ratio = "aggregate into bins", min(n, 500)
    return {
        "ok": True, "points": n, "width_px": width, "kind": chart,
        "needed": method, "reduced_points": int(ratio),
        "reduction_factor": _round(n / float(ratio), 1),
        "advice": ["preserve the extremes (min/max) when downsampling",
                   "never downsample before computing aggregates",
                   "for 100M+ points use a tile/density server, not the browser"],
        "verdict": "reduce %d -> %d points" % (n, int(ratio))}


def table_plan(rows: int = 0, cols: int = 0, features: Any = None) -> Dict[str, Any]:
    """Pick a data-grid approach from row count and needed features."""
    n = max(0, _int(rows, 0))
    c = max(0, _int(cols, 0))
    feats = [rb.clean(f, 40).lower() for f in _as_list(features) if rb.clean(f, 40)]
    if n <= 0 or c <= 0:
        return _missing("rows and cols",
                        {"rows": 100000, "cols": 20,
                         "features": ["sort", "filter", "virtualize"]})
    heavy = {"pivot", "group", "aggregate", "crossfilter"}
    needs_server = n > 200000 or bool(set(feats) & heavy)
    if n <= 2000:
        pick, why = "plain table", "small enough to render every row"
    elif n <= 100000:
        pick, why = "virtualised grid (AG Grid/Tabulator)", "only visible rows render"
    else:
        pick, why = "server-side paging + virtualised grid", "too many rows to ship"
    return {
        "ok": True, "rows": n, "cols": c, "features": feats,
        "recommended": pick, "why": why,
        "server_side": needs_server,
        "cell_count": n * c,
        "advice": ["cap the columns; 20+ columns needs horizontal scroll",
                   "numeric columns right-aligned, text left-aligned",
                   "sticky header + column pinning for wide tables"],
        "verdict": pick}


def chart_accessibility(chart: Any = None, colors: Any = None,
                        labels: Any = None) -> Dict[str, Any]:
    """Audit a chart for colour-only encoding, contrast and a text alternative."""
    cfg = chart if isinstance(chart, dict) else {}
    palette = [rb.clean(c, 20) for c in _as_list(colors) if rb.clean(c, 20)]
    label_list = [rb.clean(l, 80) for l in _as_list(labels) if rb.clean(l, 80)]
    if not palette and not cfg:
        return _missing("chart or colors",
                        {"chart": {"kind": "line", "has_legend": True},
                         "colors": ["#1f77b4", "#ff7f0e"],
                         "labels": ["requests over time"]})
    problems = []
    if not cfg.get("has_legend"):
        problems.append("no legend: series must be distinguishable without colour")
    if len(set(palette)) < len(palette):
        problems.append("duplicate colours in the palette")
    # real contrast against a white surface (the common chart background)
    weak = []
    for colour in palette:
        ratio = _contrast_ratio(colour, "#ffffff")
        if ratio is not None and ratio < 3.0:
            weak.append((colour, _round(ratio, 2)))
    if weak:
        problems.append("colours below 3:1 against white: %s" % weak)
    if not label_list:
        problems.append("no text alternative (alt text) supplied")
    return {
        "ok": True, "palette_size": len(palette), "weak_contrast": weak,
        "problems": problems,
        "rules": ["never encode data by colour alone; add shape/pattern",
                  "meet 3:1 contrast for graphical objects (WCAG 1.4.11)",
                  "provide a text summary of the chart's message"],
        "verdict": "accessible" if not problems else "%d issue(s)" % len(problems)}


# =========================================================================== #
# design-system
# =========================================================================== #
def design_token_plan(colors: Any = None, spacing_base: int = 4,
                      font_scale: Any = None) -> Dict[str, Any]:
    """Build a coherent token scale (colour ramps, spacing, type)."""
    palette = [rb.clean(c, 20) for c in _as_list(colors) if rb.clean(c, 20)]
    base = max(1, _int(spacing_base, 4))
    scale = [rb.clean(s, 20) for s in _as_list(font_scale) if rb.clean(s, 20)]
    if not palette:
        return _missing("colors",
                        {"colors": ["#7c3aed", "#1f2937", "#f9fafb"],
                         "spacing_base": 4,
                         "font_scale": ["12px", "14px", "16px", "24px", "32px"]})
    spacing = [base * m for m in (1, 2, 3, 4, 6, 8, 12)]
    bad = [c for c in palette if _hex_to_rgb(c) is None]
    return {
        "ok": True, "colors": palette, "spacing": spacing,
        "spacing_base": base,
        "typography": scale or ["12px", "14px", "16px", "20px", "24px", "32px"],
        "invalid_colors": bad,
        "rules": ["spacing comes from one base scale, never magic numbers",
                  "name tokens by role (surface, text, accent), not by colour",
                  "every interactive state needs its own token"],
        "verdict": "token plan ready" if not bad else "%d invalid colour(s)" % len(bad)}


_COMPONENT_NEEDS = {
    "button": ["focus", "disabled", "loading", "aria-label"],
    "modal": ["focus_trap", "escape", "aria-modal", "restore_focus"],
    "tabs": ["aria-selected", "keyboard_arrows", "roving_tabindex"],
    "dropdown": ["aria-expanded", "keyboard", "click_outside"],
    "tooltip": ["aria-describedby", "hover_and_focus", "escape"],
    "table": ["scope", "caption", "sortable_headers"],
    "input": ["label", "aria-invalid", "aria-describedby", "error_text"],
}


def component_audit(components: Any = None, framework: str = "") -> Dict[str, Any]:
    """Audit UI components against the accessibility contract they must meet."""
    names = [rb.clean(c, 40).lower() for c in _as_list(components) if rb.clean(c, 40)]
    fw = rb.clean(framework or "", 40)
    if not names:
        return _missing("components", {"components": ["button", "modal", "tabs"],
                                       "framework": "radix"})
    rows, unknown = [], []
    for name in names:
        needs = _COMPONENT_NEEDS.get(name)
        if needs is None:
            unknown.append(name)
            continue
        rows.append({"component": name, "requirements": needs,
                     "priority": "high" if "aria" in " ".join(needs) else "medium"})
    return {
        "ok": True, "framework": fw, "components": rows,
        "unknown_components": unknown,
        "rule": "a component is only accessible when its states are: default, "
                "hover, focus, active, disabled, loading, error",
        "verdict": ("%d audited" % len(rows)) if rows else "nothing to audit"}


def table_ui_plan(rows: int = 0, cols: int = 0, interactive: Any = None) -> Dict[str, Any]:
    """Plan a data-table UI: sticky header, pinning, keyboard and empty states."""
    n = max(0, _int(rows, 0))
    c = max(0, _int(cols, 0))
    feats = [rb.clean(f, 40).lower() for f in _as_list(interactive) if rb.clean(f, 40)]
    if n <= 0 or c <= 0:
        return _missing("rows and cols",
                        {"rows": 5000, "cols": 12,
                         "interactive": ["sort", "filter", "pin"]})
    return {
        "ok": True, "rows": n, "cols": c, "interactive": feats,
        "layout": {"sticky_header": True, "pin_first_column": c > 8,
                   "row_height_px": 40, "max_visible_rows": 25},
        "states": ["empty", "loading (skeleton)", "error with retry",
                   "no results after filter"],
        "keyboard": ["arrow keys move the cell focus", "PageUp/PageDown jump",
                     "Enter activates the row action"],
        "verdict": "table UI plan ready"}


def theme_contrast_check(foreground: str = "", background: str = "") -> Dict[str, Any]:
    """Real WCAG contrast check between two hex colours."""
    fg = rb.clean(foreground, 20)
    bg = rb.clean(background, 20)
    if not fg or not bg:
        return _missing("foreground and background",
                        {"foreground": "#7c3aed", "background": "#ffffff"})
    ratio = _contrast_ratio(fg, bg)
    if ratio is None:
        return {"ok": False, "error": "invalid hex colour",
                "foreground": fg, "background": bg,
                "example": {"foreground": "#111111", "background": "#ffffff"}}
    normal_ok = ratio >= 4.5
    large_ok = ratio >= 3.0
    ui_ok = ratio >= 3.0
    grade = ("AAA" if ratio >= 7 else "AA" if ratio >= 4.5 else
             "AA-large" if ratio >= 3 else "fail")
    return {
        "ok": True, "foreground": fg, "background": bg,
        "contrast_ratio": _round(ratio, 2),
        "normal_text_ok": normal_ok, "large_text_ok": large_ok,
        "ui_component_ok": ui_ok,
        "wcag_grade": grade,
        "verdict": "%s (%.2f:1)" % (grade, ratio),
    }


__all__ = [
    "chart_spec", "data_reduction_plan", "table_plan", "chart_accessibility",
    "design_token_plan", "component_audit", "table_ui_plan", "theme_contrast_check",
]
