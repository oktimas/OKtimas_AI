---
name: pytrec_eval
description: "pytrec_eval reference integration: Information Retrieval evaluation through OKTIMAS memory and empire kernel action log."
keywords: [pytrec_eval, trec_eval, ir, information-retrieval, evaluation, ndcg, map, precision, recall]
allowed-tools: [pytrec_eval_evaluate, pytrec_eval_memory_add, pytrec_eval_memory_search, pytrec_eval_record_output, pytrec_eval_get_info]
---

# pytrec_eval Playbook

## Purpose
Expose pytrec_eval (https://github.com/cvangysel/pytrec_eval) as a discoverable OKTIMAS capability.

## License
MIT (compatible with OKTIMAS). No pytrec_eval source is copied or vendored.
Install with `pip install pytrec_eval` for real evaluation.

## Usage
- `pytrec_eval_get_info()` — integration metadata (repo, license, capabilities)
- `pytrec_eval_evaluate(qrels, results, metrics)` — evaluate IR results via pytrec_eval
- `pytrec_eval_memory_add(text, namespace)` — store an evaluation note in OKTIMAS memory
- `pytrec_eval_memory_search(query, namespace, k)` — search stored notes
- `pytrec_eval_record_output(agent_label, task, output)` — log action to empire kernel