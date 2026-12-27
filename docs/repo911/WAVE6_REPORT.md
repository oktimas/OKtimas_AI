# repo911 — Wave 6 Report (2026-12-16, round 3)

> Is round ka maqsad tha: **baqi 64 repos** aur **search speed**.
> Natija: knowledge coverage **841 → 905 repos**, metadata-only **42 → 1**,
> search **0.65–0.9 s → 0.02–0.19 s**.

---

## 1. "Baqi repos" ki asal wajah — parser ka teesra gap

41 repositories ke README me **curated links hi nahi** the — wo **prose documentation**
the (ComfyUI nodes, NetHack, DOOM source, Syncthing, VTK …). Link-index unke liye
ghalat model tha. Ab **prose index** bhi hai:

```
INDEX.json  ->  entries: [ {name,url,note}, … ]     (curated lists)
            ->  text:    "<cleaned README excerpt>"  (documentation-only repos, 3000 chars)
```

`search_all` ab dono par match karta hai aur `kind: "entry" | "prose"` saaf batata hai.

| level | subah | pehle round | **ab** |
|---|---|---|---|
| `index` (curated entries) | 0 | 837 | **838** |
| `documented` (prose) | – | – | **62** |
| `runnable` (proven CLI/module) | – | 4 | **4** |
| `source-only` | 0 | 22 | **0** |
| `metadata-only` | 587 | 42 | **1** |
| `upstream-gone` (404) | 8 | 6 | 6 |

**905 / 911 repos ke andar agent-usable content hai.** Sirf 1 repo (OneBusAway, README 404)
bina content hai, aur 6 upstream delete ho chuke hain.

## 2. Search speed — repo-blob prefilter

Pehle har query 66k entries par 3 substring checks karti thi (0.65–0.9 s).
Ab har repo ka ek lowercased blob banta hai; query pehle **poore repo ko ek C-level
`in` test** se reject karta hai. Sirf bachne wale repos ki entries score hoti hain.

| query | pehle | **ab** |
|---|---|---|
| `java http client` | 0 → 5929 ms (gateway) | **191 ms**, 47 matches |
| `prompt injection` | 54 @ 893 ms | **91 ms**, 54 matches |
| `kubernetes operator` | 12 @ 528 ms | **72 ms**, 12 matches |
| `comfyui video` | – | **22 ms**, 140 matches |
| `build nethack` | 0 (stopwords) | **14 ms**, prose hit ✅ |
| `doom source build` | – | **148 ms**, prose hit ✅ |

## 3. Stopword bug (khud pakda)

AND-token matching me `how`, `to`, `the` jaisi words query ko zero kar deti thin
(`"how to build nethack"` → 0). Ab stopword list hai; saare token stopword hon to
fallback raw tokens.

## 4. Verification

| check | natija |
|---|---|
| CI gate | run ho raha hai (neeche report me) |
| adapters | 911/911, all shared-core |
| licence ledger | 683 ADAPTER-OK · 222 METADATA-ONLY · 6 N/A |
| index | 841 repos with entries · **66,457** entries · 63 prose repos |
| clones | 323/911 (CLONEMAP: D 1621 · F 169 · F911 2) |
| tests | full suite is round me chalayi gayi |

## 5. Ab bhi baqi (goal active)

| item | status |
|---|---|
| 1 metadata-only (#813 OneBusAway) | README 404 — upstream hi README-less |
| 6 upstream-gone | verified 404, substitute nahi lagaya (jaan boojh kar) |
| clone coverage 323/911 | cloud par clone impractical; content layer se covered |
| `runnable` sirf 4 | in me se baqi **buildable 102** ke paas verified build command hai |
| registry bloat (23k tools) | alag architecture issue |
