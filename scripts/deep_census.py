"""Deep-integration census — measures the REAL state of every deep batch.

For each module: import it, call info(), verify every `native_tools` entry exists
in brain.tool_registry.TOOLS and is callable, and count tests.

Output: docs/DEEP_CENSUS.md + brain/data/deep_census.json (measured, not narrated).

Usage: python scripts/deep_census.py
"""

from __future__ import annotations

import importlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

MODULES = [
    # batch 1
    "taskwarrior_integration", "timewarrior_integration", "activitywatch_integration",
    # batch 2
    "caldav_integration", "vikunja_integration", "tasks_org_integration",
    # batch 3
    "wikijs_integration", "etherpad_integration", "dokuwiki_integration",
    # batch 4
    "sigma_integration", "ctfd_integration", "opencti_integration",
    # batch 5
    "openaq_integration", "inaturalist_integration", "gbif_integration",
    # batch 6
    "codecarbon_integration", "dhis2_integration", "sormas_integration",
    # batch 7
    "power_grid_model_integration", "openems_integration",
    # batch 8
    "kimai_integration", "snipeit_integration",
    # batch 9
    "jplag_integration", "nbgrader_integration",
    # batch 10
    "python_chess_integration", "monica_integration",
    # batch 11
    "wazuh_integration", "canvas_integration",
    # batch 12
    "copydetect_integration", "openleadr_integration",
    # batch 13
    "zotero_item_integration", "betterbibtex_integration",
    # batch 14
    "trilium_integration", "qownnotes_integration",
    # batch 15
    "stockfish_integration", "polar_integration",
    # batch 16
    "tabula_integration",
    # batch 17
    "cloud_carbon_integration",
    # batch 18
    "pysigma_integration", "yara_integration",
    # batch 19
    "openvas_integration", "thehive_integration",
    # batch 20
    "misp_integration", "cortex_integration",
    # batch 21
    "wazuh_ruleset_integration", "volatility_integration",
    # batch 22
    "darktable_integration", "seb_integration",
    # batch 23
    "exiftool_integration", "atomic_red_team_integration",
    # batch 24
    "zim_integration", "tiddlywiki_integration",
    # batch 25
    "sunspec_integration", "sfincs_integration",
    # batch 26
    "summa_integration", "fds_integration",
    # batch 27
    "vic_integration", "prms_integration",
    # batch 28
    "greenbutton_integration", "rapid_integration",
    # batch 29
    "metpy_integration",
    # batch 30
    "openfda_integration", "fhir_integration",
    # batch 31
    "healthcards_integration", "pharmcat_integration",
    # batch 32
    "anystyle_integration", "boavizta_integration",
    # batch 33
    "movebank_integration", "ror_integration",
    # depth wave 1 (agent frameworks, real engine tier)
    "depth_wave1_engines",
]

TEST_FILES = {
    "batch1": "test_time_tracking_batch.py",
    "batch2": "test_calendar_batch.py",
    "batch3": "test_cms_wiki_batch.py",
    "batch4": "test_security_batch.py",
    "batch5": "test_citizen_science_batch.py",
    "batch6": "test_health_infra_batch.py",
    "batch7": "test_energy_batch.py",
    "batch8": "test_hr_erp_batch.py",
    "batch9": "test_education_batch.py",
    "batch10": "test_gaming_crm_batch.py",
    "batch11": "test_security_canvas_batch.py",
    "batch12": "test_batch12_formats.py",
    "batch13": "test_batch13_citations.py",
    "batch14": "test_batch14_notes.py",
    "batch15": "test_batch15_uci_polar.py",
    "batch16": "test_batch16_pdf.py",
    "batch17": "test_batch17_cloudcarbon.py",
    "batch18": "test_batch18_yara_sigma.py",
    "batch19": "test_batch19_openvas_hive.py",
    "batch20": "test_batch20_misp_cortex.py",
    "batch21": "test_batch21_wazuh_vol.py",
    "batch22": "test_batch22_xmp_seb.py",
    "batch23": "test_batch23_exif_art.py",
    "batch24": "test_batch24_zim_tiddly.py",
    "batch25": "test_batch25_sunspec_sfincs.py",
    "batch26": "test_batch26_summa_fds.py",
    "batch27": "test_batch27_vic_prms.py",
    "batch28": "test_batch28_gb_rapid.py",
    "batch29": "test_batch29_metpy.py",
    "batch30": "test_batch30_openfda_fhir.py",
    "batch31": "test_batch31_shc_pharmcat.py",
    "batch32": "test_batch32_anystyle_boavizta.py",
    "batch33": "test_batch33_movebank_ror.py",
    "depth_wave1": "test_depth_wave1.py",
}


def main() -> int:
    from brain.tool_registry import TOOLS

    rows = []
    failures = []
    total_tools = 0
    for name in MODULES:
        mod_name = f"brain.{name}"
        record = {"module": name}
        try:
            module = importlib.import_module(mod_name)
        except BaseException as exc:
            record["error"] = f"import failed: {type(exc).__name__}: {exc}"
            failures.append(record)
            rows.append(record)
            continue
        info_fn = getattr(module, "info", None)
        if not callable(info_fn):
            record["error"] = "no info()"
            failures.append(record)
            rows.append(record)
            continue
        try:
            info = info_fn()
        except BaseException as exc:
            record["error"] = f"info() raised: {type(exc).__name__}: {exc}"
            failures.append(record)
            rows.append(record)
            continue
        native = list(info.get("native_tools") or [])
        missing = [tool for tool in native if tool not in TOOLS]
        not_callable = []
        for tool in native:
            entry = TOOLS.get(tool)
            if isinstance(entry, dict) and callable(entry.get("func")):
                continue
            not_callable.append(tool)
        record.update({
            "repos": info.get("numbers") or [info.get("number")],
            "license": info.get("license"),
            "available": info.get("available"),
            "tools": len(native),
            "missing_tools": missing,
            "not_callable": not_callable,
        })
        total_tools += len(native)
        if missing or not_callable or not info.get("available"):
            failures.append(record)
        rows.append(record)

    tests_dir = ROOT / "tests"
    test_summary = {}
    for batch, filename in TEST_FILES.items():
        path = tests_dir / filename
        count = 0
        if path.exists():
            text = path.read_text(encoding="utf-8", errors="replace")
            count = len(re.findall(r"^\s*def test_", text, flags=re.M))
        test_summary[batch] = {"file": filename, "exists": path.exists(), "tests": count}

    payload = {
        "modules": len(MODULES),
        "modules_ok": sum(1 for r in rows if "error" not in r and not r.get("missing_tools")
                          and not r.get("not_callable")),
        "tools": total_tools,
        "registry_size": len(TOOLS),
        "failures": failures,
        "rows": rows,
        "tests": test_summary,
        "total_tests": sum(v["tests"] for v in test_summary.values()),
    }

    out_json = ROOT / "brain" / "data" / "deep_census.json"
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    lines = ["# Deep integration census (measured)", "",
             f"- modules: **{payload['modules']}** ({payload['modules_ok']} OK)",
             f"- tools verified in registry: **{payload['tools']}** "
             f"(registry total: {payload['registry_size']})",
             f"- test functions across batch files: **{payload['total_tests']}**",
             f"- failures: **{len(failures)}**", "",
             "| module | repos | license | tools | missing |", "|---|---|---|---|---|"]
    for row in rows:
        if "error" in row:
            lines.append(f"| {row['module']} | – | – | – | ERROR: {row['error']} |")
            continue
        lines.append(f"| {row['module']} | {row.get('repos')} | {row.get('license')} | "
                     f"{row.get('tools')} | {', '.join(row.get('missing_tools') or []) or '–'} |")
    out_md = ROOT / "docs" / "DEEP_CENSUS.md"
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(json.dumps({k: payload[k] for k in ("modules", "modules_ok", "tools",
                                              "registry_size", "total_tests")},
                     ensure_ascii=False))
    for failure in failures:
        print("FAIL:", failure.get("module"), failure.get("error") or
              failure.get("missing_tools") or failure.get("not_callable"))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
