"""Curated spec table for batch #161-#852 — wave 8 (#511-#560).

Wave 8 is the *presentation + avatar* layer of Hassan's third list.  The exact
user numbering is:

    #511-#515   talking-head / avatar video
                (MuseTalk, Hallo, Linly-Talker, LiveTalking, OpenAvatarChat)
    #516-#535   data visualisation
                (Bokeh, Seaborn, Panel, HoloViews, Datashader, plotnine,
                 Vega-Lite, Vega, Observable Plot, Chart.js, Recharts, Nivo,
                 visx, Perspective, AG Grid, Handsontable, Tabulator,
                 Glide Data Grid, Frappe Gantt, FullCalendar)
    #536-#560   design systems
                (Lucide, Tabler, Heroicons, Iconify, Simple Icons, daisyUI,
                 Radix, Headless UI, MUI, Ant Design, Chakra, Mantine, HeroUI,
                 Element Plus, Vuetify, PrimeVue, Naive UI, Semi Design,
                 Fluent UI, Carbon, Polaris, Primer, Blueprint, React Spectrum,
                 Ark UI)

Wave 7 ended at #510 (LivePortrait).  Wave 9 starts at #561 (Magic UI).
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    # ---- talking-head (#511-#515) ---------------------------------------- #
    511: ("MuseTalk", "talking-head",
          "Real-time lip-sync model that edits the mouth region of a video.",
          ["lip_sync_plan", "talking_head_plan"]),
    512: ("Hallo", "talking-head",
          "Diffusion-based portrait animation driven by audio.",
          ["talking_head_plan", "portrait_plan"]),
    513: ("Linly-Talker", "talking-head",
          "End-to-end digital-human pipeline: LLM, TTS, lip-sync and animation.",
          ["talking_head_plan", "portrait_plan", "lip_sync_plan"]),
    514: ("LiveTalking", "talking-head",
          "Real-time streaming talking-head avatar with low latency.",
          ["talking_head_plan", "portrait_plan"]),
    515: ("OpenAvatarChat", "talking-head",
          "Modular chat avatar combining ASR, LLM, TTS and avatar rendering.",
          ["voice_assistant_plan", "talking_head_plan"]),
    # ---- dataviz (#516-#535) --------------------------------------------- #
    516: ("Bokeh", "dataviz",
          "Interactive plotting for the browser with server-side data binding.",
          ["chart_spec", "data_reduction_plan"]),
    517: ("Seaborn", "dataviz",
          "Statistical plots on top of matplotlib with dataset-aware defaults.",
          ["chart_spec", "chart_accessibility"]),
    518: ("Panel", "dataviz",
          "Dashboard and app framework for data tools with widgets and layouts.",
          ["chart_spec", "table_plan"]),
    519: ("HoloViews", "dataviz",
          "Declarative data containers that render to many plotting backends.",
          ["chart_spec", "data_reduction_plan"]),
    520: ("Datashader", "dataviz",
          "Renders huge datasets by aggregating pixels instead of points.",
          ["data_reduction_plan", "chart_spec"]),
    521: ("plotnine", "dataviz",
          "Grammar-of-graphics plotting for Python, ported from ggplot2.",
          ["chart_spec", "chart_accessibility"]),
    522: ("Vega-Lite", "dataviz",
          "Declarative JSON grammar for interactive charts.",
          ["chart_spec", "data_reduction_plan"]),
    523: ("Vega", "dataviz",
          "Visualisation grammar with data transforms and interaction.",
          ["chart_spec"]),
    524: ("Observable Plot", "dataviz",
          "Concise JavaScript charting built on D3 primitives.",
          ["chart_spec", "chart_accessibility"]),
    525: ("Chart.js", "dataviz",
          "Canvas-based charting library with an easy config API.",
          ["chart_spec", "data_reduction_plan"]),
    526: ("Recharts", "dataviz",
          "Composable React chart components built on D3.",
          ["chart_spec", "table_plan"]),
    527: ("Nivo", "dataviz",
          "React charting library with rich theming and server rendering.",
          ["chart_spec", "design_token_plan"]),
    528: ("visx", "dataviz",
          "Low-level React visualisation primitives from Airbnb.",
          ["chart_spec", "data_reduction_plan"]),
    529: ("Perspective", "dataviz",
          "High-performance interactive analytics table and chart engine.",
          ["table_plan", "table_ui_plan"]),
    530: ("AG Grid", "dataviz",
          "Enterprise data grid with virtualisation, grouping and pivoting.",
          ["table_plan", "table_ui_plan"]),
    531: ("Handsontable", "dataviz",
          "Spreadsheet-like data grid with formulas and editing.",
          ["table_plan", "table_ui_plan"]),
    532: ("Tabulator", "dataviz",
          "Interactive table library with filtering, grouping and editing.",
          ["table_plan", "table_ui_plan"]),
    533: ("Glide Data Grid", "dataviz",
          "Fast canvas-based data grid for large tabular datasets.",
          ["table_plan", "table_ui_plan"]),
    534: ("Frappe Gantt", "dataviz",
          "Gantt chart renderer for project timelines.",
          ["chart_spec", "table_ui_plan"]),
    535: ("FullCalendar", "dataviz",
          "Calendar component with events, views and drag-and-drop.",
          ["chart_spec", "table_ui_plan"]),
    # ---- design-system (#536-#560) --------------------------------------- #
    536: ("Lucide", "design-system",
          "Consistent open icon set available for every framework.",
          ["component_audit", "design_token_plan"]),
    537: ("Tabler Icons", "design-system",
          "Large icon set with a consistent 24px grid.",
          ["component_audit", "design_token_plan"]),
    538: ("Heroicons", "design-system",
          "Tailwind-made SVG icons in outline and solid styles.",
          ["component_audit"]),
    539: ("Iconify", "design-system",
          "Unified framework that serves icons from many sets.",
          ["component_audit", "design_token_plan"]),
    540: ("Simple Icons", "design-system",
          "SVG icons for brands and products.",
          ["component_audit"]),
    541: ("daisyUI", "design-system",
          "Tailwind component classes with themeable design tokens.",
          ["design_token_plan", "theme_contrast_check"]),
    542: ("Radix Primitives", "design-system",
          "Unstyled accessible React primitives with full keyboard support.",
          ["component_audit", "table_ui_plan"]),
    543: ("Headless UI", "design-system",
          "Unstyled accessible components for React and Vue.",
          ["component_audit"]),
    544: ("Material UI", "design-system",
          "Google's Material Design component library for React.",
          ["component_audit", "design_token_plan"]),
    545: ("Ant Design", "design-system",
          "Enterprise React UI library with a full component set.",
          ["component_audit", "table_ui_plan"]),
    546: ("Chakra UI", "design-system",
          "Accessible React components with style props and theming.",
          ["component_audit", "design_token_plan"]),
    547: ("Mantine", "design-system",
          "Full-featured React component library with hooks.",
          ["component_audit", "theme_contrast_check"]),
    548: ("HeroUI", "design-system",
          "Beautiful React UI library built on Tailwind.",
          ["component_audit", "design_token_plan"]),
    549: ("Element Plus", "design-system",
          "Vue 3 component library with a complete design language.",
          ["component_audit", "table_ui_plan"]),
    550: ("Vuetify", "design-system",
          "Material Design component framework for Vue.",
          ["component_audit", "design_token_plan"]),
    551: ("PrimeVue", "design-system",
          "Rich Vue component suite with themes and data tables.",
          ["component_audit", "table_ui_plan"]),
    552: ("Naive UI", "design-system",
          "TypeScript-first Vue 3 component library with theming.",
          ["component_audit", "design_token_plan"]),
    553: ("Semi Design", "design-system",
          "ByteDance's design system and React components.",
          ["component_audit", "theme_contrast_check"]),
    554: ("Fluent UI", "design-system",
          "Microsoft's Fluent design components for React and Web Components.",
          ["component_audit", "design_token_plan"]),
    555: ("Carbon Design System", "design-system",
          "IBM's design system with tokens and accessible components.",
          ["design_token_plan", "theme_contrast_check"]),
    556: ("Polaris", "design-system",
          "Shopify's design system for admin interfaces.",
          ["component_audit", "design_token_plan"]),
    557: ("Primer React", "design-system",
          "GitHub's design system components.",
          ["component_audit", "theme_contrast_check"]),
    558: ("Blueprint", "design-system",
          "Palantir's dense UI toolkit for data-heavy applications.",
          ["component_audit", "table_ui_plan"]),
    559: ("React Spectrum", "design-system",
          "Adobe's accessible component library with adaptive behaviour.",
          ["component_audit", "theme_contrast_check"]),
    560: ("Ark UI", "design-system",
          "Headless UI components for many frameworks with state machines.",
          ["component_audit"]),
}

DONE_WAVES: Tuple[int, ...] = (1, 2, 3, 4, 5, 6, 7, 8)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {
    1: (161, 210), 2: (211, 260), 3: (261, 310), 4: (311, 360),
    5: (361, 410), 6: (411, 460), 7: (461, 510), 8: (511, 560),
}


def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]


def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)


def curated_slugs() -> List[str]:
    from brain import user_batch_161_852 as ub
    by_num = ub.by_num()
    return [by_num[n]["slug"] for n in sorted(BATCH_SPECS) if n in by_num]


__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows",
           "covered_numbers", "curated_slugs"]
