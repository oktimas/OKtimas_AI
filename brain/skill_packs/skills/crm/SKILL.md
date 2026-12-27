---
name: crm
description: "Frappe CRM reference integration: discover and log CRM records/notes through OKTIMAS memory and empire kernel action log."
keywords: [crm, frappe, customer, relationship, client, lead, deal, pipeline]
allowed-tools: [crm_memory_add, crm_memory_search, crm_record_output, crm_get_info]
---

# Frappe CRM Playbook

## Purpose
Expose Frappe CRM (https://github.com/frappe/crm) as a discoverable OKTIMAS capability.

## License
GNU AGPL-3.0 (strong copyleft). No Frappe CRM source is copied or vendored.
Full CRM functionality requires running frappe/crm separately.

## Usage
- `crm_get_info()` — integration metadata (repo, license, capabilities)
- `crm_memory_add(text, namespace)` — store a CRM note/record in OKTIMAS memory
- `crm_memory_search(query, namespace, k)` — search stored CRM records
- `crm_record_output(agent_label, task, output)` — log CRM action to empire kernel
