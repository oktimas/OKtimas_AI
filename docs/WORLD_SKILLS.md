# OKTIMAS World Skills — "duniya ki har skill" catalog

> Measured: 2026-12-06. Source of truth is the generated `skills_world/` tree;
> the numbers below are from the builders' output and `brain.skill_hub.stats()`,
> not from claims.

## Kya hai

`skills_world/` OKTIMAS ka offline world-skill library hai — teen layers:

| Layer | Collection | Skills |
|---|---|---|
| Curated | 21 domains (`health-medicine` … `faith-culture`) | ~169 |
| ESCO v1.2.1 (European Commission, CC-BY-4.0) | `esco/` | 13,960 |
| O*NET 30.0 (US Dept of Labor, CC-BY-4.0) | `onet-software/` + `onet-*` | 500 + 29,691 |
| ISCO-08 (ILO, CC-BY-4.0) | `isco-08/` | 436 |
| DigComp 2.2 (European Commission, JRC, CC-BY-4.0) | `digcomp-2-2/` | 21 |
| DigComp 3.0 (European Commission, JRC, CC-BY-4.0) | `digcomp-3-0/` | 21 |
| DigCompEdu (European Commission, JRC, 2017 — EU reuse with acknowledgement) | `digcompedu/` | 22 |
| EntreComp (European Commission, JRC, CC-BY-4.0) | `entrecomp/` | 15 |
| GreenComp (European Commission, JRC, CC-BY-4.0) | `greencomp/` | 12 |
| LifeComp (European Commission, JRC, CC-BY-4.0) | `lifecomp/` | 9 |
| UNESCO AI CFS for Students (UNESCO, CC-BY-SA-3.0-IGO) | `unesco-ai-students/` | 12 |
| UNESCO AI CFT for Teachers (UNESCO, CC-BY-SA-3.0-IGO) | `unesco-ai-teachers/` | 15 |
| UNESCO ICT CFT (UNESCO, CC-BY-SA-3.0-IGO) | `unesco-ict-cft/` | 18 |
| UNESCO MIL Curriculum & Competency Framework (UNESCO, 2021, CC-BY-SA-3.0-IGO) | `unesco-mil/` | 19 |
| SFIA 9 (SFIA Foundation, free to use, copyright) | `sfia/` | 147 |

Total SKILL.md files: **45,068** in **45** collections (har skill ek
Anthropic-format folder):

```
skills_world/<collection>/<skill-slug>/SKILL.md
```

Frontmatter: `name`, `description`, `keywords`, `category`, `source`, `license`.
Body: **Kab use karo**, **Steps**, **Quality bar**, **Common mistakes**,
**Tools / assets**, **Trust note** (skill = untrusted procedure; Trust Core
hamesha upar).

## O*NET layer kya cover karta hai

`scripts/build_onet_full_skills.py` O*NET 30.0 text DB se ye collections
banata hai (default run):

| Collection | Content | Count |
|---|---|---|
| `onet-skills` | basic + cross-functional skills | 35 |
| `onet-knowledge` | knowledge domains | 33 |
| `onet-abilities` | abilities | 52 |
| `onet-work-activities` | work activities | 41 |
| `onet-work-styles` | work styles | 16 |
| `onet-work-context` | work context factors | 57 |
| `onet-dwa` | detailed work activities | 2,087 |
| `onet-tech` | technology / software skills | 8,246 |
| `onet-emerging-tasks` | emerging tasks | 328 |
| `onet-tasks` | task statements (per occupation row) | 18,797 |

`onet-tasks` sirf `--include-tasks` flag ke saath banti hai (default off —
17,538 task statements 900+ occupations ke saath cross-product ban kar
18,797 files deti hain; volume zyada, is liye opt-in).

Default run: **10,894** files · full run (`--include-tasks`): **29,691** files.

Dedupe: jo slug `skills_world/` me pehle se hai (ESCO / onet-software / curated)
wo skip — same naam do jagah par duplicate nahi banta; naam clash ho to
deterministic 6-char hash suffix lagta hai.

## ISCO-08 layer kya cover karta hai

`scripts/build_isco_skills.py` ILO ke official workbook se ISCO-08 ke **436 unit
groups** banata hai — definition aur tasks ILO ke apne text se (paraphrase nahi):

| Workbook column | Skill me |
|---|---|
| Title EN | name / heading |
| Definition | `## Definition` |
| Tasks include | `## Steps` — (a)/(b)/… numbered steps |
| Included occupations | `## Included occupations` |
| Excluded occupations | `## Excluded (kahin aur classify hota hai)` |
| Notes | `## Notes` |

Sirf level-4 (unit groups) skills banti hain; major / sub-major / minor groups
hierarchy ki tarah `Tools / assets` me aate hain (aggregate groups ko skill
banana sirf noise hota).

## Kaise banta hai

| File | Kaam |
|---|---|
| `scripts/skill_catalog/part_*.py` | curated data (ek file = ek domain, `SKILLS` list) |
| `scripts/build_world_skills.py` | curated data -> `skills_world/` (idempotent, `--check`) |
| `scripts/build_esco_skills.py` | ESCO `skills_en.csv` -> `skills_world/esco/` |
| `scripts/build_onet_software_skills.py` | O*NET `software_skills.csv` -> `onet-software/` |
| `scripts/build_onet_full_skills.py` | O*NET 30.0 text DB -> `onet-*` collections |
| `scripts/build_isco_skills.py` | ILO ISCO-08 workbook -> `isco-08/` (436 unit groups) |
| `scripts/build_digcomp_skills.py` | DigComp 2.2 (embedded) -> `digcomp-2-2/` (21 competences) |
| `scripts/build_digcomp3_skills.py` | DigComp 3.0 (embedded) -> `digcomp-3-0/` (21 competences) |
| `scripts/build_sfia_skills.py` | SFIA 9 (parsed from official A-Z page) -> `sfia/` (147 skills) |
| `scripts/build_entrecomp_skills.py` | EntreComp (embedded) -> `entrecomp/` (15 competences) |
| `scripts/build_greencomp_skills.py` | GreenComp (embedded) -> `greencomp/` (12 competences) |
| `scripts/build_lifecomp_skills.py` | LifeComp (embedded) -> `lifecomp/` (9 competences) |
| `scripts/build_digcompedu_skills.py` | DigCompEdu (embedded, official framework pages) -> `digcompedu/` (22 competences) |
| `scripts/build_unesco_ai_skills.py` | UNESCO AI CFS (embedded) -> `unesco-ai-students/` (12 competency blocks) |
| `scripts/build_unesco_ai_teachers_skills.py` | UNESCO AI CFT teachers (embedded) -> `unesco-ai-teachers/` (15 competency blocks) |
| `scripts/build_unesco_ict_cft_skills.py` | UNESCO ICT CFT (embedded) -> `unesco-ict-cft/` (18 competencies) |
| `scripts/build_unesco_mil_skills.py` | UNESCO MIL Table 1 (embedded, verbatim descriptors) -> `unesco-mil/` (19 competencies) |

Naya curated domain add karna:

1. `scripts/skill_catalog/part_22_<domain>.py` banao, `CATEGORY` + `SKILLS` list.
2. `python scripts/build_world_skills.py` chalao (duplicate slug par exit 2).
3. `python scripts/build_world_skills.py --check` -> 0 = sab fresh.

### O*NET DB tayyar karna (one-time)

```bash
curl -L -o db_30_0_text.zip https://www.onetcenter.org/dl_files/database/db_30_0_text.zip
unzip db_30_0_text.zip
# extracted folder ko data/onet/raw me rakho (ya OKTIMAS_ONET_DB set karo)
python scripts/build_onet_full_skills.py            # build (10,894 skills)
python scripts/build_onet_full_skills.py --include-tasks   # + 18,797 tasks
python scripts/build_onet_full_skills.py --check --include-tasks  # 0 = fresh
```

### ISCO-08 workbook tayyar karna (one-time)

```bash
curl -L -o isco08_defs.xlsx "https://www.ilo.org/ilostat-files/ISCO/newdocs-08-2021/ISCO-08/ISCO-08%20EN%20Structure%20and%20definitions.xlsx"
# extracted workbook ko data/isco/isco08_defs.xlsx par rakho (ya OKTIMAS_ISCO_XLSX set karo)
python scripts/build_isco_skills.py            # build
python scripts/build_isco_skills.py --check    # 0 = files data se match
```

Builder stdlib-only hai (zipfile + ElementTree), openpyxl ki zarurat nahi.
Generated `skills_world/isco-08/` (436 chhoti files) tracked rehta hai.

DB folder `data/onet/raw` aur generated `skills_world/onet-*` trees dono
gitignored hain (44k+ files ka volume) — build script + DB data se poora tree
reproducible hai, aur `--check` byte-for-byte match verify karta hai.

## Kaise use hota hai

`brain/skill_hub.py` root `world` (`skills_world/`, priority 4) se inhe khud
index karta hai — koi registry entry ya manual registration nahi chahiye.

```bash
python -c "from brain import skill_hub as sh; print(sh.check_view())"
python -c "from brain import skill_hub as sh; print(sh.search('first aid', limit=5))"
python -c "from brain import skill_hub as sh; print(sh.get('contract-review')['directive'])"
```

Chat/CLI: `skill first aid`, `skill list health`, `skill categories`,
`skill stats`, `skill scan <naam>`.

Deduplication: same slug do roots me ho to `skill_hub` priority jeetta hai
(native=0, skills=1, anthropic=2, collection=3, world=4) — world kabhi
curated native skills ko shadow nahi karta.

## Coverage map

**Curated domains (21):** Health & Medicine · Law & Legal · Finance &
Accounting · Business Operations · Marketing & PR · Education & Teaching ·
Trades & Construction · Agriculture & Food · Engineering & Manufacturing ·
Environment & Energy · Transport & Logistics · Media & Creative ·
Sports & Fitness · Travel & Hospitality · Public Service & Safety ·
Personal & Home · Research & Academia · Communication & Language ·
Security & Privacy · Emerging Tech · Faith & Culture

**ESCO:** 13,960 skills/competences across all European sectors
(transversal + occupation-specific, alt labels ke saath).

**O*NET:** 29,691 descriptors — skills, knowledge, abilities, work activities,
work styles, work context, detailed work activities, technology skills,
emerging tasks, aur task statements — sab 900+ US occupations ke profiles se
aggregate kiye gaye.

**ISCO-08:** 436 unit groups — ILO ka global occupation classification,
har group ka definition, tasks list aur included/excluded occupations.

**DigComp 2.2:** 21 digital competences across 5 areas (information & data
literacy, communication & collaboration, digital content creation, safety,
problem solving) — descriptors verbatim from the framework.

**EntreComp:** 15 entrepreneurship competences across 3 areas (ideas &
opportunities, resources, into action) — hints + descriptor bullets verbatim.

**GreenComp:** 12 sustainability competences across 4 areas (embodying values,
embracing complexity, envisioning futures, acting for sustainability) —
descriptors verbatim from Table 1.

**DigCompEdu:** 22 educator digital competences across 6 areas (Professional
Engagement, Digital Resources, Teaching and Learning, Assessment, Empowering
Learners, Facilitating Learners' Digital Competence) — descriptors verbatim
from the official JRC framework pages; har skill me official 6-level ladder
(A1 Newcomer … C2 Pioneer). Reuse EU Decision 2011/833/EU ke tehat source
acknowledgement ke saath authorised hai (CC-BY nahi).

**LifeComp:** 9 personal/social/learning-to-learn competences across 3 areas
(Personal, Social, Learning to learn) — P1 self-regulation, P2 flexibility,
P3 wellbeing, S1 empathy, S2 communication, S3 collaboration, L1 growth
mindset, L2 critical thinking, L3 managing learning — descriptors verbatim
from the conceptual reference model (JRC120911).

## Verification

```bash
python scripts/build_world_skills.py --check        # 0 = files data se match
python scripts/build_onet_full_skills.py --check    # 0 = files data se match
python scripts/build_onet_full_skills.py --check --include-tasks  # full set
python scripts/build_isco_skills.py --check         # 0 = files data se match
python scripts/build_digcomp_skills.py --check      # 0 = files data se match
python scripts/build_digcomp3_skills.py --check     # 0 = files data se match
python scripts/build_sfia_skills.py --check         # 0 = files data se match
python scripts/build_entrecomp_skills.py --check    # 0 = files data se match
python scripts/build_greencomp_skills.py --check    # 0 = files data se match
python scripts/build_lifecomp_skills.py --check     # 0 = files data se match
python scripts/build_unesco_ai_skills.py --check     # 0 = files data se match
python scripts/build_unesco_ai_teachers_skills.py --check  # 0 = files data se match
python scripts/build_unesco_ict_cft_skills.py --check  # 0 = files data se match
python scripts/build_digcompedu_skills.py --check    # 0 = files data se match
python scripts/build_unesco_mil_skills.py --check    # 0 = files data se match

python -m unittest tests.test_onet_full_skills -v   # O*NET builder tests
python -m unittest tests.test_isco_skills -v        # ISCO-08 builder tests
python -m unittest tests.test_digcomp_skills -v     # DigComp 2.2 builder tests
python -m unittest tests.test_digcomp3_skills -v    # DigComp 3.0 builder tests
python -m unittest tests.test_sfia_skills -v        # SFIA 9 builder tests
python -m unittest tests.test_entrecomp_skills -v   # EntreComp builder tests
python -m unittest tests.test_greencomp_skills -v   # GreenComp builder tests
python -m unittest tests.test_lifecomp_skills -v    # LifeComp builder tests
python -m unittest tests.test_unesco_ai_skills -v    # UNESCO AI builder tests
python -m unittest tests.test_unesco_ai_teachers_skills -v  # UNESCO AI teachers builder tests
python -m unittest tests.test_unesco_ict_cft_skills -v  # UNESCO ICT CFT builder tests
python -m unittest tests.test_digcompedu_skills -v   # DigCompEdu builder tests
python -m unittest tests.test_unesco_mil_skills -v   # UNESCO MIL builder tests
python scripts/precommit_check.py --all             # syntax/secrets/guards
python scripts/verify.py --allow-onedrive           # GREEN gate
```

Skill hub indexing incremental hai (stat-based cache): naye folders pehli
search par hi index ho jate hain. Har skill `clean` risk par index hoti hai;
agar koi skill `unsafe` scan hoti hai to auto-activate block rehta hai aur
`skill allow <naam>` ke baad hi khulti hai.
