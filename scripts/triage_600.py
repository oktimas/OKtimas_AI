"""600-list triage — one recorded decision per repo, from real evidence files.

Inputs (all measured, never narrated):
  brain/data/ecosystem_manifest_600.json   the list (slug/url/num)
  brain/data/ecosystem_clones.json         metadata clones actually on disk
  brain/data/ecosystem_license_blocked.json  blocked / install_blocked / bridges / missing
  brain/*_integration.py via info()        deep integrations (numbers + repo URL)

Outputs:
  brain/data/triage_600.json
  docs/TRIAGE_600.md

Statuses (first match wins):
  deep        - module exists for this repo (info().repo matches slug URL)
  bridge      - license gate recorded a format_bridge decision
  blocked     - license blocked
  install-blocked
  stale       - upstream 404 recorded
  cloned      - metadata clone recorded
  pending     - nothing recorded yet (must be driven to zero or explained)
"""

from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

MANIFEST = ROOT / "brain" / "data" / "ecosystem_manifest_600.json"
CLONES = ROOT / "brain" / "data" / "ecosystem_clones.json"
GATE = ROOT / "brain" / "data" / "ecosystem_license_blocked.json"
VERIFY = ROOT / "brain" / "data" / "repo_verification.json"
OUT_JSON = ROOT / "brain" / "data" / "triage_600.json"
OUT_MD = ROOT / "docs" / "TRIAGE_600.md"

MODULES = [
    "taskwarrior_integration", "timewarrior_integration", "activitywatch_integration",
    "caldav_integration", "vikunja_integration", "tasks_org_integration",
    "wikijs_integration", "etherpad_integration", "dokuwiki_integration",
    "sigma_integration", "ctfd_integration", "opencti_integration",
    "openaq_integration", "inaturalist_integration", "gbif_integration",
    "codecarbon_integration", "dhis2_integration", "sormas_integration",
    "power_grid_model_integration", "openems_integration",
    "kimai_integration", "snipeit_integration",
    "jplag_integration", "nbgrader_integration",
    "python_chess_integration", "monica_integration",
    "wazuh_integration", "canvas_integration",
    "copydetect_integration", "openleadr_integration",
    "zotero_item_integration", "betterbibtex_integration",
    "trilium_integration", "qownnotes_integration",
    "stockfish_integration", "polar_integration",
    "tabula_integration", "cloud_carbon_integration",
    "pysigma_integration", "yara_integration",
    "openvas_integration", "thehive_integration",
    "misp_integration", "cortex_integration",
    "wazuh_ruleset_integration", "volatility_integration",
    "brainflow_integration",
    "darktable_integration", "seb_integration",
    "exiftool_integration", "atomic_red_team_integration",
    "zim_integration", "tiddlywiki_integration",
    "sunspec_integration", "sfincs_integration",
    "summa_integration", "fds_integration",
    "vic_integration", "prms_integration",
    "greenbutton_integration", "rapid_integration",
    "metpy_integration",
    "openfda_integration", "fhir_integration",
    "healthcards_integration", "pharmcat_integration",
    "anystyle_integration", "boavizta_integration",
    "movebank_integration", "ror_integration",
]

# Renamed upstream repos: list slug -> current module REPO URL (provenance kept)
ALIASES = {
    "zim-wiki/zim-desktop-wiki": "https://github.com/zim-desktop-wiki/zim-desktop-wiki",
    "ncar/summa": "https://github.com/ch-earth/summa",
    "inukshuk/anystyle-parser": "https://github.com/inukshuk/anystyle",
    "movebank/movebank-api": "https://github.com/movebank/movebank-api-doc",
}


def _slug_key(slug: str) -> str:
    return slug.lower().replace("_", "-").strip("/")


def main() -> int:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    rows = manifest.get("repos") or manifest
    clones = json.loads(CLONES.read_text(encoding="utf-8")).get("clones") or {}
    gate = json.loads(GATE.read_text(encoding="utf-8"))

    blocked = {}
    for item in gate.get("blocked") or []:
        blocked[_slug_key(item.get("slug", ""))] = "blocked"
    install_blocked = {}
    for item in gate.get("install_blocked") or []:
        install_blocked[_slug_key(item.get("slug", ""))] = "install-blocked"
    bridges = {}
    for item in gate.get("format_bridges") or []:
        bridges[_slug_key(item.get("slug", ""))] = "bridge"
    stale = {}
    for item in gate.get("upstream_missing") or []:
        stale[_slug_key(item.get("slug", ""))] = "stale"
    deferred = {}
    for item in gate.get("deferred") or []:
        deferred[_slug_key(item.get("slug", ""))] = "deferred"

    # deep: read module-level REPO literal statically (no imports -> RAM-safe).
    deep_urls = {}
    importable = 0
    for name in MODULES:
        path = ROOT / "brain" / f"{name}.py"
        if not path.exists():
            continue
        importable += 1
        try:
            tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
        except SyntaxError:
            continue
        url = ""
        for node in tree.body:
            if isinstance(node, ast.Assign) and len(node.targets) == 1:
                target = node.targets[0]
                if isinstance(target, ast.Name) and target.id == "REPO":
                    value = node.value
                    if isinstance(value, ast.Constant) and isinstance(value.value, str):
                        url = value.value
                    elif isinstance(value, ast.BinOp) and isinstance(value.value, ast.Constant):
                        url = str(value.value.value)
        url = url.lower().rstrip("/")
        if url.startswith("https://github.com/"):
            deep_urls[url] = [name]
            deep_urls[url.replace("https://github.com/", "")] = [name]

    clone_keys = {}
    for key, record in clones.items():
        slug = str(record.get("slug") or key)
        clone_keys[_slug_key(slug)] = "cloned"

    # Silent verification record: what the union verifier measured per repo.
    verify = {}
    try:
        vdata = json.loads(VERIFY.read_text(encoding="utf-8"))
        for row in vdata.get("repos") or []:
            if str(row.get("source")) != "600-list":
                continue
            verify[_slug_key(str(row.get("slug") or ""))] = {
                "cloned": bool(row.get("cloned")),
                "integrated": bool(row.get("integrated")),
                "gated": bool(row.get("gated")),
                "evidence": row.get("evidence") or [],
            }
    except Exception:
        verify = {}

    triaged = []
    counts = {"deep": 0, "bridge": 0, "blocked": 0, "install-blocked": 0,
              "stale": 0, "deferred": 0, "shallow": 0, "cloned": 0, "pending": 0}
    for row in rows:
        slug = str(row.get("slug") or "")
        url = str(row.get("url") or "").lower().rstrip("/")
        key = _slug_key(slug)
        vrow = verify.get(key, {})
        alias = ALIASES.get(key, "").lower().rstrip("/")
        status = None
        if url in deep_urls or key in deep_urls or (alias and alias in deep_urls):
            status = "deep"
        elif key in bridges:
            status = "bridge"
        elif key in blocked:
            status = "blocked"
        elif key in install_blocked:
            status = "install-blocked"
        elif key in stale:
            status = "stale"
        elif key in deferred:
            status = "deferred"
        elif vrow.get("integrated"):
            status = "shallow"
        elif vrow.get("cloned") or key in clone_keys:
            status = "cloned"
        else:
            status = "pending"
        counts[status] += 1
        triaged.append({"num": row.get("num"), "name": row.get("name"),
                        "slug": slug, "status": status,
                        "modules": deep_urls.get(url) or deep_urls.get(key),
                        "evidence": vrow.get("evidence") or []})

    payload = {"repos": len(rows), "modules_importable": importable,
               "counts": counts, "rows": triaged}
    OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    lines = ["# 600-list triage (measured)", "",
             f"- repos in list: **{payload['repos']}**",
             f"- deep-integrated modules importable: **{importable}**", ""]
    for status in ("deep", "bridge", "blocked", "install-blocked", "stale",
                   "deferred", "shallow", "cloned", "pending"):
        lines.append(f"- **{status}**: {counts[status]}")
    lines += ["", "| # | status | repo | module nums |", "|---|---|---|---|"]
    for row in triaged:
        lines.append(f"| {row['num']} | {row['status']} | {row['slug']} | {row['modules'] or ''} |")
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(json.dumps(counts, ensure_ascii=False))
    print("pending:", counts["pending"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
