---
name: espocrm
description: "EspoCRM reference integration: discover and log CRM records/notes through OKTIMAS memory and empire kernel action log."
keywords: [espocrm, crm, customer, relationship, client, lead, deal, pipeline]
allowed-tools: [espocrm_memory_add, espocrm_memory_search, espocrm_record_output, espocrm_get_info]
---

# EspoCRM Playbook

## Purpose
Expose EspoCRM (https://github.com/espocrm/espocrm) as a discoverable OKTIMAS capability.

## License
GNU AGPL-3.0 (strong copyleft). No EspoCRM source is copied or vendored.
Full CRM functionality requires running espocrm/espocrm separately.

## Usage
- `espocrm_get_info()` — integration metadata (repo, license, capabilities)
- `espocrm_memory_add(text, namespace)` — store a CRM note/record in OKTIMAS memory
- `espocrm_memory_search(query, namespace, k)` — search stored CRM records
- `espocrm_record_output(agent_label, task, output)` — log CRM action to empire kernel
