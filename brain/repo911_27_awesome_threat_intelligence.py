"""repo911 #27 — awesome-threat-intelligence.

Upstream : https://github.com/hslatman/awesome-threat-intelligence
Category : security
Tier     : declaration only — all behaviour lives in brain/repo911_core.py
Gate     : every upstream read needs approved=True; no LLM call, no network

Migrated from the 2026-12-07 legacy card by scripts/repo911_migrate_legacy.py
(licence evidence preserved verbatim from that card).
"""

from brain.repo911_core import adapter as _adapter

NUMBER = 27
LABEL = 'awesome-threat-intelligence'
SLUG = 'hslatman__awesome-threat-intelligence'
REPO = 'https://github.com/hslatman/awesome-threat-intelligence'
CATEGORY = 'security'

_A = _adapter(
    NUMBER,
    license='Apache-2.0',
    license_note='Apache-2.0 compatible; data-index adapter',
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
