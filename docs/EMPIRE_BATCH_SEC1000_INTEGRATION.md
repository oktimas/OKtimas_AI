# EMPIRE BATCH SEC1000 — Hassan's twelfth list (1000 cybersecurity repos)

**List**: the exact 1000-row list pasted on 2026-12-13, stored verbatim in
`brain/data/empire_user_list_sec1000_raw.txt` (never edited, never renumbered)
and derived to `brain/data/empire_user_list_sec1000.txt` (`num|owner/repo|flag`).
Loader: `brain/user_batch_sec1000.py` (`LIST_ID = "sec1000"`).

**Style**: native-offline integration — one generated module per repo, no
upstream source copied, ops dispatch to the five shared engines in
`brain/empire_engines.py`. Copyleft rows are therefore attribution-only.

---

## 1. What the list is

Recon and offensive tooling (nmap … Metasploit), network security monitoring
(Suricata, Zeek, Snort, Arkime, Malcolm), vulnerability and compliance scanning
(Nuclei, OpenVAS/GVM, Trivy, Prowler, Checkov), DFIR and malware analysis
(Volatility, Sleuth Kit, Plaso, YARA/capa, CAPE, DRAKVUF), reverse engineering and
binary exploitation (Ghidra, radare2, angr, pwntools), container/Kubernetes and
cloud posture, identity/PKI/secrets, AI/LLM security (garak, PyRIT, llm-guard,
PurpleLlama), and the awesome/cheat-sheet corpora.

## 2. Verification evidence (nothing guessed)

| step | script | result |
|---|---|---|
| GitHub `/repos` per row | `scripts/verify_lesson_sec1000_urls.py` | **990 live, 10 gone, 0 errors** |
| proof for the 10 gone rows | `scripts/resolve_lesson_sec1000_aliases.py` | **6 verified successors, 4 reported `none`** |
| dedupe against the programme | `scripts/analyze_lesson_sec1000_coverage.py` | 406 rows already integrated, 590 newly seeded |
| end-to-end gate | `scripts/verify_lesson_sec1000_integration.py` | **GREEN** (all checks) |
| unit tests | `tests/test_empire_batch_sec1000.py` | **26/26 OK** |

Renames accepted only when the same project plainly moved (org rename or
acquisition), each curated in `scripts/resolve_lesson_sec1000_aliases.py`:

| row | as written | verified successor |
|---|---|---|
| 525 | `fortra/CS-Situational-Awareness-BOF` | `trustedsec/CS-Situational-Awareness-BOF` |
| 570-572 | `payloadbox/*-payload-list` | `payload-box/*-payload-list` |
| 637 | `Netflix-Skunkworks/repokid` | `Netflix/repokid` |
| 974 | `facebookincubator/ThreatExchange` | `meta/ThreatExchange` |

Rejected on purpose (a fork is not the upstream, so the row stays honest):

| row | as written | why not aliased |
|---|---|---|
| 236 | `panther-labs/panther` | only name match is `symfony/panther`, a different project |
| 932 | `TophantTechnology/ARL` | only match is `Aabyss-Team/ARL`, a community fork |
| 989 | `bwall/HashPump` | only match is `miekrr/HashPump`, an 18-star fork |
| 996 | `intrigueio/intrigue-core` | no verified successor repository |

## 3. Files added

- `brain/data/empire_user_list_sec1000_raw.txt` — the user's paste (immutable)
- `brain/data/empire_user_list_sec1000.txt`, `empire_batch_sec1000_labels.json` — derived fixtures
- `brain/data/empire_batch_sec1000_url_check.json` — per-row GitHub answer (licence, size, stars, archived, language)
- `brain/data/empire_batch_sec1000_aliases.json` — proven successors / honest `none`
- `brain/data/empire_batch_sec1000_coverage.json` — what was already integrated
- `brain/data/empire_batch_sec1000_clones.json` — clone queue ledger
- `brain/user_batch_sec1000.py` — list loader + tracker tool
- `brain/lesson_sec1000_specs.py` — 996 curated `(domain, summary)` rows
- `brain/empire_domains_lesson_sec1000.py` — the 21 genuinely new domains + their ops
- `brain/empire_impl_lesson_sec1000.py` — binds the shared engines (no new algorithms)
- `brain/programme_lesson_sec1000.py` — canonical order (996 slugs, SHA-256 pinned)
- `brain/empire_<owner>_<repo>_integration.py` — 590 generated modules
- `tests/test_empire_batch_sec1000.py` — 26 tests
- `scripts/prepare_lesson_sec1000_list.py`, `verify_lesson_sec1000_urls.py`,
  `resolve_lesson_sec1000_aliases.py`, `analyze_lesson_sec1000_coverage.py`,
  `report_lesson_sec1000_status.py`, `gen_lesson_sec1000_specs.py`,
  `gen_programme_lesson_sec1000.py`, `seed_lesson_sec1000_specs.py`,
  `build_lesson_sec1000_integrations.py`, `verify_lesson_sec1000_integration.py`,
  `clone_batch_sec1000.py`, `dump_empire_domains.py`

## 4. Files changed

- `brain/programme_canon.py` — appends `programme_lesson_sec1000.LESSON_SLUGS`
  (additive try-block, the earlier programme still stands if this module is absent)
- `brain/empire_repos.py` — merges the new domain/op vocabulary with `setdefault`
- `brain/data/empire_specs.json` — 590 rows carry `list_id: sec1000`
  (backup taken first: `empire_specs.pre_sec1000_<stamp>.json`)
- `brain/tool_registry.py` — `user_batch_sec1000` tracker tool
- `REPO_INTEGRATION_PLAN.md` — this batch's entry

## 5. New capabilities (21 domains, all on the five shared engines)

`nsm-ids`, `vuln-management`, `edr-telemetry`, `siem`, `detection-engineering`,
`threat-intel`, `reverse-engineering`, `binary-exploitation`, `exploit-framework`,
`post-exploitation`, `c2-framework`, `active-directory-attack`, `phishing-sim`,
`honeypot`, `host-hardening`, `malware-sandbox`, `vuln-lab`, `pki-ca`,
`llm-security`, `pentest-reporting`, `security-docs`.

Everything else reuses vocabulary that already existed (attack-surface,
web-pentest, security-ops, dfir-forensics, malware-analysis, fuzzing, kubernetes,
cloud-security, iac-terraform, supply-chain, code-quality, secrets-scan,
secrets-privacy, crypto-lib, password-audit, security-wordlists,
wireless-security, osint, dns-server, email-server, network-ops, os-kernel,
sandbox-runtime, runtime-security, waf, identity-access, vpn-tunnel,
compliance-audit, rule-engine, datasets, assessment-tool, workflow-orchestration,
mobile-security-re, embedded-firmware, industrial-scada, automotive-can,
sdr-space, rfid-nfc, chain-security, smart-contract, formal-methods,
adversarial-ml, social-capture, http-client, config-cli, dev-toolchain,
web-archive, web-framework-go, monitoring, observability, catalog-registry).
Zero duplicated engine code, zero new dependencies (stdlib only).

## 6. How to use it

```python
from brain import empire_repos as er
er.route_task("scan this subnet for exposed services", k=3, domain="vuln-management")
er.run_op(spec, "vuln_scan_plan", target="10.0.0.0/24", goal="quarterly scan")

from brain.tool_registry import TOOLS
TOOLS["user_batch_sec1000"]["func"](action="status")      # 1000 rows, 990 direct, 6 alias, 4 none
TOOLS["user_batch_sec1000"]["func"](action="unresolved")  # the 4 rows with no upstream
```

Every seeded repo is also a first-class tool: `empire_<owner>_<repo>` with
`is_…_available()`, `…_get_info()`, `…_memory_add()`, `…_memory_search()`,
`…_run(op, **kwargs)`.

## 7. Licences (attribution rule)

SPDX from the GitHub API per row: Apache-2.0 238, MIT 196, GPL-3.0 144,
NOASSERTION 222, AGPL-3.0 49, GPL-2.0 48, BSD-3-Clause 28, LGPL-3.0 13,
MPL-2.0 12, CC0-1.0 11, CC-BY-SA-4.0 8, BSD-2-Clause 8, LGPL-2.1 8, others 4.
**No upstream code is copied**, so copyleft rows are attribution-only: every
generated module header names the upstream URL and licence. `NOASSERTION` /
`unverified` are stored as-is and never presented as verified.

## 8. Cloning (measured, honest)

The list is **~140.7 GB** on GitHub. This machine has **C: 2.6 GB, D: 0.1 GB,
F: 0.89 GB** free, and the user asked that C: and D: stay untouched. The G:/T:/U:
… drives are *CloudDrive (Google Drive) mounts*, not local disks, so git objects
are not stored there.

Policy implemented in `scripts/clone_batch_sec1000.py`: shallow
(`--depth 1 --filter=blob:none --sparse`), smallest-first, resumable ledger,
budget = free space − 1 GB buffer.

**Measured result (2026-12-16)**: the queue ran on `F:\OKTIMAS_REPOS_SEC1000`
(0.89 GB free, FAT32 removable, measured ≈8 min per repo). **5 repos cloned and
verified on disk** (HEAD recorded), **991 recorded `deferred`** with the measured
reason — not silently skipped. `--verify` re-checks every cloned repo.

A full copy needs a fast external disk of ~150 GB; run
`python scripts/clone_batch_sec1000.py --root <disk> --budget-gb <n>` and it
resumes from the ledger without re-cloning what is already there.

## 9. Limitations (stated, not hidden)

- Rows 236, 932, 989, 996 have no verifiable upstream repo; they are listed by the
  tracker as `none` instead of pointing at a fork.
- Repos that were already integrated by an earlier batch keep their original
  owner (`list_id`), so the manifest holds 590 `sec1000` rows while 406 of the
  1000 rows were already present — dedupe, not loss.
- The ops are native planning/validation/estimation over each project's public
  contract; they do not execute the upstream binaries.
- Cloning is partial by hardware limit (see §8).
