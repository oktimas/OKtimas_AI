"""Domain + op vocabulary for batch #161-#852 — wave 9 (#561-#610).

Wave 9 is the *text and data plumbing* layer of Hassan's third list:

    markdown-render  remark, markdown-it, marked, MDX, Python-Markdown, mistune
    templating       Jinja, Handlebars, Liquid, Nunjucks, Tera
    scaffolding      Cookiecutter, Copier, Yeoman, Hygen
    config-format    PyYAML, js-yaml, jsonschema
    data-cli         gojq, jaq, yq, fx, jless, dasel, Miller, csvkit, xsv,
                     VisiData, q, sqlite-utils, Datasette
    database-cli     pgcli, mycli, litecli, usql, Harlequin
    fast-serde       msgspec, orjson, cattrs, attrs, returns, toolz,
                     more-itertools, boltons

Also included are the last two UI systems that opened this wave (#561 Magic UI,
#562 Refine) plus #563-#567 which are admin/layout tooling, so the numbering
stays exactly as the user gave it.

Merged with `setdefault`; `templating`, `data-pipeline`, `cli-tools` and
`serialization` vocabulary is reused.
"""
from __future__ import annotations

from typing import Dict, List

DOMAIN_OPS: Dict[str, List[str]] = {
    "markdown-render": ["md_render_plan", "md_ast_audit", "md_safety_check"],
    "templating": ["template_plan", "template_safety_audit", "scaffold_plan"],
    "scaffolding": ["project_scaffold_plan", "template_var_plan"],
    "config-format": ["config_validate", "schema_diff_plan", "yaml_risk_check"],
    "data-cli": ["query_plan_cli", "csv_profile", "json_query_plan",
                 "table_transform_plan"],
    "database-cli": ["db_session_plan", "query_safety_check"],
    "fast-serde": ["serde_plan", "schema_migration_plan"],
}

OP_IMPL: Dict[str, str] = {
    # markdown-render
    "md_render_plan": "batch561_impl:md_render_plan",
    "md_ast_audit": "batch561_impl:md_ast_audit",
    "md_safety_check": "batch561_impl:md_safety_check",
    # templating
    "template_plan": "batch561_impl:template_plan",
    "template_safety_audit": "batch561_impl:template_safety_audit",
    "scaffold_plan": "batch561_impl:scaffold_plan",
    # scaffolding
    "project_scaffold_plan": "batch561_impl:project_scaffold_plan",
    "template_var_plan": "batch561_impl:template_var_plan",
    # config-format
    "config_validate": "batch561_impl:config_validate",
    "schema_diff_plan": "batch561_impl:schema_diff_plan",
    "yaml_risk_check": "batch561_impl:yaml_risk_check",
    # data-cli
    "query_plan_cli": "batch561_impl:query_plan_cli",
    "csv_profile": "batch561_impl:csv_profile",
    "json_query_plan": "batch561_impl:json_query_plan",
    "table_transform_plan": "batch561_impl:table_transform_plan",
    # database-cli
    "db_session_plan": "batch561_impl:db_session_plan",
    "query_safety_check": "batch561_impl:query_safety_check",
    # fast-serde
    "serde_plan": "batch561_impl:serde_plan",
    "schema_migration_plan": "batch561_impl:schema_migration_plan",
}

OP_PARAMS: Dict[str, List[str]] = {
    "md_render_plan": ["source", "flavor", "target"],
    "md_ast_audit": ["source"],
    "md_safety_check": ["source", "allow_html"],
    "template_plan": ["fields", "engine", "autoescape"],
    "template_safety_audit": ["source", "engine"],
    "scaffold_plan": ["template", "variables", "files"],
    "project_scaffold_plan": ["kind", "language", "tests"],
    "template_var_plan": ["variables", "template"],
    "config_validate": ["config", "schema"],
    "schema_diff_plan": ["old_schema", "new_schema"],
    "yaml_risk_check": ["source"],
    "query_plan_cli": ["tool", "query", "input_size_mb"],
    "csv_profile": ["columns", "rows", "delimiter"],
    "json_query_plan": ["query", "documents"],
    "table_transform_plan": ["operations", "rows"],
    "db_session_plan": ["driver", "database", "read_only"],
    "query_safety_check": ["sql", "read_only"],
    "serde_plan": ["records", "format", "schema"],
    "schema_migration_plan": ["fields", "direction"],
}

__all__ = ["DOMAIN_OPS", "OP_IMPL", "OP_PARAMS"]
