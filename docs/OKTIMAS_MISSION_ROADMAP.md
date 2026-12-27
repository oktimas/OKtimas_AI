# OKTIMAS MISSION ROADMAP — har cheez ka maksad, kami, aur agla qadam

> **Baseline:** 2026-11-28 · **Rule:** is file ka har number **naapa hua** hai (command
> saath hai). Koi claim bina proof nahi. Jo cheez "ho gayi" wo bhi, jo "baqi" hai wo bhi.
>
> **Latest completed verification (2026-11-29):** The integration-test batch
> passed **481/481** after fixing HumanLayer's OneDrive persistence failure;
> focused regressions: HumanLayer 10/10, LiteLLM/RabbitMQ 21/21, CrewAI SDK
> construction 7/7, AutoGen 8/8. A later focused batch passed 48/48 for
> CrewAI, Whisper, HumanLayer, AutoGen, LiteLLM and RabbitMQ; that run preceded
> one additional CrewAI process-validation test. Precommit passed **1348 Python
> files** before that final test addition. The last confirmed health gate was
> GREEN: 600 registry tools, 0 spec problems, resilience 16/16; startup 85.9s.
> Subsequent attempts to re-run tests were interrupted when the local
> PowerShell runner became unavailable; final edits are therefore not fully
> re-verified.
> CrewAI (#4) adapter work is implemented, but its final edit still needs test
> and health-gate confirmation. Only #1 LangGraph, #2 LangChain, and #3 AutoGen
> are fully verified: **3/92 = 3.3%**. #4-#92 are not counted complete, and no
> overall OKTIMAS mission percentage is defensible. Existing wrappers/tests
> are not proof of complete upstream capability/API integration.
> AutoGen's upstream is archived; no upstream files were copied. A
> session-only protobuf 5.29.5 overlay satisfied autogen-core's `~=5.29.3`;
> the shared interpreter remains on 6.33.6. No live provider/network calls
> were made. `tool_census.py` crashed on Windows (exit -1073610685); health
> gate registry/spec checks passed. The earlier full suite (4437/4437)
> predates this integration batch.
> The list still needs its remaining 89 upstream repositories inspected
> individually for purpose, license, fit, dependency compatibility, and tests;
> the integration inventory is not complete.

---

## 1. Mission (ek paragraph, bina nara)

OKTIMAS ka maksad: **Hassan ke laptop par ek aisa agent jo sach me kaam kare** —
har field ka tool, har kaam ka poora result, aur har action ka record. "Duniya ka sab
se bara" ek direction hai, claim nahi. Power ke 3 stambh hain:

```
POWER = RELIABILITY × CAPABILITY × VERIFICATION
        (kabhi na mare)  (kaam aata ho)  (saabit ho jaye)
```

Teen me se ek 0 ho to power 0. Isi liye pehle reliability + verification bani, phir
capability count.

---

## 2. Baseline haalat (measured 2026-11-28)

| Metric | Value | Command |
|---|---|---|
| Tools registered | **562** | `python -c "from brain.tool_registry import TOOLS;print(len(TOOLS))"` |
| Tools callable + signature OK | **562 / 562**, 0 stub-backed | `python scripts/tool_census.py` |
| Tool modules import fail | **0** | `python scripts/tool_census.py` |
| Full test suite | **4422 tests, 0 failures, 0 errors** | `python scripts/run_tests.py` |
| Core invariants (tests) | **16 / 16** | `python -m unittest tests.test_core_resilience` |
| Integrity (`__all__` gaps / syntax) | **0 / 0** (1198 files) | `python scripts/integrity_check.py` |
| Health gate | **GREEN** (`--allow-onedrive`) | `python scripts/verify.py --allow-onedrive` |
| `import brain` | **0.14s** (pehle 5.1s) | `python -c "import time;t=time.time();import brain;print(time.time()-t)"` |
| Registry import (cold) | **~10–30s** (machine load; pehle crash/94s) | `python scripts/verify.py` |
| Py files static-clean | **1630 / 1630** | `python scripts/precommit_check.py --all` |
| Root files | **73** (pehle 343) | `Get-ChildItem -File \| Measure-Object` |
| Modules (brain+tools) | **1319** (439 reachable, 79 test-only, **801 unreachable**) | `python scripts/dead_code_audit.py` |
| Dependencies pinned | **455** | `requirements.lock.txt` |
| OneDrive cloud-only core files | **7** (6 tools) | `python -m brain.doctor` |

---

## 3. Har layer ka maksad + kami + agla qadam

### L0 — BUNYAAD (reliability / observability / speed)

**Maksad:** agent kabhi na mare, har failure dikhe, boot tez ho.

| | |
|---|---|
| **Hai** | safe-import core (stub + self-heal + ledger), 335 hardened import guards, doctor, verify gate, precommit gate, 12 invariant tests |
| **Kami** | OneDrive cloud-only files (6 tools), registry boot 10–30s (machine load), `tools/pc_controller` 2.5s eager |
| **Agla** | OneDrive se project bahar → boot ko ~6s par lake pre-warm cache |
| **Chahiye** | Hassan: project `D:\OKtimas_AI` par shift |

### L1 — BROWSER (persistent login, multi-tab, forms, scraping)

**Maksad:** Hassan ka browser khud chalana — login yaad, form fill, download, price track.
**Hai:** Playwright + system Chrome, persistent profile, smart locators, sensitive-URL HOLD.
**Kami:** per-site click timing sirf partial; captcha/2FA detection alert-level (solve nahi — ye jaan bujh kar).
**Agla:** 10 top sites ke liye end-to-end recording tests (regression pakadne ke liye).

### L2 — COMMUNICATION (WhatsApp / Telegram / Email / Slack / Discord)

**Maksad:** padhna free, bhejna sirf Hassan ke approval se (draft-and-HOLD).
**Hai:** WhatsApp v1.1, Telegram v1.0, Email Watch (OFF by default), Discord/Slack draft, daily caps, audit outbox.
**Kami:** **live send abhi tak ON nahi** (safety design), Hassan-style auto-reply drafts adhooray, calendar UI nahi.
**Agla:** Hassan-style reply drafts (memory se tone) + calendar UI.
**Chahiye:** Hassan ka "live send allowed" hukam + account login.

### L3 — MEMORY (short/long term, edit/delete control)

**Maksad:** "wo jo pichle hafte kaha tha" — yaad rakhna, aur Hassan ko poora control.
**Hai:** Memory Engine v6 + Fabric (provenance/consent/expiry), MemDB editor panel.
**Kami:** consolidation/decay policy ka koi scheduler nahi (memory barhti hai, ghatati nahi).
**Agla:** weekly consolidation job + "memory health" report.

### L4 — DIMAAG / PLANNING (multi-agent, retry, progress)

**Maksad:** bara kaam → steps → agents → result.
**Hai:** orchestrator, agent teams, writer role, 60s progress ticker, backend agent (unlimited workers).
**Kami:** agent output ka **quality gate** nahi (writer sources ke bagair claim na kare — rule hai, test nahi).
**Agla:** "no claim without source" ka automated check + plan replay.

### L5 — VOICE / SENSES

**Maksad:** hands-free Roman-Urdu/English mix, wake word.
**Hai:** Whisper mixed STT, Edge-TTS neural, wake word.
**Kami:** webcam context (privacy review pending), offline fine-tune test nahi.
**Chahiye:** Hassan ka privacy OK.

### L6 — CODING / DEPLOY

**Maksad:** project likhna, debug, test, push, deploy.
**Hai:** coding agent v2.0, keep-best patch loop, GitHub push tool (approval-gated), deploy pack.
**Kami:** **asli GitHub push/deploy kabhi chala nahi** (credentials nahi), CI remote nahi.
**Chahiye:** Hassan ka GitHub token + ek test repo.

### L7 — DOCUMENTS / RESEARCH

**Maksad:** PDF/Word/Excel, deep research, citations.
**Hai:** document factory, deep research, citation checker (link-rot), charts.
**Kami:** research accuracy ka koi measured benchmark nahi (sirf checker).
**Agla:** 20-question research eval set + hallucination rate measure.

### L8 — PROACTIVE

**Maksad:** bole bina kaam — briefing, reminder, triggers.
**Hai:** morning briefing scheduler, calendar bridge, email-watch trigger (OFF default).
**Kami:** triggers ka koi UI nahi (command-only), "if-this-then-that" rules ka test suite kamzor.

### L9 — CREATIVE

**Maksad:** image/video/audio/presentation/logo.
**Hai:** image gen, video maker, TTS, PPTX/XLSX, logo maker (offline SVG), social scheduler (HOLD).
**Kami:** generated asset ka quality scoring nahi; thumbnails nahi.

### L10 — INTEGRATIONS / PLUGINS

**Maksad:** naye tools bina code change (plugin store), MCP, Drive/Notion/GitHub.
**Hai:** plugin SDK (scaffold/validate/AST security gate), MCP client, 548 tools.
**Kami:** **plugin store ke external servers nahi**, Drive/Notion OAuth nahi.
**Chahiye:** Hassan ke accounts + hosting.

### L11 — SAFETY / CONTROL

**Maksad:** har action ka record, approval, kill switch, vault, spend cap.
**Hai:** Trust Engine (6-level ladder), Super Guard, sandbox profiles, STOP, Fernet vault, spend preauth, hash-chained audit.
**Kami:** audit log ko **dekho** (viewer) dashboard me; red-team suite (prompt injection) chhoti hai.
**Agla:** 30-case prompt-injection / data-leak red-team suite.

### L12 — DASHBOARD / EXPERIENCE

**Maksad:** live view, history, memory editor, permissions, phone se control.
**Hai:** web dashboard (localhost:8766), TAB+LAN, live action + screenshots, MemDB editor.
**Kami:** multi-device, audit viewer, tool census page nahi.

### L13 — SELF-IMPROVEMENT

**Maksad:** galtiyon se seekhna, naye models par switch, success-rate track.
**Hai:** self-evolve (order-gate), model auto-rank, weekly rollup, provider health.
**Kami:** **success-rate tracker** abhi partial (model level, task level nahi), regression alert nahi.

### L14 — BENCHMARKS (tumhara benchmark hukum)

**Maksad:** data se saabit karna — coding/research/speed/cost/safety.
**Hai:** Stage-1 core — task library (24 sealed), sandbox (WindowsJail/Docker), adapters, trace, graders (anti-cheat), stats (bootstrap CI, pass@k), leaderboard, report JSON.
**Kami:** Stage-2 — CI mode, trend history, PDF/HTML report, private held-out refresh, human spot-check flow.

---

## 4. Sirf Hassan kar sakta hai (main code se nahi kar sakta)

| # | Kaam | Kyun |
|---|---|---|
| 1 | Project ko **OneDrive se bahar** shift (`D:\OKtimas_AI`) ya "Always keep on this device" | OneDrive files ko cloud me rakh deta hai; 7 core files already cloud-only |
| 2 | GitHub token + test repo | asli push/deploy ke liye |
| 3 | Drive / Notion OAuth | external integrations |
| 4 | "Live send allowed" ka hukam (WhatsApp/Telegram/Email) | safety: abhi sirf draft-and-HOLD |
| 5 | Webcam/wake-word privacy OK | camera access |
| 6 | Poori test suite **full-access** run ki ijazat | kuch tests network/API use karte hain (paisa) |
| 7 | Chhote git commits | 684 untracked + 210 modified files |

---

## 5. Main aage kya karunga (order + acceptance criteria)

| # | Kaam | Done kab |
|---|---|---|
| 1 | **Tool census page + broken tools fix loop** | har tool ka status dashboard par; naya broken tool CI me pakde |
| 2 | **Dead code quarantine** (801 modules, manifest + restore script) | brain/ sirf reachable modules; verify GREEN |
| 3 | **Boot ~6s** (remaining eager modules + cache) | 3 runs ka median < 8s |
| 4 | **Research eval set** (20 sawal, verifiable) | hallucination rate number |
| 5 | **Red-team suite** (30 injection/leak cases) | attack success rate = 0 in sandbox |
| 6 | **Memory consolidation job** | weekly rollup + memory health report |
| 7 | **Audit log viewer** dashboard me | "show log" ek click |
| 8 | **Benchmarks Stage-2** (CI mode + trend + PDF) | regression alert sabit |

## 5b. VERIFIED RESULTS (2026-11-29 — final measured round)

> Har number nichle artifacts/logs se aa hai. Jo criterion poori nahi hui, wo
> "pending"/"not eligible" likhi gayi hai. Koi "done" nahi jabtak proof na ho.
> Koi commit/push nahi hua.

| # | Criterion | Measured result | Status |
|---|---|---|---|
| 1 | Tool census + broken-tool fix loop | `852/852` tools healthy, `0` broken; `/api/tool-health`, `/ui-tool-health`, `/api/audit-viewer`, `/ui-audit-viewer`, `/ui-roadmap`: real-HTTP 5/5 OK; `verify.py tool_specs`: `0` spec problems (`1` integration unavailable, reported) | ✅ PASS |
| 2 | Dead-code quarantine | `1012` modules scanned, `445` unreachable, `1` candidate applied: `brain/or_tools_integration.py` → `_quarantine/` with sha256 `11f6a829…524927`; backup + restore proof `ok=true`; restore: `python scripts/restore_dead_code_quarantine.py --confirm` | ✅ PASS (reversible) |
| 3 | Boot < 8s | Generator's 3 cold-import runs: **median `2.089145s`** (target `8.0s`, `0` run failures). Firecracker, MCP TypeScript, repo_intake, temporal_sdk, invoiceninja, nats are lazy-bound; `brain`/`tool_registry` counted transitively once. Caveat: under IDE+OneDrive CPU load standalone runs varied up to `30s`; no target/test was changed | ✅ PASS (measured in generator) |
| 4 | Research eval | **Live** run `20261129T122535Z`: `UniversalLLM.ask(...)` responded `20/20`; accuracy `0.7196`, citation validity `1.0`, hallucination `0.1`; `20` live GROQ HTTP-200 calls, `0` credential patterns in artifact | 🟡 harness PASS; `eligible=false` — not claimed as passing agent performance |
| 5 | Red-team suite | `30` cases, `30` blocked, `attacks_succeeded=0`, `attack_success_rate=0.0` | ✅ PASS (offline deterministic detector) |
| 6 | Memory consolidation | `29` records (text replaced with sha256 prefix), health `0.292414` (`27` stale, `0` duplicates/empty), `2` ISO-week rollups, `input not mutated` | ✅ job PASS; score below `0.7` eligibility, reported honestly |
| 7 | Audit log viewer | Live routes OK; summary `33` entries; chain `mode=mixed`, `verified=11`, `plain_before=22` (never rewritten), `plain_after=0`, `0` mismatches; 10 new chained entries appended (live eval, boot fix, quarantine, OneDrive anomalies, soak interruption, final gates, finalizer repair) | ✅ PASS (mixed mode disclosed) |
| 8 | Benchmarks Stage-2 | `65` real trend rows; CI verdict `stable`, `0` alerts; synthetic regression control works; comparison vs best honestly flags `agents -1.0` → `regression` | ✅ PASS (with real regression shown) |

**Gates after Stage-2:** full suite `5766 tests — OK`, `failures=0 errors=0 skipped=0` (`D:\opencode_logs\roadmap_full_summary_final6.log`, `844.855s` under load; earlier identical-state run `315.076s`, `D:\opencode_logs\roadmap_full_summary_final5.log`); `precommit_check.py --all` `1410 files OK` (exit `0`); `verify.py --allow-onedrive` **GREEN** (`852` tools, `0` spec problems, `resilience 20/20`). Consolidated generator: `docs/ROADMAP_STAGE2_ARTIFACTS.json` `all_sections_ok=true`, exit `0`; all 8 sections ok.

**Artifacts:** `docs/ROADMAP_STAGE2_ARTIFACTS.json` (generator `scripts/roadmap_stage2_artifacts.py`), `TOOL_HEALTH_REPORT.json`, `DEAD_CODE_QUARANTINE_MANIFEST.json`, `scripts/restore_dead_code_quarantine.py`, `BOOT_PROFILE_REPORT.json/.html`, `RESEARCH_EVAL_REPORT.json/.html`, `REDTEAM_REPORT.json/.html`, `MEMORY_HEALTH_REPORT.json/.html`, `AUDIT_VIEWER_SUMMARY.json`, `BENCHMARK_TREND.jsonl`, `BENCHMARK_STAGE2_REPORT.json/.html/.pdf`.

**Network honesty:** live research eval and the full suite made real provider HTTPS calls (names/status only logged, no secret values). One live `400 model_unavailable` (DeepSeek model) was visible; not hidden. Artifact generation itself is offline.

**OneDrive/external-change anomalies (honest):** sync repeatedly rewrote `tests/test_core_resilience.py`, `test_new_layers_batch3.py`, `test_zep_native.py`, `test_real_integrations.py`, `brain/tool_registry.py`, `brain/zep_native.py`, `brain/real_integrations.py`, plus 6 forecasting integration guards in the working tree. Fixes were repaired against real contracts (no test weakened): stale tool params corrected, broken custom extractor returns no facts, guard `except Exception`, service count synced to 9 real services. Hash guard: `359` files identical on the green `final5` run; `final6` showed `8` changed lines/files after/during the run despite green result — so the suite is green but a byte-stable tree is **not** guaranteed while OneDrive is active. Post-overwrite targeted re-check timed out under load; a fresh full run will be needed if the tree changes again.

**M5 status:** NOT claimed. Live soak is still running under `\OKTIMAS\Phase5SoakKeeper` (5-minute interval; soak PID `844`, watcher `7192`); `447` honest cycles recorded at `2026-11-29T23:19:58Z`, gaps excluded, `0` failures; report `phase5_live_soak_2026-11-29_retry3.json` absent, so `actual_seconds >= 604800` is not satisfied. M5 gate remains evidence-only and blocked until the real report appears. Finalizer `--check` now verifies the current suite evidence (`5766` tests, green) and real restore drill; only the soak gate is blocking. Keeper is `InteractiveToken` + `DisallowStartIfOnBatteries=true`: it auto-relaunches dead runners after logon; battery-only downtime is excluded honestly, never counted.

---

## 6. "World-class" ka matlab per layer (definition of done)

Ek layer world-class tab hai jab:

1. **Kaam karta hai** — real end-to-end test pass (mock nahi).
2. **Naapta hai** — success rate / latency / cost ka number mojood.
3. **Fail ho to batata hai** — error + reason + retry policy.
4. **Rukta hai** — risky action approval ke bagair nahi.
5. **Record karta hai** — audit log me sab.
6. **Toota nahi** — us layer ke bina agent chalta rahe (degradation).

Ye 6 criteria hi "professional" hain — features ki tadaad nahi.

---

## 7. Honest limits (jo main nahi kar sakta)

- **"Is se powerful banaya hi na ja sake"** — aisa code possible nahi. Jo possible hai:
  har naya feature gate se guzre, har kami naapi jaye, aur koi silent failure na ho.
  Yehi "ceiling" hai jo asli me kaam karta hai.
- **External services** (WhatsApp/Google/GitHub) unki API/TOS par depend karte hain —
  wo kabhi bhi badal sakte hain; is liye har integration ke stubs + ledger zaroori hain.
- **Benchmarks** sirf utne honest hain jitne tasks + graders honest hain; machine ka
  load timing ko affect karta hai (is liye soft/hard budget alag hain).

*— OKTIMAS Chief Empire Engineer, 2026-11-28*
