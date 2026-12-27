---
name: suitecrm
description: "SuiteCRM reference integration: discover and log CRM records/notes through OKTIMAS memory and empire kernel action log."
keywords: [suitecrm, crm, customer, relationship, client, lead, deal, pipeline, accounts, contacts, cases, opportunities]
allowed-tools: [suitecrm_memory_add, suitecrm_memory_search, suitecrm_record_output, suitecrm_get_info]
---

# SuiteCRM Playbook

## Purpose
Expose SuiteCRM (https://github.com/SuiteCRM/SuiteCRM) as a discoverable OKTIMAS capability.

## License
GNU AGPL-3.0 (strong copyleft). No SuiteCRM source is copied or vendored.
Full CRM functionality requires running SuiteCRM/SuiteCRM separately.

## Usage
- `suitecrm_get_info()` — integration metadata (repo, license, capabilities)
- `suitecrm_memory_add(text, namespace)` — store a CRM note/record in OKTIMAS memory
- `suitecrm_memory_search(query, namespace, k)` — search stored CRM records
- `suitecrm_record_output(agent_label, task, output)` — log CRM action to empire kernel