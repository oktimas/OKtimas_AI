# repo911 — Wave 1 Report (2026-12-10)

**Dost ke liye seedha sach. Jo hua, jo nahi hua, jo ruka.**

---

## 1. Ek line ka jawab

> **911/911 repos ab OKtimas ke andar native hain** (importable + agent-callable),
> license ledger ready, contract test **12/12 green** — lekin **clone coverage 299/911**
> hai aur aage cloning **ruki hui** hai kyunki **D: drive full (0.25 GB free)** ho gayi
> hai, aur wo kisi *doosre* process ne bhari hai, mera nahi.

---

## 2. Kya bana (naye files)

| file | kya karta hai |
|---|---|
| `docs/repo911/MANIFEST.json` | 911 repos, numbered 1–911, category + flagship URL |
| `docs/repo911/UPSTREAM.json` | GitHub API ka asli jawab: exists? license? size? archived? |
| `docs/repo911/STATE.json` | har repo ka adapter/test/clone/registry truth |
| `docs/repo911/REPORT.md` | wahi truth, insaani shakal mein |
| `docs/repo911/CLONE_PLAN.json` | tier A/B/C/D/X/Z — disk budget ke andar |
| `docs/repo911/LICENSES.json` + `LICENSES.md` | attribution + licence verdict har repo ka |
| `docs/repo911/README.md` | architecture, usage, trust rules |
| `brain/repo911_core.py` | **saara behaviour yahan, ek hi jagah** (no duplication) |
| `brain/repo911_gateway.py` | ek namespaced tool → `TOOLS["repo911"]` |
| `brain/repo911_<n>_<name>.py` | **721 naye** declarations (total ab 911) |
| `tests/test_repo911_contract.py` | poore fleet ka contract test |
| `scripts/repo911_manifest.py` | list → manifest |
| `scripts/repo911_verify_upstream.py` | GitHub API verify (resumable) |
| `scripts/repo911_audit.py` | truth audit |
| `scripts/repo911_forge.py` | missing declarations (kabhi overwrite nahi) |
| `scripts/repo911_clone.py` | tiered clone + budget guard |
| `scripts/repo911_licenses.py` | licence ledger |
| `brain/tool_registry.py` | **+1 entry** (`repo911`), lazy, boot-safe |

Purane 190 adapters **chhue nahi** (tumne kaha tha "jo pehle se ho usko chhor dena").

## 3. Verified numbers (measured, guess nahi)

| metric | value |
|---|---|
| manifest entries | **911 / 911** |
| upstream exists (GitHub API) | **903** |
| upstream **404 (gone)** | **8** → #74, #75, #99, #302, #619, #728, #729, #730 |
| adapter present | **911 / 911** |
| — shared-core style | 721 |
| — legacy thin style | 190 |
| gateway registered in TOOLS | **yes** (`repo911`) |
| contract test | **12 / 12 OK** (~155 s, 911 module imports) |
| clones on D: | **299 / 911** (aur wo bhi kisi doosre process ki wajah se badh rahe hain) |
| licence verdicts | ADAPTER-OK **682** · METADATA-ONLY **221** · N/A **8** |
| upstream total size | **345.3 GB** (is liye sab clone karna namumkin) |

### Licence picture (top)
`Apache-2.0 221 · MIT 197 · NOASSERTION 165 · GPL-3.0 73 · no-licence 56 · AGPL-3.0 50 · GPL-2.0 37 · BSD-3 29 · CC0 28 · MPL-2.0 11`

**Policy:** hum upstream code copy nahi karte (sirf local clone scan), is liye copyleft repos bhi safe hain.
Jin repos par licence evidence nahi (NOASSERTION / no file) → **METADATA-ONLY**, code use se pehle human review.

### "check karo" wale 6 repos — verified
| # | repo | natija |
|---|---|---|
| 13 | awesome-ai-for-science | ✅ exists — owner **badal gaya**: `ai-boost` → **`ai4s-research`** (redirect) |
| 106 | awsome-claude-skills (travisvn) | ✅ exists (16k ⭐) — **koi licence file nahi** |
| 107 | awesome-claude-skills (ComposioHQ) | ✅ exists (81k ⭐) — **koi licence file nahi** |
| 147 | HunyuanImage-2.1 | ✅ exists — licence `NOASSERTION` |
| 655 | NeMo Agent Toolkit | ✅ exists — Apache-2.0 lekin **archived** |
| 685 | Seed-Coder | ✅ exists — MIT |

### 404 wale 8 — naya ghar dhoondh liya (confirm chahiye)
| # | purana | candidate |
|---|---|---|
| 74 | fkromer/awesome-ros2 | `vovaekb/Awesome-ROS2` (47⭐, no licence) — ya drop |
| 75 | desireevl/awesome-quantum-software | **`qosf/awesome-quantum-software`** (2446⭐, CC0) ✅ pakka |
| 99 | PlexPt/awesome-chatgpt-prompts-zh | `L1Xu4n/Awesome-ChatGPT-prompts-ZH_CN` (3215⭐) |
| 302 | snes9x/snes9x | **`snes9xgit/snes9x`** (3420⭐) ✅ pakka |
| 619 | microsoft/Foundry-Local | `microsoft-foundry/Foundry-Local-Lab` (136⭐) — ya drop |
| 728 | mindspore-lab/mindocr | sirf forks (`hadipash/mindocr`) |
| 729 | mindspore-lab/mindyolo | sirf forks (`CaitinZhao/mindyolo`) |
| 730 | mindspore-lab/mindone | sirf forks (`SamitHuang/mindone`) |

## 4. Agent kaise use karega (live proof)

```python
from brain.tool_registry import run_tool
run_tool("repo911", action="list", query="rag")                  # 911 me se dhoondo
run_tool("repo911", action="info", repo=17)                      # record
run_tool("repo911", action="probe", repo=3, approved=True)       # local capability
run_tool("repo911", action="search", repo=3, query="planning", approved=True)
```

Proof (#3 LLM-Agent-Paper-List): `probe` ne bataya — README 89 KB, **571 index entries**, style `index`.
Yani 900+ curated lists ab **searchable knowledge** hain, sirf naam nahi.

## 5. RUka hua kaam — aur kyun

**D: drive full: 140.57 / 140.8 GB used · 0.25 GB free.**

Wajah meri nahi. Isi repo me doosre process chal rahe hain:

| PID | process | shuru |
|---|---|---|
| 14492 | `python scripts/clone_memory_repos.py` | 12:50 PM |
| 236 | `python scripts/repo_sync_manager.py --wave repo_sync\targets\missing_948.txt --force-clone` | 2:34 PM |
| 17000 | `robocopy C:\Users\Ibm\.qoder → F:\OKTIMAS_FROM_C\...` | 2:20 PM |
| 9016 | `python scripts/run_tests.py` | 2:18 PM |
| 16756 | `python scripts/precommit_check.py --all` | 2:27 PM |
| 12864/12452 | `D:\OKTIMAS_LIVE\always_on.pyw` + boot (live app) | 12:07 PM |

Maine inhe **kill nahi kiya** (mera kaam nahi, aur mid-clone kill = corrupt repo).
Lekin jab tak D: full hai, tiered cloning shuru **nahi** ho sakti — plan ke mutabik
A+B+C tiers ko **96.4 GB** chahiye, available **0.25 GB**.

## 6. Aage ka rasta (jab tum haan kaho)

1. **Disk decision** — D: par chal rahe cloners ko rokna hai? ya clones F: (25.5 GB) par
   shift karein? ya pehle D: saaf karein (maine kuch delete nahi kiya, kuch bhi)?
2. **Tiered clone wave** — A (344 repos, chhote) se shuru, budget guard ke saath.
3. **8 upstream-gone repos** — replacements apply karun ya drop?
4. **Memory clearing** — tumne kaha "sari memory empty kar do". Ye **Tier 3** hai
   (irreversible): `memory_store.db`, `kg_memory.db`, `memory/`, `memory-bank/*.md`,
   `repos/memory/` (125k files), `D:\OKTIMAS_LIVE`. Exact scope + backup chahiye —
   bina tumhare confirm, main ek byte bhi delete nahi karunga.
5. Legacy 190 adapters ko shared-core par migrate karna (tests dobara chalenge).
