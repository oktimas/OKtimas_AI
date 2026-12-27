---
name: ranx
description: "ranx reference integration: ranking evaluation, comparison, and fusion through OKTIMAS memory and empire kernel action log."
keywords: [ranx, ranking, evaluation, metrics, ndcg, precision, map, mrr, information-retrieval, recommender]
allowed-tools: [ranx_evaluate, ranx_memory_add, ranx_memory_search, ranx_record_output, ranx_get_info]
---

# ranx Playbook

## Purpose
Expose ranx (https://github.com/AmenRa/ranx) as a discoverable OKTIMAS capability.

## License
MIT (compatible with OKTIMAS). No ranx source is copied or vendored.
ranx is used as an optional dependency; install with `pip install ranx` for real evaluation.

## Usage
- `ranx_get_info()` — integration metadata (repo, license, capabilities)
- `ranx_evaluate(qrels, results, metrics)` — evaluate ranking results via ranx (reference mode if not installed)
- `ranx_memory_add(text, namespace)` — store an evaluation note in OKTIMAS memory
- `ranx_memory_search(query, namespace, k)` — search stored notes
- `ranx_record_output(agent_label, task, output)` — log action to empire kernel