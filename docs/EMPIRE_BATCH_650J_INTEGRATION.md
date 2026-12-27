# EMPIRE — Batch 650J integration (Hassan's twelfth list, 2026-12-16)

Ye document us kaam ka **poora record** hai jo batch `650j` par hua. Koi number
guess nahi kiya gaya — har claim ke peeche ek file hai jo machine par maujood hai.

---

## 1. Source of truth

| File | Kya hai |
|---|---|
| `brain/data/empire_user_list_650j_raw.txt` | Aap ki list, bilkul jaisi paste hui (650 rows, kabhi edit nahi hoti) |
| `brain/data/empire_user_list_650j.txt` | Derived `num\|owner/repo\|flag` (650 rows, 0 gaps) |
| `brain/data/empire_batch_650j_labels.json` | Har row ka user label (alias work ke liye) |
| `brain/data/empire_batch_650j_url_check.json` | GitHub API ka jawab — 650 rows, har row ka status |
| `brain/data/empire_batch_650j_aliases.json` | 12 verified alias (jahan likha hua slug 404 tha) |
| `brain/data/empire_specs.json` | Native manifest (is batch se 97 naye rows) |
| `brain/lesson_650j_specs.py` | Curated `(domain, summary)` — 650 rows |
| `brain/programme_lesson_650j.py` | Canonical slugs + SHA-256 fingerprint |
| `brain/empire_<slug>_integration.py` | 97 naye native modules |

## 2. Row-by-row natija (measured)

| Natija | Rows | Matlab |
|---|---|---|
| `direct` | **638** | slug jaisa aap ne likha, GitHub par bilkul waisa hi maujood |
| `alias` | **12** | slug 404 tha, lekin verify kiya hua canonical repo mila |
| `none` | **0** | koi row bina upstream nahi chhodi gayi |

12 alias rows, aur un me se **7 approximation** hain (exact project ka public
repo is environment me nahi hai, is liye sab se qareeb ka verified upstream liya
aur `approximation: true` + `note` likh diya):

| # | Aap ne likha | Verify hua |
|---|---|---|
| 17 | `onnx/onnxscript` | `onnx/onnx` — onnxscript ka public repo nahi, onnx parent project |
| 46 | `RooCodeInc/RooCode` | `RooCodeInc/Roo-Code` — repo rename hua |
| 62 | `microsoft/magentic-one` | `microsoft/autogen` — magentic-one autogen me merge ho gaya |
| 92 | `braintrustdata/braintrust` | `braintrustdata/braintrust-sdk-javascript` — product repo private |
| 95 | `OpenRouterTeam/openrouter` | `OpenRouterTeam/openrouter-examples` — SDK repo public nahi |
| 102 | `cohere-ai/toolkit` | `cohere-ai/cohere-toolkit` — rename |
| 166 | `waylonflinn/beautifulsoup` | `wention/BeautifulSoup4` — community mirror |
| 421 | `paypal/PayPal-Python-SDK` | `paypal/paypalhttp_python` — purana SDK hata diya gaya |
| 455 | `listmonk/listmonk` | `knadh/listmonk` — asli upstream |
| 521 | `mrdoob/three.js-examples` | `mrdoob/three.js` — examples three.js ke andar hain |
| 553 | `orthanc-server/orthanc` | `jodogne/Orthanc` — Orthanc ka asli source |
| 605 | `CS-SI/orekit_python_artifacts` | `CS-SI/Orekit` — artifacts repo hata diya gaya |

**Aur 38 rows** aise hain jahan GitHub khud canonical naam alag batata hai
(rename), misal `pytorch/torchtune` → `meta-pytorch/torchtune`,
`facebook/react` → `react/react`. Aise har row par `listed_as` field manifest me
rakha gaya hai — aap ka likha hua naam gum nahi hota.

## 3. Purani lists se overlap (aap ka sawal: "verify kar lena")

| | Count |
|---|---|
| list ke unique repos | **647** (650 rows, 3 duplicate slugs) |
| **pehle se programme me maujood** | **553 rows** — inhe dobara add **nahi** kiya, ek hi bridge per repo |
| **genuinely naye** | **97 rows** — in ke naye native modules bane |

Seed se pehle aur baad me 550-anchor prefix ka SHA-256 same raha
(`anchor untouched: True`) — matlab purana kaam zarra barabar nahi bigda.

## 4. Domains (reuse-first rule)

Is batch ne **koi naya domain vocabulary nahi** banaya. 650 rows **139 maujooda
domains** me map hui jo pehle se `brain/empire_repos.DOMAIN_OPS` me hain
(301 domains / 1035 ops). Isi wajah se 97 naye modules me zero duplicate
algorithm code hai — ops shared engines se chalte hain.

Sections (list ke oopar se neeche tak): ml-framework, inference-serving,
training-systems, peft-quantization, agent-sdk, rag-graph, memory, benchmark,
observability, cloud-sdk, dataviz, web-framework-python, http-client,
frontend-framework, workflow-orchestration, web-framework-go, rust-ecosystem,
web-framework-jvm, web-framework-ruby-php, kubernetes, iac-terraform,
secrets-scan, database, messaging, network-privacy, identity-access, fintech,
e-commerce, crm-helpdesk, accounting, chat-fediverse, rtc-media, asr-speech,
iot-home, robotics-middleware, game-engine, video, notes, clinical-informatics,
lms-platform, geo-spatial, 3d-cad, simulation, astro-science, optimization,
mlops-platform, bi-analytics, notebook, terminal-shell (aur un ke overrides).

## 5. Naya module kya deta hai

Har `brain/empire_<slug>_integration.py` ye 5-call contract deta hai:

```python
is_<id>_available()                    -> bool     # native, no install needed
<id>_get_info()                        -> dict     # slug, url, license, domain, ops, tier
<id>_memory_add(text, namespace="")    -> str      # repo-scoped memory
<id>_memory_search(query, namesp, k)   -> list     # retrieval
<id>_run(op="demo", **kwargs)          -> dict     # domain ops
```

Tier **native-offline** hai: upstream ka source copy nahi kiya gaya, ops house
implementation hain jo README/public API contract se likhe gaye (planning /
validation engines). Attribution har module ke docstring me hai.

## 6. Registry — agent khud dhoond leta hai

* tool key: `empire_<slug_id>` (misal `empire_pytorch_text`)
* discovery: `brain.empire_repos.tools()` (registry)
* dispatch: `TOOLS["empire_<id>"](op=..., **inputs)`
* routing: `brain.empire_repos.route_task(task, k=...)` → `{"routes": [...]}`
  (measured: named repo `pytorch/ignite` aur `ggml-org/whisper.cpp` dono rank 1)

Registry count before/after is batch ke: **7821 tools**, 97/97 naye tools
callable.

## 7. Clone — disk ki sachai

Upstream ka **poora size 323 GB** hai (650 repos), is machine par:

| Drive | Type | Free (measured) |
|---|---|---|
| `C:` | local NTFS | ~0.5 GB |
| `D:` | local NTFS | ~3.8 GB |
| `F:` | USB FAT32 | ~1.3 GB |
| `G: S: T: U: V: W: X: Y: Z:` | rclone cloud mounts | ~15 GB each |

323 GB yahan nahi aa sakta — ye physics hai, choice nahi. Is liye project ka
established do-tier tarika use hua:

| Tier | Command | Kya milta hai |
|---|---|---|
| **source** (≤10 MB) | `git clone --depth 1 --single-branch --no-tags` | poora working tree, real source |
| **treeless** (>10 MB) | `+ --filter=tree:0 --no-checkout` | commit graph + HEAD pinned (~30 KB) |

Treeless me source on demand:

```powershell
git -C D:\OKTIMAS_REPOS_650J\<owner>__<repo> sparse-checkout set .
```

Measured example: `pytorch/pytorch` treeless = **29.4 KB, 22 s**, HEAD `0535bc6`.

## 8. License / attribution

* Kisi upstream ka source OKTIMAS ke naam par copy **nahi** kiya gaya.
* Har clone ke andar original `LICENSE`/`COPYING` apni jagah hai.
* API-level licence record `empire_batch_650j_url_check.json` me hai, aur clone
  ke andar se padhi gayi licence file `repo_sync/state/verify_650j.json` me.
* Jin rows ka licence file nahi mila, un ka `license_verified: false` hi rehta
  hai — guess nahi hoti.

## 9. Commands (sab resumable)

```powershell
python scripts/prepare_lesson_650g_list.py --batch 650j --raw brain\data\empire_user_list_650j_raw.txt
python scripts/verify_lesson_650j_urls.py --workers 6
python scripts/finalise_650j_aliases.py
python scripts/validate_650j.py
python scripts/gen_lesson_650j_specs.py
python scripts/seed_lesson_650j_specs.py --dry-run
python scripts/seed_lesson_650j_specs.py
python scripts/build_lesson_650j_integrations.py
python scripts/register_650j_canon.py
python scripts/clone_batch_650j.py --workers 4 --floor-gb 1.2
python scripts/verify_650j_clones.py
python scripts/smoke_650j.py
python -m unittest tests.test_empire_batch_650j -v
```

## 10. Limitations (honest)

1. **Local disk** — 323 GB ka poora source is machine par nahi aa sakta. Bade
   repos treeless hain: identity + HEAD pinned, source on demand.
2. **7 approximations** — in rows ka exact public repo is environment me maujood
   nahi; sab se qareeb verified upstream liya aur flag laga diya.
3. **Licences** — file-level verification sirf un repos ke liye jahan working
   tree hai; baqi API metadata (`license_verified: false`).
4. **Router** — `route_task` ka repo-hint map hand-curated hai; named repo
   usually top par aata hai, magar har baar nahi (measured 2/3 in smoke test).
5. **Ops tier** — ye planning/validation engines hain, upstream programs ke
   wrappers nahi. Har module yahi likhta hai.
6. **Concurrency** — us waqt 650g/650h/650i par doosre sessions kaam kar rahe
   the; is batch ne `650j` id li, aur un ki files ko haath nahi lagaya
   (`_quarantine/batch_id_collision_2026-12-16/` me sirf apni files ka record).
