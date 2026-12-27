# Incident + recovery: `brain/data/repo_cards.json` (2026-12-10)

## Kya hua

Is machine par ek hi waqt **kai sessions/agents** chal rahe the
(`run_until_complete.py`, `repo_sync_manager.py`, `clone_memory_repos.py`,
`cad690_clone.py`, `clone_wave_920.py`, plus mere licence/card fix scripts).
`repo_cards.json` ka poora file load → modify → dump pattern hai, aur lock
(`brain/data/repo_cards.lock`) sab writers izzat nahi karte.

Nateeja (measured, guess nahi):

| Waqt | Cards | Note |
|---|---|---|
| 14:45 | 2919 | mere pass ke snapshot ke mutabiq |
| 16:2x | 127 | lost update — kisi writer ne purana chhota dict dump kar diya |
| 17:2x | 3731 | doosre session ne `docs/REPO_CARD_LOG.md` se metadata-only rebuild kiya |

Yani file ka size wapas barh gaya, **magar sach badal gaya**: 3731 cards me se
`present: true` **zero** hain, chahe disk par ~1861 clone dirs maujood hain.
Cards ne "cloned" hona bhula diya.

## Kya kiya (recovery)

1. **`scripts/rebuild_cards_from_clones.py`** — disk se sach: har
   `D:\OKTIMAS_REPOS\<owner>__<repo>` / `F:\OKTIMAS_REPOS\...` dir scan hoti hai
   (languages, manifests, test dirs, LICENSE -> SPDX, size, HEAD commit) aur
   card `present: true` ke sath banti hai. **Koi network nahi.**
   Safety: shrink guard (chhota set likhne se refuse), atomic replace,
   lock-aware (zinda writer ho to sirf snapshot likhta hai).
2. Snapshot hamesha alag file me: `brain/data/repo_cards.rebuild.json` —
   shared file ko chhere bagair recover karne ka rasta.
3. `scripts/progress_snapshot.py` — ek command me sach: kitne licence-verified,
   kitne dead, kitne cards, kitne clone, kitne deep adapters, disk free.

## Sabak (aage ke liye rule)

- Cards **derived** data hain: truth = disk (clones) + audit (licences). File
  kho jaye to rebuild ho jati hai — isi liye rebuild script repo me hai.
- Jo bhi script cards likhe, wo **lock le** aur **shrink guard** rakhe.
- Ek waqt me ek hi writer. Agar koi zinda lock rakhe to doosra sirf snapshot
  likhe.

## Abhi ke numbers

`python scripts/progress_snapshot.py` chalao — wo live sach deta hai
(cards current vs rebuild snapshot, clones, dead links, deep adapters, disk).
