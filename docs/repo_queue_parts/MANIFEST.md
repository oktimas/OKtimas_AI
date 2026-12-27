# OKTIMAS repo queue — 6-part manifest

**Total unique repos:** 1479  |  **Parts:** 6  |  **Updated:** 2026-12-06 (Hassan 814-list merge)

**History:** 744 repos (5 parts, 149/part) se shuru hua tha. 2026-12-06 ko Hassan ki
nayi 814-repo list merge hui: 63 exact overlap (sources mein reference added, koi dup
entry nahi), 16 late-overlap key-match se pakre gaye (Helicone, Opik, Inspect AI,
PurpleLlama, Presidio, Cal.com, Zammad, Frappe Helpdesk, StatsForecast, Darts,
Prophet, Redpanda, NATS, Feast, Giskard, Airflow — ye bhi already queue mein the),
735 truly-fresh entries append hui (queue_id 745–1479, status=PENDING).
**814/814 Hassan-list repos queue mein tracked hain.**

Backup: `docs/oktimas_repo_queue.json.backup` (merge se pehle ki 744-entry state).

**No fake `DONE`.** Har repo `PENDING_FULL_VERIFICATION` tak verify hoti hai:
source + license + native wiring + deps + tests + docs. `PART_1` marker = `IN_PROGRESS`.

| part | status | repos | global queue range | json | markdown |
|---|---|---:|---|---|---|
| PART_1 | IN_PROGRESS | 149 | 1–149 | `PART_1.json` | `PART_1.md` |
| PART_2 | PENDING | 266 | 150–415 | `PART_2.json` | `PART_2.md` |
| PART_3 | PENDING | 266 | 416–681 | `PART_3.json` | `PART_3.md` |
| PART_4 | PENDING | 266 | 682–947 | `PART_4.json` | `PART_4.md` |
| PART_5 | PENDING | 266 | 948–1213 | `PART_5.json` | `PART_5.md` |
| PART_6 | PENDING | 266 | 1214–1479 | `PART_6.json` | `PART_6.md` |

Source unchanged: `docs/oktimas_repo_queue.json`.
Clone target: **`D:\OKTIMAS_REPOS`** (C: par ~0.75GB free — 814 repos fit nahi;
D: par 51.7GB free, 2026-12-06 measured). Integration work OKTIMAS_AI workspace mein.
