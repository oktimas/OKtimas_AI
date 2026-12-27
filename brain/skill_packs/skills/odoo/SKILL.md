---
name: odoo
description: "Odoo reference integration: discover and log Odoo records/notes through OKTIMAS memory and empire kernel action log."
keywords: [odoo, erp, crm, business, apps, management, odoo-apps]
allowed-tools: [odoo_memory_add, odoo_memory_search, odoo_record_output, odoo_get_info]
---

# Odoo Playbook

## Purpose
Expose Odoo (https://github.com/odoo/odoo) as a discoverable OKTIMAS capability.

## License
Odoo Community Edition is AGPL-3.0 (strong copyleft). GitHub API reports NOASSERTION.
No Odoo source is copied or vendored. Full ERP/CRM functionality requires running odoo/odoo separately.

## Usage
- `odoo_get_info()` — integration metadata (repo, license, capabilities)
- `odoo_memory_add(text, namespace)` — store an Odoo note/record in OKTIMAS memory
- `odoo_memory_search(query, namespace, k)` — search stored Odoo records
- `odoo_record_output(agent_label, task, output)` — log Odoo action to empire kernel