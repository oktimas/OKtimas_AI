# Empire batch #547 — Hassan's fourth repo list (2026-12-06)

**Scope**: the exact 547 repos Hassan pasted (algorithms + awesome lists + model
families + medical/bio/chem/materials science + OS/container/e-commerce + Rust
CLI tooling). Numbers are the user's numbers and are never renumbered.

## What was added

| File | Role |
|---|---|
| `brain/data/empire_user_list_547.txt` | source of truth: `num\|owner/repo`, 547 rows, never edited by scripts |
| `brain/user_batch_547.py` | loader + evidence-based overlap audit + agent tracker tool |
| `brain/programme_lesson_547.py` | generated immutable slug tuple (SHA-256 pinned) |
| `brain/lesson_547_specs{,_a,_b,_c,_d}.py` | curated `(domain, summary)` for every one of the 547 |
| `brain/empire_domains_lesson_547.py` | two new domains: `catalog-registry`, `3d-reconstruction` |
| `brain/empire_impl_lesson_547.py` | native stdlib ops for those domains (6 ops) |
| `brain/empire_<slug>_integration.py` | one generated module per newly seeded repo |
| `scripts/gen_programme_lesson_547.py` | list file -> canon tuple (`--check`) |
| `scripts/resolve_lesson_547_licenses.py` | GitHub licence resolution, resume-safe, never guesses |
| `scripts/seed_lesson_547_specs.py` | merge-safe manifest seeding (existing rows untouched) |
| `scripts/build_lesson_547_integrations.py` | generates/renews the per-repo modules (`--check`) |
| `tests/test_empire_batch_547.py` | list, specs, canon/manifest, module contract, ops, registry, licence honesty |
| `brain/programme_canon.py` | appends this batch after the 550 anchor + approved extensions |
| `brain/empire_repos.py` | merges the two new domains with `setdefault` (no redefinition) |

## Integration style (and why not a copy)

This repo's convention (proven on the 550 anchor and the #221-#860 batch) is
**native offline integration**: a generated module per repo whose ops dispatch to
shared house implementations in `brain/reasoning_impl`, `domain_impl`,
`specialized_impl`, `toolchain_impl`, … and, for this batch, the two new
impl sets.

Reasons this is the right style here:

1. **Licence-safe** — no upstream source is copied, so GPL/AGPL repos (Linux,
   Odoo, ERPNext, Wine, QEMU, Magento, WooCommerce, FreeScout, …) can be
   integrated without contaminating the project licence. Attribution for every
   repo lives in its module header and in `INFO`.
2. **Disk-safe** — the machine has ~3 GB free. A `--depth 1` clone of 547 repos
   (several are 1-4 GB repositories: Linux, FreeBSD, QEMU, Xen, Magento, Odoo,
   nixpkgs) would need tens of GB. Nothing is cloned automatically; the
   integration works offline and needs no upstream checkout.
3. **No duplicate code** — 547 repos reuse the existing op vocabulary; only the
   two genuinely new capability families got new ops.

If you later want the upstream source locally for a specific repo, clone exactly
that one on demand (never all 547):

```bash
git clone --depth 1 --filter=blob:none https://github.com/<owner>/<repo> data/repo_cache/<repo>
```

## New capability families

`catalog-registry` (awesome lists, public APIs, self-hosted indexes):

| Op | What it does |
|---|---|
| `catalog_search(entries, query, k, tags)` | deterministic token ranking over name/description/url/tags with exact-phrase bonus |
| `catalog_entry(name, description, url, license, tags, category)` | validates + normalises one catalogue card, warns on `http://`, missing name/url, tag bloat |
| `catalog_audit(entries, required)` | duplicate names/urls, missing fields, insecure links, clean ratio |

`3d-reconstruction` (NeRF / Gaussian splatting / image-to-3D):

| Op | What it does |
|---|---|
| `scene_plan(images, method, quality, gpu_mb)` | steps + time + GPU-memory estimate, warns on <12 views or insufficient VRAM |
| `splat_budget(gaussians, bytes_per_gaussian, budget_mb, target_fps)` | memory, headroom, max splats for budget, FPS estimate, pruning advice |
| `camera_plan(views, radius, height, mode, fov_deg)` | camera ring positions, angular overlap, coverage-gap warnings |

## How to use

```python
from brain import empire_repos as er
info = er.tools()["empire_qwenlm_qwen3"]["func"](op="demo")
er.tools()["empire_public_apis_public_apis"]["func"](
    op="catalog_search",
    entries=[{"name": "Public APIs", "description": "free APIs", "url": "https://github.com/public-apis/public-apis"}],
    query="free api", k=3)
er.tools()["empire_graphdeco_inria_gaussian_splatting"]["func"](
    op="splat_budget", gaussians=2000000, budget_mb=8192)
```

Tracker (overlap + queue):

```python
from brain.user_batch_547 import tool_user_batch_547
tool_user_batch_547("status")     # states + counts
tool_user_batch_547("audit", 20)  # per-repo evidence (module/canon/manifest/clone)
tool_user_batch_547("missing", 20)
```

## Licence policy

Every repo gets a licence row from `scripts/resolve_lesson_547_licenses.py`:

1. GitHub API `license.spdx_id` (authoritative, `verified: true`)
2. raw `LICENSE` / `COPYING` on the default branch, classified locally
3. otherwise `unverified` / `NOASSERTION` with a reason — never invented

`NOT-FOUND` means the GitHub API returned 404 (renamed/removed repo); those rows
are reported, not hidden.

## Verification

```bash
python scripts/gen_programme_lesson_547.py --check        # 0 = canon tuple fresh
python scripts/build_lesson_547_integrations.py --check   # 0 = every module fresh
python -m unittest tests.test_empire_batch_547 -v         # list/specs/canon/modules/ops
python scripts/audit_empire_ops.py                        # every op resolves on real input
python scripts/precommit_check.py --all                   # syntax / secrets / guards
python scripts/verify.py --allow-onedrive                 # GREEN gate
```

## Honest limits

* The integrations are **native re-implementations of the capability**, not the
  upstream code. Anything that needs a GPU kernel, a trained checkpoint or a
  database server (DeepGEMM, FlashMLA, 3FS, MONAI training, Odoo runtime) is
  represented by planning/analysis ops, not by executing the upstream stack.
* Licences resolved through the API are recorded, but a licence is **not** a
  legal opinion; the project copies no upstream source, which is what keeps the
  restrictive ones safe.
* 547 repos are registered, but each one's *depth* varies with its domain ops —
  a model-family repo gets model-card/config/quant/training review, not model
  weights.
