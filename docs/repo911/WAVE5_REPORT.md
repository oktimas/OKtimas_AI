# repo911 — Wave 5 Report (2026-12-16)

> Is round me teen asli defects theek hue: **parser adhoora tha**, **cloud mounts
> ka drive-letter instability**, aur **capability claims bina evidence**.
> Ab: 840 repos / **66,445 entries** searchable, 102 repos ke liye build command,
> aur `clone_dir()` 106 s se **59 ms** par.

---

## 1. Parser v2 — 159 repos ka data wapas

Pehla parser sirf `- [naam](url)` list-lines samajhta tha. Real READMEs me:

- `awesome-java` → `> **[japicmp](url)** <kbd>★779</kbd>` (blockquote) → **0 entries**
- `awesome-threat-intelligence` → `<a href="...">AbuseIPDB</a>` (HTML) → **0 entries**
- `LLMSurvey` → prose ke andar links → **0 entries**

Naya parser: markdown links **kahin bhi** (list/table/blockquote/prose) + **HTML anchors**,
code-fence aur badge images strip, decoration hosts (`shields.io`, `awesome.re/badge`, …)
reject. Natija:

| repo | pehle | ab |
|---|---|---|
| #38 awesome-java | 0 | **930** |
| #16 LLMSurvey | 0 | **416** |
| #27 awesome-threat-intelligence | 0 | **278** |
| #617 PhiCookBook | 22 | 42 |

**Index:** 648 → **840 repos**, 45,427 → **66,445 entries**.
Incremental cache me `PARSER_VERSION` add kiya, warna parser change detect hi nahi hua tha (ye bug bhi pakda).

## 2. Search — token AND matching

`"java http client"` pehle **0 matches** deta tha (exact phrase). Ab tokens AND + phrase bonus:

| query | natija |
|---|---|
| `java http client` | **46** matches → Google HTTP Client, Kubernetes Java Client |
| `prompt injection` | **54** |
| `speech to text` | **50** → PaddleSpeech, awesome-godot |
| `vector database` | **38** |
| `threat intelligence feeds` | 3 |

Latency: **641–893 ms** (66k entries, pure Python scan, no LLM/network).
Pre-normalised cache (`_norm_rows`) search ko 1–2 s se yahan laaya.

## 3. Storage / mounts — bara environment trap

5 din me drives badal gayin: **G:/T:/U:/V:/W:/X:/Y:/Z: Google Drive "CLOUDSTORE" mounts**
(≈15 GB each, G: ab **1 PB**), F: (USB) 1.4 GB free, D: 0.5 GB, C: 4 GB.

Do defects jo isi se nikle:

1. **`clone_dir()` 106,543 ms** — CloudStore mount par `os.scandir` network se chalta hai.
   Fix: `scripts/repo911_clone_scan.py` → `docs/repo911/CLONEMAP.json` (1,792 clones),
   core sirf dict lookup karta hai → **59 ms** (~1800× tez).
2. **Drive letters unstable** — G: 15 GB volume se 1 PB mount ban gaya. Hardcoded cloud
   roots hata diye; ab sirf **F:/D:** local stores scan hote hain (C:/D: ko bharna nahi —
   Hassan ki hidayat), cloud root sirf `OKTIMAS_REPO911_CLONE_ROOT` se.
3. **Empty clone dir guard** — killed clone khali folder chhodta hai; ab wo clone nahi ginta.

## 4. Capability — ab actionable

| level | repos | pehle |
|---|---|---|
| `index` | **837** | 647 |
| `metadata-only` | **42** | 160 |
| `source-only` | 22 | 94 |
| `runnable` (proven) | 4 | 4 |
| `upstream-gone` | 6 | 6 |

Naya: **`buildable` 102 repos** ke saath exact command —
`pip install -e "<clone>"` / `npm install -g <pkg>` / `cargo install --path` / `go install ./...` /
`cmake -S … -B … && cmake --build` / `mvn -q package` + `runtime_declared` (python/node version).
Kuch install **nahi** kiya jata (Tier 2) — sirf verified recipe record hoti hai.

## 5. Verification

| check | natija |
|---|---|
| CI gate (`repo911_refresh.py --check`) | **OK** (ab CLONEMAP bhi check karta hai) |
| adapters | 911/911, **sab core-style** |
| contract + fleet suite | **793 tests OK** (520 s) |
| licence ledger | 683 ADAPTER-OK · 222 METADATA-ONLY · 6 N/A |
| clones | **323/911** (D: 1621, F: 169, F911: 2) |

## 6. Jo baqi hai

| item | status |
|---|---|
| clone coverage 323/911 | cloud par clone **impractical** (ek repo >10 min) — content layer se cover |
| 22 `source-only` | in me index-able links nahi; build hints maujood |
| 42 `metadata-only` | README nahi mila (repo khali / README-less) |
| search speed | 0.6–0.9 s; inverted index se <100 ms possible (agli wave) |
| registry bloat (19k tools) | alag architecture issue |
