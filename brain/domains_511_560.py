"""Domain + op vocabulary for batch #161-#852 — wave 8 (#511-#560).

Wave 8 is the *presentation* layer of Hassan's third list:

    dataviz       Bokeh, Seaborn, Panel, HoloViews, Datashader, plotnine,
                  Vega-Lite, Vega, Observable Plot, Chart.js, Recharts, Nivo,
                  visx, Perspective, AG Grid, Handsontable, Tabulator,
                  Glide Data Grid, Frappe Gantt, FullCalendar
    design-system Lucide, Tabler, Heroicons, Iconify, Simple Icons, daisyUI,
                  Radix, Headless UI, MUI, Ant Design, Chakra, Mantine, HeroUI,
                  Element Plus, Vuetify, PrimeVue, Naive UI, Semi Design,
                  Fluent UI, Carbon, Polaris, Primer, Blueprint, React Spectrum,
                  Ark UI, Magic UI, Refine, React Admin, Teable, Grist, Tailwind,
                  Bootstrap

Merged with `setdefault`; `frontend`, `dashboard` and `ui-theme` vocabulary is
reused, and only the missing ops are added.
"""
from __future__ import annotations

from typing import Dict, List

DOMAIN_OPS: Dict[str, List[str]] = {
    "dataviz": ["chart_spec", "data_reduction_plan", "table_plan",
                "chart_accessibility"],
    "design-system": ["design_token_plan", "component_audit", "table_ui_plan",
                      "theme_contrast_check"],
}

OP_IMPL: Dict[str, str] = {
    # dataviz
    "chart_spec": "batch511_impl:chart_spec",
    "data_reduction_plan": "batch511_impl:data_reduction_plan",
    "table_plan": "batch511_impl:table_plan",
    "chart_accessibility": "batch511_impl:chart_accessibility",
    # design-system
    "design_token_plan": "batch511_impl:design_token_plan",
    "component_audit": "batch511_impl:component_audit",
    "table_ui_plan": "batch511_impl:table_ui_plan",
    "theme_contrast_check": "batch511_impl:theme_contrast_check",
}

OP_PARAMS: Dict[str, List[str]] = {
    "chart_spec": ["kind", "series", "x", "y", "categories"],
    "data_reduction_plan": ["points", "kind", "width_px"],
    "table_plan": ["rows", "cols", "features"],
    "chart_accessibility": ["chart", "colors", "labels"],
    "design_token_plan": ["colors", "spacing_base", "font_scale"],
    "component_audit": ["components", "framework"],
    "table_ui_plan": ["rows", "cols", "interactive"],
    "theme_contrast_check": ["foreground", "background"],
}

__all__ = ["DOMAIN_OPS", "OP_IMPL", "OP_PARAMS"]
