# Batch-14 — dead links & licence verification (2026-12-10)

Har number ke liye **evidence** neeche hai. Koi "probably" nahi: jo check nahi hua
wo `unverified` likha hai.

## 1. Dead upstreams (GitHub ne 404 diya)

| # | List entry | Check | Result |
|---|---|---|---|
| 23 | `anmol098/waka-box` | GitHub API `/repos/anmol098/waka-box` | **HTTP 404** — repo maujood nahi |
| 24 | `ivanskiy/TomatoBar` | `HEAD https://github.com/ivanskiy/TomatoBar` | **HTTP 404** |
| 26 | `MindfulnessAtTheComputer/mindfulness-at-the-computer` | `HEAD` | **HTTP 404** |
| 30 | `gnumdk/kapow` | `HEAD` | **HTTP 404** |

In ke liye koi adapter nahi banaya — clone/card bhi "not found" hi rahega.
(Aap ki list me in par `(check karo)` likha tha — jawab: **404**.)

## 2. Live, magar licence unverified

| # | Repo | Kya check hua | Nateeja |
|---|---|---|---|
| 19 | `KDE/ktimetracker` | `LICENSE`, `LICENSE.md`, `LICENSE.txt`, `COPYING`, `LICENCE`, `LICENSE.rst`, `LICENSE-MIT`, `LICENSE-APACHE` (main+master) | koi file nahi mili; GitHub API `license = null` → **unverified** |

GPL-2.0+ KDE convention hota hai, magar **convention proof nahi** — is liye
adapter banate waqt code copy nahi hoga, aur info() me `license_unverified`
likha jayega.

## 3. Verified licences (probed via raw LICENSE + title-first classifier)

| # | Repo | Licence | Evidence (first words of file) |
|---|---|---|---|
| 4 | ActivityWatch/activitywatch | MPL-2.0 | "Mozilla Public License Version 2.0" |
| 5 | ActivityWatch/aw-webui | MPL-2.0 | same |
| 6 | ActivityWatch/aw-server | MPL-2.0 | same |
| 7 | wakatime/wakatime-cli | BSD-3-Clause | "BSD 3-Clause License … Neither the name" |
| 8 | johannesjo/super-productivity | MIT | "MIT License Copyright (c) 2018 Johannes Millan" |
| 9 | hovancik/stretchly | BSD-2-Clause | "Copyright (c) 2016-, Jan Hovancik …" (koi "Neither the name" nahi) |
| 10 | rcaelers/workrave | GPL-3.0 | "GNU GENERAL PUBLIC LICENSE Version 3" |
| 11 | slgobinath/SafeEyes | GPL-3.0 | same |
| 12 | GothenburgBitFactory/taskwarrior | MIT | "The MIT License" |
| 13 | GothenburgBitFactory/timewarrior | MIT | "MIT license" |
| 15 | todotxt/todo.txt-cli | GPL-3.0 | "GNU GENERAL PUBLIC LICENSE Version 3" |
| 16 | ransome1/sleek | MIT | "MIT License Copyright (c) 2021 to present Robin Ahle" |
| 17 | TailorDev/Watson | MIT | "The MIT License (MIT) Copyright (c) 2015 Tailordev" |
| 18 | projecthamster/hamster | GPL-3.0 | "GNU GENERAL PUBLIC LICENSE Version 3" |
| 20 | toggl-open-source/toggldesktop | BSD-3-Clause | "Copyright (c) 2019, TOGGL LLC … Neither the name" |
| 21 | toggl/toggl-button | Apache-2.0 | "Apache License Version 2.0, January 2004" |
| 22 | athul/waka-readme | MIT | "MIT License Copyright (c) 2020 ATHUL CYRIAC AJAY" |
| 25 | amitmerchant1990/pomolectron | MIT | "The MIT License (MIT) Copyright (c) 2016 Amit Merchant" |

## 4. Dobara chalane ka tareeqa

```bash
python scripts/license_probe.py <owner/repo> [<owner/repo> ...]
python scripts/license_probe.py --file docs/repo_queue_parts/batch14_list_2026-12-07.txt
python scripts/batch14_license_recheck.py --dry-run     # mashkook rows
```

Classifier: `brain/license_detect.py` (title-first; MPL->GPL aur BSD-3->BSD-2 wala
purana bug isi ki wajah se aata tha).
