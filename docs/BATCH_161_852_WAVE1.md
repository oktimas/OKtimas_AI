# Batch #161-#852 — Wave 1: sandbox, container build, rules, workflows, CI

> Hassan ki teesri list (#161–#852, 692 repos) ka **pehla wave**.
> Measured: 2026-12-06. Numbers sirf audit se aate hain — hawa se nahi.

## 1. List: exact source of truth

| | |
|---|---|
| File | `brain/data/empire_user_list_161_852.txt` |
| Loader | `brain/user_batch_161_852.py` |
| Rows | **692** (numbers 161–852, complete, 0 gaps) |
| Duplicate slugs | **0** |
| Format | `num\|owner/repo\|Name` — append-only, never renumbered |

Numbers kabhi rename nahi hote. #221 is list mein **VoltAgent** hai, jabke
purani #221–#860 list mein **Starship** tha — is liye dono lists alag modules
mein rehti hain (`user_batch_221_860.py` vs `user_batch_161_852.py`) aur
`overlap_report()` har repo ka honest status deta hai.

### Overlap audit (measured, 2026-12-06)

| State | Repos | Meaning |
|---|---:|---|
| `integrated-full` | 52 | pehle se module + manifest row maujood |
| `canonical-pending` | 3 | list mein hai, module nahi (swagger-ui, scikit-image, amass) |
| `known-elsewhere` | 59 | kisi doosri user list mein hai, built nahi |
| `new` | **578** | bilkul naya |
| **Total** | **692** | gate **GREEN** |

**Duplicate kaam nahi hua:** 52 repos jo pehle se integrated thay (earthly,
rundeck, self-refine, rStar, lumos, …) un ko skip kiya gaya — sirf unke
existing modules reuse hue.

## 2. Wave 1 scope (#161–#210, 50 repos)

| Domain | Repos | Kya karta hai |
|---|---|---|
| `sandbox-runtime` | 4 | SWE-ReX, llm-sandbox, Cloudflare Agents, container-use — isolated execution planning |
| `container-build` | 9 | Dagger, Earthly, Nixpacks, pack, Railpack, ko, Jib, Distroless, Kaniko — image build/reproducibility |
| `rule-engine` | 10 | Drools, GoRules Zen, json-rules-engine, Easy Rules, business-rules, CEL (spec/go/rust), JsonLogic, Durable Rules |
| `workflow-orchestration` | 17 | Camunda, Flowable, jBPM, Activiti, Conductor, Cadence, Hatchet, Restate, DBOS, Inngest, Trigger.dev, DolphinScheduler, Maestro, Activepieces, Sim, Coze ×2 |
| `cicd-pipeline` | 10 | StackStorm, Rundeck, Semaphore, AWX, Jenkins, Concourse, Harness/Drone, Tekton, Buildkite |
| **Total** | **50** | 48 naye + 2 reuse (earthly, rundeck) |

## 3. Naye ops (19) — purane 358 se reuse alag

Har domain apne ops laata hai. **Naam collision par purana op jeetta hai**
(`setdefault`), is liye kuch naye ops namespaced hain:

| Naya op | Kyun namespaced | Purana op kahan |
|---|---|---|
| `container_image_plan` | `image_plan` media/pixels ka hai (`media_impl`) | media pipeline |
| `rule_match` | `rule_eval` secops detection-log ka hai (`secops_impl`) | log rules |

Baqi 17 ops naye hain: `sandbox_plan`, `isolation_check`, `exec_plan`,
`mount_policy`, `egress_policy`, `layer_audit`, `repro_build_plan`,
`image_size_budget`, `decision_table`, `cel_expr`, `policy_matrix`,
`durable_exec_plan`, `saga_plan`, `signal_wait_plan`, `orchestration_check`,
`pipeline_plan`, `runner_matrix`, `gate_policy`.

## 4. Safety design (Trust Core ke andar)

Ye layer **kuch execute nahi karti** — sirf plan/calculate/audit karti hai jo
caller deta hai. Har function data return karta hai, action nahi:

- **`sandbox_plan`** — least-privilege: sab se kamzor sandbox jo needs poori kare.
  **Untrusted code kabhi `process` tier nahi paata** (isolation ≥ 3 hard floor).
- **`isolation_check`** — privileged, root user, host network, `:latest` tag,
  dangerous capabilities, credential mounts, root mounts — sab flag karta hai.
- **`mount_policy`** — read-only default; `/root`, drive root aur `~/.ssh` refuse.
- **`egress_policy`** — allow-list; `*`, loopback aur `.internal` risky mark.
- **`cel_expr`** — expression **kabhi execute nahi hota**, sirf static audit.
- **`gate_policy`** — fail par block; advisory mode sirf warn.

## 5. Kahan hai

| Cheez | File |
|---|---|
| Domain/op vocabulary | `brain/domains_161_852.py` |
| Implementations | `brain/batch161_impl.py` |
| Curated repo table | `brain/specs_161_852.py` |
| Manifest seeder | `scripts/seed_batch_161_852_specs.py` |
| Audit (size/licence/clone) | `scripts/audit_batch_161_852.py` |
| Clone (disk-safe) | `scripts/clone_batch_161_852.py` |
| Tests | `tests/test_batch_161_852_wave1.py` |
| Generated modules | `brain/empire_<slug>_integration.py` × 48 |

## 6. Saboot (measured)

```
list rows            692 / 692        gate GREEN
manifest            1101 rows         drift 0 (canon == manifest)
ops audit           6631 / 6631       100.0%  (0 failures)
wave-1 tests           43 / 43         OK
regression tests       65 / 65         OK (empire 550 + batch 221-860)
registered tools     5049 total        1106 empire tools
```

Har naye repo par: manifest row + importable module + registry tool + `demo`
callable. Module contract wahi hai jo baqi empire programme ka hai
(`is_*_available`, `*_get_info`, `*_memory_add`, `*_memory_search`, `*_run`).

## 7. Licence policy

Licence **GitHub API se verified** hai `brain/data/empire_batch_161_852_audit.json`
mein, aur manifest row usi verdict ko carry karta hai. Jo repo GitHub par
licence nahi deta wo `NONE`/`NOASSERTION` rehta hai — **guess nahi kiya jata**.

**Upstream code copy nahi hua.** Har op upstream ke documented contract
(paper / public API / config schema) ka house implementation hai, pure stdlib,
offline. Attribution har generated module ke header mein hai.

## 8. Clone policy (honest disk reality)

Measured 2026-12-06: 692 repos GitHub par **~203 GB** report karte hain, jabke
`D:` par sirf **~15 GB** free tha. Is liye:

- `git clone --filter=blob:limit=1m` → **code poora**, bade blobs (datasets,
  checkpoints, media) skip. Har repo readable rehta hai integration ke liye.
- Chhote repos pehle (`--filter` plan size ke hisaab se sort hota hai).
- Disk guard: 3 GB se neeche aate hi run ruk jaata hai, resume-able.
- Har clone ka record: `D:\OKTIMAS_REPOS\batch_161_852_clone_manifest.json`.

## 9. Aage kya (baqi 642 repos)

| Wave | Range | Domain focus |
|---|---|---|
| 2 | #211–#260 | agent frameworks (Rig, Swarms, LangChainGo, Genkit, Spring AI, Koog, AgentVerse, ChatDev, XAgent, Lumos, ReWOO, LLMCompiler, rStar, Self-Refine, Agentless, AutoCodeRover) |
| 3 | #261–#310 | MCP servers + OpenAPI/GraphQL/AsyncAPI tooling |
| 4 | #311–#360 | vector search + fintech + payments |
| 5 | #361–#410 | blockchain + smart contracts |
| 6 | #411–#460 | education + bioinformatics |
| 7 | #461–#510 | protein/omics + computer vision |
| 8 | #511–#560 | speech + data-viz + UI systems |
| 9 | #561–#610 | markdown/templating + data/CLI tools |
| 10 | #611–#660 | async runtimes + theorem proving + HPC |
| 11 | #661–#710 | MLOps + carbon/sustainability + humanitarian |
| 12 | #711–#760 | compliance + security + adversarial ML |
| 13 | #761–#810 | PDF/docs + robotics + simulation |
| 14 | #811–#852 | scientific computing + geospatial |

## 10. Mission progress (honest)

| Milestone | Value |
|---|---|
| Third list integrated | **50 / 692 = 7.2%** (wave 1) |
| Third list covered (module+manifest) | 48 new + 2 reused = **50** |
| Whole Empire programme | **1101 repos**, 6631 ops, 100% op audit |
| Tools available to the agent | **5049** |
| Duplicate integrations created | **0** |

Wave 1 done. Wave 2 (#211–#260, agent frameworks) agla hai.

---

_Updated 2026-12-06. Har number audit se aaya hai: `scripts/audit_empire_ops.py`,
`scripts/seed_batch_161_852_specs.py --dry-run`, `tests/test_batch_161_852_wave1.py`._
