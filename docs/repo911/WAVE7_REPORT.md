# repo911 — Wave 7 Report (2026-12-23)

> Is wave me asli masla **stale clone map** tha: 62 phantom paths + 53 stale D
> entries. Ab **355/911 real clones, 0 phantom**. Tarball store E: (USB) + T:
> (1 TB TeraBox) par chalta hai, remote drives ke vanish hone par dynamic
> re-pick karta hai. Per-repo tests ab git me tracked hain.

---

## 1. Clone map — phantom paths khatam

Pehle report 355 clones kehti thi magar core sirf **192 real** resolve karta tha:
- **62 phantom** — F: (USB) unmounted tha magar purani CLONEMAP abhi bhi 168 F:
  entries dikha rahi thi.
- **53 stale** — D: par 3,066 dirs hain magar map me 1,812 (kuch delete/move ho gaye).

**Fix (`brain/repo911_core.py::_index`):**
1. Jo root ab mounted nahi → table drop.
2. Jo local disk fast hai (D: 3,066 dirs = **0.01 s**) → live listing se map
   intersect; jo entry ab disk par nahi wo hata di.
3. Jo root slow hai (USB/CloudStore 40–165 s) → map par bharosa, live probe nahi.

**Natija:** `core.clone_dir` → **355 real, 0 phantom** (audit bhi wahi dikhata hai).

## 2. Clone scan fast ho gaya

`repo911_clone_scan.py` pehle har dir par nested `scandir` karta tha (killed-clone
empty dir check) — USB par 165 s. Ab sirf `listdir`:
`D 3,066 (0.0 s) · E 13 (0.0 s) · F unmounted`. Map: **3,079 clones**.

## 3. Drive churn — reality

Is hafte drives badalte rahe: `P:` 15 GB cloud → unmount → `E:` 30 GB USB →
`T:` 1 TB TeraBox (1,023 GB free, flicker karta hai) → F: corrupt/unmounted.
Is liye:
- Core ke tarball roots **har drive letter** scan karte hain (A–Z) aur jo store
  hit hua use pehle rakh dete hain.
- Downloader **dynamic re-pick** karta hai: store gayab ho to doosra store chun
  leta hai; write fail par 3× retry (TeraBox par transient `FileNotFoundError`
  dekha gaya).
- File kisi bhi mounted store me mile to dobara download nahi hoti.

## 4. Tarball store ki honest haalat

| metric | value |
|---|---|
| ledger entries | 135+ |
| **physically present (mounted store)** | **46** (E: 38 · T: 8) |
| purane 89 ledger entries | P: cloud par the — drive unmount hone se gayab |
| archive size (ledger) | 378.7 MB |

Audit ab ledger par nahi, **core.tarball_path** se actual presence ginti hai — jo
nahi hai wo "present" nahi dikhta. Download T:/E: par resume ho raha hai.

## 5. Per-repo tests ab tracked

190 `tests/test_repo911_*.py` files Dec 7 wave se untracked thin (sirf adapters
commit hue the). Ab commit `8a15c711` me **204 files** (tests + clone map fixes)
git me hain — fresh checkout se poora suite reproducible.

## 6. Capability truth (measured 2026-12-23)

| level | repos |
|---|---|
| index | 841 |
| documented | 63 |
| upstream-gone | 6 |
| metadata-only | 1 |
| **runnable** | 0 (koi CLI PATH par nahi mila is run me) |
| **buildable hint** | **73** |
| clones | 355 |
| tarballs present | 46 |

## 7. Verification

| check | natija |
|---|---|
| CI gate | **OK** — 911/911 adapters, all shared-core, registry wired |
| repo911 clone/tarball test | 10/10 OK |
| tool_index tests | 20/20 OK |
| regressions (empire_hint/programme_b2/tool_hint) | 54/54 OK |

## 8. Baqi (imaandari se)

- **Tarball full source**: tier A 334 me se 46 present; baqi T: par download ho
  raha hai (drive flicker karta hai). Tier B (176, 28.6 GB) aur C (67, 59.5 GB)
  abhi storage/speed ke liye practical nahi.
- **Clones 355/911**: cloud par git clone lock-fail hota hai; local D: bhar chuka.
- **1 metadata-only** (#813 OneBusAway — README 404 upstream).
- **6 upstream-gone** (404 verified, substitute nahi).
- **Registry** 27k+ tools: discovery (`tool_find`) + prompt_tools + grouping done.
- **Super Guard** default monitor (log-only) hai; 1,139 side-effect tools me se
  38 par visible gate — review queue `docs/TOOL_SAFETY_AUDIT.md` me.
