# OpenMontage — native integration (OKTIMAS)

**Skill:** `skills/openmontage/SKILL.md` · **Engine:** `brain/openmontage_layer.py`
**Tool:** `TOOLS["openmontage"]` · **Tests:** `tests/test_openmontage_layer.py` (39)
**Upstream:** [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage) — **AGPL-3.0**
**Port licence:** house code (MIT project) — **no upstream source copied**

---

## 1. Kya hai

Upstream ek agentic video studio hai: `research → proposal → script → scene plan →
assets → edit → compose`. OKTIMAS mein wahi **pipeline contract** native hai —
planner, validator, machine check, project scaffolder aur render verifier — sab
deterministic, offline, aur **kuch bhi khud execute nahi karta**.

## 2. Ops (ek hi tool)

```python
TOOLS["openmontage"]["func"](op=..., ...)
```

| op | Kya karta hai |
|---|---|
| `info` | stages + ops ka discovery payload |
| `plan` | brief → 7-stage plan (prompt, outputs, checks, time estimate, **approvals**) |
| `validate` | stage output contract check (scene durations, framing, licence fields, render length) |
| `progress` | next stage, blockers, percent |
| `retry_advice` | failed stage ke liye concrete fix list |
| `render_check` | **is machine par render possible?** ffmpeg/node detection, disk math, exact commands |
| `scaffold` | poora Remotion project **content** (package.json, Root, Composition, scenes.json, assets manifest) + render/install/cleanup |
| `verify_render` | finished render ya Remotion metadata → duration/fps/resolution plan se match? (read-only) |
| `add_memory` / `search_memory` | OKTIMAS memory, namespace `openmontage` |

## 3. Safety (Trust Core se neeche, override nahi)

- `assets` (paid TTS/stock) aur `compose` (render/publish) par **approval: true**.
- `scaffold` sirf file **contents** deta hai — likhna/install/render caller ka Tier 2 kaam.
- `verify_render` read-only: koi render/move/delete nahi.
- `render_check` machine inspect karta hai, command print karta hai — chalata nahi.

## 4. Is machine ka sach (measured 2026-12-06)

| | |
|---|---|
| ffmpeg / ffprobe | **missing** |
| node / npm / npx | present |
| free disk | **~0.77 GB** |
| honest path | `remotion` (node) — magar `npm install` ~300–450 MB |

Is liye render ka **actual run** abhi nahi kiya gaya: disk ~0.77 GB hai aur
`npm install` us se bara hai. `render_check` yahi batata hai (`disk_warning`).
Install/render user ki explicit permission + disk khali karne par hoga.


## 4b. Asli render (measured)

Is machine par `imageio-ffmpeg` already installed tha (bundled **ffmpeg 9.0.2**, 100 MB).
Naya op `render_slides` Pillow se text slides banata hai aur ffmpeg se real MP4 likhta hai —
Remotion/npm ki zaroorat nahi, network nahi.

```python
tool(op="render_slides", aspect="9:16", fps=10, scenes=[
    {"text": "OKTIMAS x OpenMontage", "duration_s": 3, "bg": "#0b0b12", "fg": "#c084fc"},
    {"text": "Research -> Script -> Scene plan", "duration_s": 4},
    {"text": "Real MP4, no Remotion needed", "duration_s": 3, "fg": "#22d3ee"}])
```

**Natija (asli file):** `output/openmontage/demo_solar.mp4` — 1080×1920, 10.2 s, 10 fps, 42 KB.
`verify_render` ne ffprobe ke baghair **ffmpeg probe** se duration/resolution/fps check kiya →
**passed**. Output sirf `output/openmontage/` ke andar likhta hai; temp frames delete ho jate hain.


## 4c. Local clone (reference only, 2026-12-07)

Aap ke hukam par upstream repo clone kiya gaya — **install nahi**:

```
external/OpenMontage        (gitignored, 157.6 MB, 2314 files, shallow clone)
LICENSE: GNU AFFERO GENERAL PUBLIC LICENSE v3
```

- `external/` `.gitignore` mein hai, is liye ye clone **kabhi OKTIMAS commit nahi** banega
  (AGPL-3.0 + MIT project = vendoring allowed nahi).
- `openmontage_get_info()["local_source"]` ise detect karta hai: `present`, `path`,
  `license`, `files`, `size_mb`, `installed: false`.
- npm/pip install **nahi** kiya gaya; koi upstream code OKTIMAS mein copy nahi hua.


### Motion: fade transitions (no install)

`render_slides(..., transition="fade", fade_s=0.5)` ffmpeg ke `xfade` filter se
clips ko cross-fade karta hai. Har clip ko fade ke barabar extend kiya jata hai,
is liye **planned duration wahi rehti hai** (measure: 3+4+3s plan → 9.7s output,
tolerance ke andar, `verify_render` passed, 1080×1920, 10 fps, 62 KB).
Koi package install nahi — wohi bundled ffmpeg 9.0.2.

## 5. Kaise chalao (chain)

```python
brief = "90s explainer on how solar panels work for 14-year-olds"
plan    = tool(op="plan", brief=brief, duration_s=90, aspect="9:16")
check   = tool(op="render_check", duration_s=90, aspect="9:16")     # ffmpeg/node/disk
script  = {...}; tool(op="validate", stage="script", output=script, duration_s=90)
proj    = tool(op="scaffold", duration_s=90, aspect="9:16", scenes=[...])  # files only
meta    = json.loads(proj["files"]["src/scenes.json"])
tool(op="verify_render", metadata=meta, duration_s=90, aspect="9:16", fps=30)
```

## 6. Agent loop mein surfacing

- `brain/tool_hint.py` card: "make an explainer video about solar panels" ⇒ `openmontage` suggest
- `skills/openmontage/SKILL.md` trigger keywords ⇒ `skill_hub` match (confident)
- `MasterBrain.think()` mein `[NATIVE TOOL]` block + rule 13

## 7. Limits (chhupaye nahi)

1. **Rendering nahi hoti** — sirf plan/validate/scaffold/verify. Upstream ka Remotion/Python
   tooling render karta hai.
2. **ffmpeg missing** ⇒ `verify_render` full ffprobe check nahi kar sakta (metadata mode kaam karta hai).
3. Disk tight (0.77 GB) ⇒ npm install/render abhi practical nahi.
4. AGPL-3.0 upstream: agar kabhi unka code vendor karna ho to licence review zaroori hai.

*— OKTIMAS × OpenMontage integration doc v1.0*
