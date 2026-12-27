"""repo911 #6 — best-of-python.

Upstream : https://github.com/ml-tooling/best-of-python
Category : uncategorised
Tier     : declaration only — all behaviour lives in brain/repo911_core.py
Gate     : every upstream read needs approved=True; no LLM call, no network

Migrated from the 2026-12-07 legacy card by scripts/repo911_migrate_legacy.py
(licence evidence preserved verbatim from that card).
"""

from brain.repo911_core import adapter as _adapter

NUMBER = 6
LABEL = 'best-of-python'
SLUG = 'ml-tooling__best-of-python'
REPO = 'https://github.com/ml-tooling/best-of-python'
CATEGORY = 'uncategorised'

_A = _adapter(
    NUMBER,
    license='CC-BY-SA-4.0',
    license_note='CC-BY-SA: data-index adapter, attribution kept',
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
