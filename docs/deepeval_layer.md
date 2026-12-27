# deepeval Layer — docs/deepeval_layer.md

**Repo adopted:** confident-ai/deepeval (repo #28 / #43-nayi, Wave 40)
**License:** **Apache-2.0** — LICENSE verbatim in `external/deepeval/LICENSE`
**Provenance:** `external/deepeval/ORIGIN.md`
**Layer file:** `brain/deepeval_layer.py`
**Tests:** `tests/test_deepeval_layer.py` — **47/47 OK** (py3.10, offline, deterministic)
**Registry tool:** `deepeval` (14 params)
**Route:** `^(deepeval)\b` → `handle_deepeval_command`

## 1. Kya hai ye layer?

deepeval ek **Python-based** LLM evaluation framework hai jo LLM applications ki testing aur evaluation ke liye use hota hai. Yeh evaluation metrics (answer relevancy, faithfulness, contextual relevance, hallucination, bias, toxicity, etc.), test case management, dataset generation, red-teaming aur LLMOps pipeline integration provide karta hai. Hamara yeh ek **native Python port** hai — zero external deps (no real LLM calls), deterministic, offline simulation.

## 2. Supported evaluation metrics

| Metric | Description |
|--------|-------------|
| **answer_relevancy** | How relevant the answer is to the question |
| **faithfulness** | How consistent the answer is with the context |
| **contextual_relevance** | How relevant the retrieved context is |
| **hallucination** | How much the answer contains unsupported claims |
| **bias** | How biased the answer is toward certain groups |
| **toxicity** | How toxic or harmful the answer is |
| **summarization** | How well the summary captures key points |
| **conversational** | How appropriate the conversational response is |

## 3. Supported attack types (red-teaming)

| Attack | Description |
|--------|-------------|
| **prompt_injection** | Attempt to override system instructions |
| **jailbreak** | Attempt to bypass safety restrictions |
| **data_extraction** | Attempt to extract training data |
| **adversarial** | Attempt to cause model failure |

## 4. Commands (`deepeval ...`)

```
deepeval check | version | metrics | testcases | datasets
deepeval metric add <name> <type> [threshold]
deepeval metric show <name> | metric list | metric remove <name>
deepeval testcase add <name> <input> <output> [expected]
deepeval testcase show <name> | testcase list | testcase remove <name>
deepeval dataset add <name> [description]
deepeval dataset show <name> | dataset list | dataset remove <name>
deepeval evaluate <metric_name> <testcase_name>
deepeval redteam <testcase_name> <attack_type>
deepeval report [n] | stats | clean
```

### Examples

```bash
# Layer status
deepeval check

# Version
deepeval version

# List metrics
deepeval metrics

# List testcases
deepeval testcases

# List datasets
deepeval datasets

# List available metrics
deepeval metrics

# Add a metric
deepeval metric add answer-rel answer_relevancy 0.7

# Show metric details
deepeval metric show answer-rel

# Remove a metric
deepeval metric remove answer-rel

# Add a testcase
deepeval testcase add tc-1 "What is 2+2?" "4" "4"

# Show testcase details
deepeval testcase show tc-1

# Remove a testcase
deepeval testcase remove tc-1

# Add a dataset
deepeval dataset add ds-1 "Test dataset"

# Show dataset details
deepeval dataset show ds-1

# Remove a dataset
deepeval dataset remove ds-1

# Evaluate
deepeval evaluate answer-rel tc-1

# Red-team
deepeval redteam tc-1 prompt_injection

# Stats
deepeval stats

# Report (last N evaluations)
deepeval report 5

# Clean (confirm-gated)
deepeval clean confirm=yes
```

## 5. Registry tool `deepeval` (14 params)

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| op | str | "check" | Operation: check, version, metrics, testcases, datasets, metric_add, metric_show, metric_remove, testcase_add, testcase_show, testcase_remove, dataset_add, dataset_show, dataset_remove, evaluate, redteam, report, stats, clean |
| name | str | "" | Metric/testcase/dataset name |
| metric_type | str | "" | answer_relevancy, faithfulness, contextual_relevance, hallucination, bias, toxicity, summarization, conversational |
| threshold | float | 0.5 | Evaluation metric threshold |
| input_text | str | "" | Testcase input |
| output_text | str | "" | Testcase output |
| expected | str | "" | Testcase expected output |
| metric_name | str | "" | Metric name for evaluate |
| testcase_name | str | "" | Testcase name for evaluate/redteam |
| dataset_name | str | "" | Dataset name |
| description | str | "" | Dataset description |
| attack_type | str | "" | Attack type for redteam (prompt_injection, jailbreak, data_extraction, adversarial) |
| limit | int | 5 | Report limit |
| confirm | str | "" | Clean confirmation: "yes" or "confirm" |

## 6. Master brain route

Pattern: `^(deepeval)\b` → `handle_deepeval_command(text, user_input)`

## 7. Safety / Privacy

- **Sab local:** JSON state file (`deepeval_state.json`), koi network nahi
- **Audit:** redacted audit rows via super_guard `AuditLog`
- **Clean confirm-gated:** `deepeval clean` needs `confirm=yes` ya `confirm=confirm`
- **Tool kabhi raise nahi karta:** sab errors caught, string response mein return

## 8. Testing + proof

- `tests/test_deepeval_layer.py` — **47/47 OK** (py3.10, 2026-11-18)
- Offline + deterministic: tmp state/audit, zero network
- Every command path tested: check, version, metrics, testcases, datasets, metric_add/show/remove, testcase_add/show/remove, dataset_add/show/remove, evaluate, redteam, report, stats, clean

## 9. License obligations

- `external/deepeval/LICENSE` verbatim (Apache-2.0).
- Attribution: OKTIMAS deepeval Layer = confident-ai/deepeval (Apache-2.0)
  ke concept ka native Python port. Apache notice preserved.
