"""repo911 #12 — awesome-ai-devtools.

Upstream : https://github.com/jamesmurdza/awesome-ai-devtools
Category : ai-llm-index
Tier     : declaration only — all behaviour lives in brain/repo911_core.py
Gate     : every upstream read needs approved=True; no LLM call, no network

Migrated from the 2026-12-07 legacy card by scripts/repo911_migrate_legacy.py
(licence evidence preserved verbatim from that card).
"""

from brain.repo911_core import adapter as _adapter

NUMBER = 12
LABEL = 'awesome-ai-devtools'
SLUG = 'jamesmurdza__awesome-ai-devtools'
REPO = 'https://github.com/jamesmurdza/awesome-ai-devtools'
CATEGORY = 'ai-llm-index'

_A = _adapter(
    NUMBER,
    license='UNKNOWN',
    license_note='compatible',
    style='auto',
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
