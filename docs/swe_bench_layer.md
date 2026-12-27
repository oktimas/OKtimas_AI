# SWE-Bench Layer v1.0 — (repo #15 / #5-nayi)

`brain/swe_bench_layer.py` — SWE task evaluation harness ka native
Python port: [SWE-bench/SWE-bench](https://github.com/swe-bench/swe-bench)
(**MIT**; LICENSE verbatim `external/swe_bench/LICENSE`,
provenance `external/swe_bench/ORIGIN.md`). Deterministic, **zero
network** unless user injects a test runner.

## Kya milta hai

| Block | Kya |
|---|---|
| **Instances** | add/show/list/remove SWE task instances (repo, base_commit, problem_statement, test_patch) |
| **Test specs** | FAIL_TO_PASS + PASS_TO_PASS test lists per instance |
| **Patch apply** | dry-run `git apply --check` simulation (no file write) |
| **Run instance** | execute test commands, capture pass/fail per test |
| **Run all** | aggregate evaluation report (pass rate, resolved rate) |
| **Housekeeping** | runs keep-200 prune, `clean` (confirm=yes), report/stats/check views |

## Safety / privacy

- Sab local JSON state + audit jsonl (`OKTIMAS_SWEE_BENCH_AUDIT_LOG`).
- **Koi network call nahi** unless user injects test runner.
- Patch apply is dry-run only — no files modified.
- Problem statements redacted at write time; audit rows redacted.
- `clean` confirm-gated; instances/specs preserved on clean.

## Commands (`swe_bench ...` / `swe ...` / `sweb ...`)

| Command | Kya |
|---|---|
| `swe_bench check` / `version` | status / v1.0.0 |
| `swe_bench instances` | list all instances |
| `swe_bench instance add <id> <repo> <base_commit> [problem] [patch]` | add task instance |
| `swe_bench instance show <id>` / `remove <id>` | instance management |
| `swe_bench tests add <id> <ftp> <ptp>` | add test spec (comma-separated) |
| `swe_bench tests show <id>` | show test spec |
| `swe_bench run <id> [test_cmd]` | run single instance evaluation |
| `swe_bench run_all [test_cmd]` | run all instances, aggregate report |
| `swe_bench report [n]` / `stats` | last runs / aggregate JSON |
| `swe_bench clean` | DRY-RUN par phir `confirm=yes` |

## Agent integration

```python
from brain.swe_bench_layer import instance_add, tests_add, run_instance, run_all

instance_add("django-1", "django/django", "abc123", "Fix admin widget crash")
tests_add("django-1", "test_admin_widget,test_form_clean", "test_admin_base")
res = run_instance("django-1", "pytest")
rep = run_all("pytest")
```

## Tests + proof

- `tests/test_swe_bench_layer.py` — **44/44 OK** (2026-11-14, py3.10).
- Registry tool `swe_bench` (11 params) — wired; master_brain route
  `^(swe_bench\|swe\|sweb)\b`.
- Demo: instance add, test spec, run evaluation, run_all aggregate — all work.
- Docs: `docs/swe_bench_layer.md`.

## License obligations

- `external/swe_bench/LICENSE` verbatim (MIT).
- Attribution: OKTIMAS SWE-Bench Layer = SWE-bench/SWE-bench (MIT)
  ke concept ka native Python port. MIT notice preserved.
