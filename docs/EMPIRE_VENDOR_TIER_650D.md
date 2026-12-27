# EMPIRE VENDOR TIER — 650d clones (2026-12-18)

Hassan ki 9wi list (650d) ke 554 unique repos ke **clones se bana hua evidence
tier**. Native tier (`brain/empire_<slug>_integration.py`) upstream ka code copy
nahi karta; ye tier sirf **facts** rakhta hai taake aage koi vendoring decision
licence dekh kar ho — andaza se nahi.

## Kya hai / kya nahi hai

**Hai:** har clone ka asli SPDX licence (LICENSE/COPYING file se text-match),
vendoring class, dominant language, manifests (package.json, pyproject.toml,
Cargo.toml, go.mod, pubspec.yaml, action.yml, ...), entrypoints, README heading,
aur ye ke working tree disk par hai ya sirf metadata clone.

**Nahi hai:** upstream ka koi bhi code, koi install, koi run. Legal decision bhi
ye tier khud nahi leta — sirf class deta hai.

## Vendoring classes (kaise decide hoti hai)

| class | licences | matlab |
|---|---|---|
| `public-domain` | CC0-1.0, Unlicense | bina shart use ho sakta hai (attribution bhi nahi lazmi) |
| `permissive-attribution` | MIT, Apache-2.0, BSD-2/3, ISC, CC-BY-4.0 | use ho sakta hai, attribution + (Apache me) NOTICE lazmi |
| `weak-copyleft-review` | MPL-2.0, LGPL-3.0, EPL-2.0 | file-level copyleft — separate file rakh kar use ho sakta hai, legal review chahiye |
| `strong-copyleft-review` | GPL-2.0/3.0, AGPL-3.0 | poora project GPL ho jata hai — sirf alag process/bridge, review ke baad |
| `unknown` | LICENSE file nahi mili ya metadata-only clone | **vendor nahi** — pehle source clone + licence verification |

## Aaj ke asli numbers (`brain/data/empire_vendor_650d.json`)

| | |
|---|---|
| Scanned repos | **554** |
| Working tree (inspectable) | **366** |
| Licence file se verified | **326** |
| Manifests mile | **281** |

| class | repos |
|---|---|
| `permissive-attribution` | **282** |
| `strong-copyleft-review` | **32** |
| `weak-copyleft-review` | **10** |
| `public-domain` | **2** |
| `unknown` | **228** (188 metadata-only clone + 40 source jinki LICENSE file nahi) |

**Languages (top):** Markdown 62, TypeScript 59, Go 37, YAML 36, Lua 35,
Dart 29, Python 27, JavaScript 14, C 12, HCL 9, PHP 8, Java 8, C++ 7, Rust 5
(+190 metadata-only jahan tree nahi).

## Agent kaise use kare

```python
from brain.tool_registry import TOOLS
TOOLS["empire_vendor"]["func"]("summary")
TOOLS["empire_vendor"]["func"]("lookup", slug="actions/checkout")
TOOLS["empire_vendor"]["func"]("list", klass="permissive-attribution", limit=20)
TOOLS["empire_vendor"]["func"]("gaps", limit=50)      # metadata-only repos
```

## Evidence

```
python scripts/build_vendor_index.py        # 554 scanned, index likha
python -m unittest tests.test_vendor_tier    # 11/11 OK
```

## Limitations (honest)

1. **228 `unknown`** — 188 repo ka sirf metadata clone hai (working tree nahi),
   40 source clone me LICENSE file hi nahi. In par vendoring ka faisla nahi ho
   sakta jab tak source clone + licence verify na ho.
2. Licence **text-match** se detect hoti hai; unusual/custom licences
   `unknown` rehti hain (guess nahi).
3. Entrypoints best-effort hain (package.json/pyproject/Cargo se), poora build
   graph nahi.
4. Ye tier kisi repo ko "safe to vendor" declare nahi karta — sirf class deta hai;
   final review insaan/legal ka kaam hai.
