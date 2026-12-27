"""repo911 #9 — Awesome-LLM-Inference.

Upstream : https://github.com/DefTruth/Awesome-LLM-Inference
Category : ai-llm-index
Tier     : declaration only — all behaviour lives in brain/repo911_core.py
Gate     : every upstream read needs approved=True; no LLM call, no network

Migrated from the 2026-12-07 legacy card by scripts/repo911_migrate_legacy.py
(licence evidence preserved verbatim from that card).
"""

from brain.repo911_core import adapter as _adapter

NUMBER = 9
LABEL = 'Awesome-LLM-Inference'
SLUG = 'deftruth__awesome-llm-inference'
REPO = 'https://github.com/DefTruth/Awesome-LLM-Inference'
CATEGORY = 'ai-llm-index'

_A = _adapter(
    NUMBER,
    license='GPL-3.0',
    license_note='GPL copyleft: data-index adapter only, no upstream code copied',
    style='index',
)

info = _A.info
tool_info = _A.tool_info
catalog_approved = _A.catalog_approved
tool_catalog = _A.tool_catalog
readme_approved = _A.readme_approved
tool_readme = _A.tool_readme
search_approved = _A.search_approved
tool_search = _A.tool_search
probe_approved = _A.probe_approved
tool_probe = _A.tool_probe
