"""Curated spec table for batch #161-#852 — wave 9 (#561-#610).

Admin/UI tooling tail (#561-#567), markdown, templating, scaffolding,
config formats, data CLIs, database CLIs and fast serialisation.

Numbering is taken straight from Hassan's list:
    #561 Magic UI, #562 Refine, #563 React Admin, #564 Teable, #565 Grist Core,
    #566 Tailwind CSS, #567 Bootstrap, #568 remark ... #610 boltons
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    # ---- design-system tail (#561-#567) ---------------------------------- #
    561: ("Magic UI", "design-system",
          "Copy-paste animated React components built on Tailwind.",
          ["design_token_plan", "component_audit"]),
    562: ("Refine", "design-system",
          "React framework for admin panels and internal tools.",
          ["table_plan", "component_audit"]),
    563: ("React Admin", "design-system",
          "Frontend framework for admin apps with data providers.",
          ["table_plan", "table_ui_plan"]),
    564: ("Teable", "design-system",
          "Spreadsheet-database hybrid with a Postgres backend.",
          ["table_plan", "table_ui_plan"]),
    565: ("Grist Core", "design-system",
          "Spreadsheet-database with formulas and access rules.",
          ["table_plan", "table_ui_plan"]),
    566: ("Tailwind CSS", "design-system",
          "Utility-first CSS framework driven by design tokens.",
          ["design_token_plan", "theme_contrast_check"]),
    567: ("Bootstrap", "design-system",
          "Classic component and grid CSS framework.",
          ["component_audit", "theme_contrast_check"]),
    # ---- markdown-render (#568-#573) ------------------------------------- #
    568: ("remark", "markdown-render",
          "Pluggable markdown processor built on a shared AST.",
          ["md_render_plan", "md_ast_audit"]),
    569: ("markdown-it", "markdown-render",
          "Fast markdown parser with a plugin ecosystem.",
          ["md_render_plan", "md_safety_check"]),
    570: ("marked", "markdown-render",
          "Small, fast markdown parser and renderer for JavaScript.",
          ["md_render_plan", "md_safety_check"]),
    571: ("MDX", "markdown-render",
          "Markdown with JSX components, compiled to JavaScript modules.",
          ["md_render_plan", "md_ast_audit"]),
    572: ("Python-Markdown", "markdown-render",
          "Markdown implementation for Python with extensions.",
          ["md_render_plan", "md_ast_audit"]),
    573: ("mistune", "markdown-render",
          "Fast Python markdown parser with renderer plugins.",
          ["md_render_plan", "md_safety_check"]),
    # ---- templating (#574-#578) ------------------------------------------ #
    574: ("Jinja", "templating",
          "Python template engine with inheritance and autoescaping.",
          ["template_plan", "template_safety_audit"]),
    575: ("Handlebars", "templating",
          "Logic-less templating for JavaScript with helpers.",
          ["template_plan", "template_safety_audit"]),
    576: ("Liquid", "templating",
          "Safe templating language from Shopify with a filter whitelist.",
          ["template_plan", "template_safety_audit"]),
    577: ("Nunjucks", "templating",
          "Jinja-like templating for JavaScript with async support.",
          ["template_plan", "template_safety_audit"]),
    578: ("Tera", "templating",
          "Rust template engine modelled on Jinja2.",
          ["template_plan", "template_safety_audit"]),
    # ---- scaffolding (#579-#582) ----------------------------------------- #
    579: ("Cookiecutter", "scaffolding",
          "Project templates driven by a JSON config and Jinja.",
          ["scaffold_plan", "project_scaffold_plan"]),
    580: ("Copier", "scaffolding",
          "Template-based scaffolding with update support for generated projects.",
          ["scaffold_plan", "template_var_plan"]),
    581: ("Yeoman", "scaffolding",
          "Generator ecosystem for scaffolding web projects.",
          ["project_scaffold_plan", "scaffold_plan"]),
    582: ("Hygen", "scaffolding",
          "Fast code generator with local templates.",
          ["scaffold_plan", "template_var_plan"]),
    # ---- config-format (#583-#585) --------------------------------------- #
    583: ("PyYAML", "config-format",
          "YAML parser and emitter for Python with safe loaders.",
          ["yaml_risk_check", "config_validate"]),
    584: ("js-yaml", "config-format",
          "YAML parser for JavaScript with schema control.",
          ["yaml_risk_check", "config_validate"]),
    585: ("python-jsonschema", "config-format",
          "JSON Schema validation for Python.",
          ["config_validate", "schema_diff_plan"]),
    # ---- data-cli (#586-#598) -------------------------------------------- #
    586: ("gojq", "data-cli",
          "Pure-Go jq implementation with the same query language.",
          ["query_plan_cli", "json_query_plan"]),
    587: ("jaq", "data-cli",
          "Faster jq-compatible processor written in Rust.",
          ["query_plan_cli", "json_query_plan"]),
    588: ("yq", "data-cli",
          "jq-style processing for YAML, JSON and XML documents.",
          ["query_plan_cli", "yaml_risk_check"]),
    589: ("fx", "data-cli",
          "Interactive JSON viewer and processor for the terminal.",
          ["json_query_plan", "query_plan_cli"]),
    590: ("jless", "data-cli",
          "Terminal JSON viewer with structural navigation.",
          ["json_query_plan"]),
    591: ("dasel", "data-cli",
          "Query and modify JSON/YAML/TOML/XML with one selector syntax.",
          ["query_plan_cli"]),
    592: ("Miller", "data-cli",
          "CSV/TSV/JSON processing with named-field verbs.",
          ["table_transform_plan", "csv_profile"]),
    593: ("csvkit", "data-cli",
          "Suite of CSV utilities: cut, join, convert and query.",
          ["csv_profile", "table_transform_plan"]),
    594: ("xsv", "data-cli",
          "Fast CSV toolkit for slicing, joining and stats.",
          ["csv_profile", "table_transform_plan"]),
    595: ("VisiData", "data-cli",
          "Interactive terminal spreadsheet for exploring tabular data.",
          ["csv_profile", "table_plan"]),
    596: ("q", "data-cli",
          "Runs SQL queries directly on CSV and delimited files.",
          ["query_plan_cli", "csv_profile"]),
    597: ("sqlite-utils", "data-cli",
          "CLI to create, query and transform SQLite databases.",
          ["db_session_plan", "query_safety_check"]),
    598: ("Datasette", "data-cli",
          "Publishes databases as browsable, queryable web APIs.",
          ["db_session_plan", "query_safety_check"]),
    # ---- database-cli (#599-#603) ---------------------------------------- #
    599: ("pgcli", "database-cli",
          "Postgres CLI with autocompletion and syntax highlighting.",
          ["db_session_plan", "query_safety_check"]),
    600: ("mycli", "database-cli",
          "MySQL/MariaDB CLI with completion and highlighting.",
          ["db_session_plan", "query_safety_check"]),
    601: ("litecli", "database-cli",
          "SQLite CLI with completion and highlighting.",
          ["db_session_plan", "query_safety_check"]),
    602: ("usql", "database-cli",
          "Universal SQL CLI for many database engines.",
          ["db_session_plan", "query_safety_check"]),
    603: ("Harlequin", "database-cli",
          "Terminal SQL IDE with a schema browser.",
          ["db_session_plan", "query_safety_check"]),
    # ---- serialisation / functional (#604-#610) -------------------------- #
    604: ("msgspec", "fast-serde",
          "Ultra-fast JSON/MessagePack serialisation with typed structs.",
          ["serde_plan", "schema_migration_plan"]),
    605: ("orjson", "fast-serde",
          "Fastest JSON library for Python with strict defaults.",
          ["serde_plan"]),
    606: ("cattrs", "fast-serde",
          "Structured conversion between attrs classes and plain data.",
          ["serde_plan", "schema_migration_plan"]),
    607: ("attrs", "fast-serde",
          "Class definitions with generated methods and validators.",
          ["schema_migration_plan", "serde_plan"]),
    608: ("returns", "fast-serde",
          "Railway-oriented Result/Option types for Python.",
          ["serde_plan"]),
    609: ("toolz", "fast-serde",
          "Functional utilities: curry, compose and streaming transforms.",
          ["table_transform_plan"]),
    610: ("more-itertools", "fast-serde",
          "Extended iteration recipes beyond the standard library.",
          ["table_transform_plan"]),
}

DONE_WAVES: Tuple[int, ...] = (1, 2, 3, 4, 5, 6, 7, 8, 9)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {
    1: (161, 210), 2: (211, 260), 3: (261, 310), 4: (311, 360),
    5: (361, 410), 6: (411, 460), 7: (461, 510), 8: (511, 560),
    9: (561, 610),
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
