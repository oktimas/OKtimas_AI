# -*- coding: utf-8 -*-
"""Galaxy engine — 890-repo mission ka core (Tier-0, read-only, no surprises).

Design (kyun aisa):
  * Har repo ka data `brain/galaxy/catalog/<band>.py` me SPEC dicts ke roop me
    hai (generated from manifest + live GitHub metadata + curated overrides).
  * Behaviour YAHAN ek jagah hai — 583 repos ke liye code duplicate nahi hota.
  * Kuch bhi execute nahi hota: sirf probe (PATH/import/path check), info,
    guide (install raste) aur locate. Koi install/download/run nahi — wo future
    ops hain jin par approval chahiye hoga.

Public API:
    list_specs()                -> list[dict]
    get_spec(rid)               -> dict | None
    probe(spec)                 -> dict
    info(spec)                  -> dict
    guide(spec)                 -> str
    dispatch(rid, op, text)     -> dict|str   (registry tools isi ko call karte)
"""
from __future__ import annotations

import importlib
import json
import os
import platform as _platform
import shutil
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE, "data", "galaxy")
CLONES_STATE = os.path.join(DATA_DIR, "clones.json")

OWN_OPS = ("info", "probe", "guide", "locate", "spec", "plan", "run")

# Wave 2 — sirf ye "verify" commands kabhi chal sakti hain (read-only versions).
# Koi install/configure/daemon start nahi. Har run ke liye text me "confirm"
# + env OKTIMAS_GALAXY_ALLOW_RUN=1 lazmi hai.
SAFE_VERSION_FLAGS = ("--version", "-V", "version", "-v")

# clone/snapshot roots — jo drive mounted ho, wahan se dhoonda jata hai
CLONE_ROOTS = (
    os.environ.get("OKTIMAS_GALAXY_CLONES", ""),
    r"S:\OKTIMAS_GALAXY\repos",
    r"G:\OKTIMAS_GALAXY\repos",
    r"D:\OKTIMAS_GALAXY\repos",
    r"F:\OKTIMAS_GALAXY\repos",
    os.path.join(BASE, "repos"),
)

# repo-groups: har band ek module
BANDS = (
    "window_manager", "desktop_shell", "init_system", "mobile_os", "browser",
    "mail_groupware", "messaging", "file_transfer", "download_torrent",
    "music_player", "video_tv", "camera_nas", "backup_imaging", "disk_filesystem",
    "kernel_tracing_boot", "itam_rmm", "remote_ssh_network", "dfir_threatintel",
    "security_offensive", "smartcontract_audit", "crypto_wallet_web3",
    "knowledge_productivity", "finance", "media_3d_audio", "laser_cnc",
    "hw_fpga_embedded", "ham_radio_sdr", "cloud_distro", "android_ios",
    "gaming_media_server", "iot_mqtt", "identity_secrets",
    "packet_capture_emulation", "network_simulation", "k8s_networking",
    "k8s_tooling_containers", "virt_sdn_storage", "storage",
    "file_sync_terminal_monitoring", "debugging", "profiling_backup_certs",
    "web_servers_frameworks", "web_frameworks", "rack_async",
    "queues_workflow_mlops", "visualization", "general",
)

_cache: dict[str, object] = {}


def _log_failure(where: str, exc: BaseException) -> None:
    try:
        path = os.path.join(BASE, "logs", "galaxy_failures.log")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(f"{where}: {type(exc).__name__}: {exc}\n")
    except Exception:  # noqa: BLE001
        pass


def list_specs() -> list[dict]:
    """Saare SPECs (band modules se), id order me. Cache hota hai."""
    if "specs" in _cache:
        return _cache["specs"]  # type: ignore[return-value]
    specs: list[dict] = []
    for band in BANDS:
        name = f"brain.galaxy.catalog.{band}"
        try:
            if importlib.util.find_spec(name) is None:
                continue  # is band me koi repo nahi — normal
            mod = importlib.import_module(name)
        except Exception as exc:  # noqa: BLE001
            _log_failure(f"catalog.{band}", exc)
            continue
        for spec in getattr(mod, "SPECS", ()):  # pragma: no branch
            specs.append(dict(spec))
    specs.sort(key=lambda s: (s.get("id") or 0))
    _cache["specs"] = specs
    _cache["by_id"] = {s["id"]: s for s in specs}
    return specs


def get_spec(rid: int) -> dict | None:
    if "by_id" not in _cache:
        list_specs()
    return _cache["by_id"].get(int(rid))  # type: ignore[union-attr]


def current_platform() -> str:
    if sys.platform.startswith("win"):
        return "windows"
    if sys.platform == "darwin":
        return "macos"
    return "linux"


def _clones_state() -> dict:
    if "clones" in _cache:
        return _cache["clones"]  # type: ignore[return-value]
    state: dict = {}
    if os.path.isfile(CLONES_STATE):
        try:
            with open(CLONES_STATE, encoding="utf-8") as fh:
                state = json.load(fh)
        except Exception as exc:  # noqa: BLE001
            _log_failure("clones.json", exc)
            state = {}
    _cache["clones"] = state
    return state


def local_clone(rid: int) -> str | None:
    """Repo ka local clone/snapshot path (agar mojood hai).

    Cloud mounts (S:/G:) kabhi gayab ho jate hain — is liye recorded path ke
    ilawa fallback roots me slug bhi dhoonda jata hai (D:/F:/project repos).
    """
    state = _clones_state()
    row = (state.get("repos") or {}).get(str(rid)) or {}
    path = row.get("path") or ""
    if path and os.path.exists(path):
        return path
    spec = get_spec(rid) or {}
    slug = spec.get("slug") or ""
    if slug:
        for root in CLONE_ROOTS:
            for cand in (os.path.join(root, slug), os.path.join(root, slug + ".tar.gz")):
                if os.path.exists(cand):
                    return cand
    cand = spec.get("clone_path") or ""
    if cand and os.path.exists(cand):
        return cand
    return None


def probe(spec: dict) -> dict:
    """Kya ye repo is machine par mojood/usable hai? (koi side-effect nahi)"""
    plat = current_platform()
    platforms = spec.get("platforms") or ["any"]
    bins = {}
    for name in spec.get("binaries") or ():
        bins[name] = shutil.which(name) or ""
    mods = {}
    for name in spec.get("python_modules") or ():
        mods[name] = importlib.util.find_spec(name) is not None if _has_spec(name) else _has_import(name)
    clone = local_clone(spec.get("id") or 0)
    return {
        "id": spec.get("id"),
        "name": spec.get("name"),
        "platform": plat,
        "supported_platforms": platforms,
        "platform_supported": ("any" in platforms) or (plat in platforms),
        "binaries": bins,
        "binaries_found": sorted(k for k, v in bins.items() if v),
        "python_modules": mods,
        "python_modules_found": sorted(k for k, v in mods.items() if v),
        "local_clone": clone or "",
        "installed": bool(clone) or any(bins.values()) or any(mods.values()),
    }


def _has_spec(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except Exception:  # noqa: BLE001 — broken package metadata
        return False


def _has_import(name: str) -> bool:
    try:
        __import__(name)
        return True
    except Exception:  # noqa: BLE001
        return False


def info(spec: dict) -> dict:
    """Repo ka verified metadata + license + attribution."""
    return {
        "id": spec.get("id"),
        "name": spec.get("name"),
        "url": spec.get("url"),
        "category": spec.get("category"),
        "description": spec.get("description") or "",
        "license": spec.get("license") or "unknown",
        "license_policy": spec.get("license_policy") or "reference-only",
        "language": spec.get("language") or "",
        "stars": spec.get("stars") or 0,
        "archived": bool(spec.get("archived")),
        "default_branch": spec.get("default_branch") or "",
        "topics": spec.get("topics") or [],
        "platforms": spec.get("platforms") or ["any"],
        "safety": spec.get("safety") or "tier0-read-only",
        "attribution": spec.get("attribution") or "",
        "clone_path": local_clone(spec.get("id") or 0) or "",
        "notes": spec.get("notes") or "",
    }


def guide(spec: dict) -> str:
    """Is machine par is repo ko kaise chalayen / kahan dekhein."""
    pr = probe(spec)
    name = spec.get("name")
    lines = [f"### {spec.get('id')}. {name} — {spec.get('category')}", ]
    desc = spec.get("description") or "(upstream description nahi mila)"
    lines.append(f"  what : {desc}")
    lines.append(f"  url  : {spec.get('url')}")
    lic = spec.get("license") or "unknown"
    pol = spec.get("license_policy") or "reference-only"
    lines.append(f"  lic  : {lic} ({pol})")
    lines.append(f"  host : {pr['platform']} | supported: {', '.join(pr['supported_platforms'])}")
    if not pr["platform_supported"]:
        lines.append("  !! is host par upstream supported nahi — sirf reference/config help.")
    if pr["local_clone"]:
        lines.append(f"  local: {pr['local_clone']} (clone mojood)")
        for hint in spec.get("read_first") or ():
            lines.append(f"         padho: {hint}")
    else:
        lines.append("  local: clone abhi nahi — `galaxy_clone_fetch` (baad me) se ayega")
    if pr["binaries_found"]:
        lines.append(f"  bins : installed -> {', '.join(pr['binaries_found'])}")
    elif spec.get("binaries"):
        lines.append(f"  bins : missing -> {', '.join(spec.get('binaries') or ())}")
    for cmd in spec.get("install") or ():
        lines.append(f"  inst : {cmd}")
    for link in spec.get("docs") or ():
        lines.append(f"  docs : {link}")
    if spec.get("safety_note"):
        lines.append(f"  SAFE : {spec['safety_note']}")
    return "\n".join(lines)


def plan(spec: dict) -> dict:
    """Dry-run: is host par kya kya possible hai — koi execution nahi."""
    pr = probe(spec)
    plat = pr["platform"]
    install: list[str] = []
    for line in spec.get("install") or ():
        install.append(line)
    verify: list[str] = []
    for binary in pr.get("binaries_found") or ():
        verify.append(f"{binary} --version")
    for mod in (pr.get("python_modules") or {}):
        if pr["python_modules"].get(mod):
            verify.append(f"python -c \"import {mod}; print(getattr({mod}, '__version__', 'ok'))\"")
    return {
        "id": spec.get("id"),
        "name": spec.get("name"),
        "host": plat,
        "platform_supported": pr["platform_supported"],
        "install_hints": install,
        "verify_commands": verify,
        "docs": spec.get("docs") or [],
        "read_first": spec.get("read_first") or [],
        "safety_note": spec.get("safety_note") or "",
        "approval": "Tier 2 (install/configure) — user approval ke baghair nahi",
        "auto_executable": False,
    }


def run(spec: dict, text: str = "") -> dict:
    """Whitelisted read-only verify commands chalao (approval ke baad).

    Rules:
      * text me 'confirm' + env OKTIMAS_GALAXY_ALLOW_RUN=1 — warna sirf plan.
      * Sirf wohi commands jo `plan()` ne verify list me diye (version/import).
      * Har command par 8s timeout, output 400 chars tak.
    """
    import subprocess

    pl = plan(spec)
    approved = ("confirm" in (text or "").lower()
                and os.environ.get("OKTIMAS_GALAXY_ALLOW_RUN", "").strip() in ("1", "true", "yes"))
    if not approved:
        return {"needs_approval": True, "hint": "text me 'confirm' likho + env "
                                               "OKTIMAS_GALAXY_ALLOW_RUN=1 set karo",
                "would_run": pl["verify_commands"], "plan": pl}
    results = []
    for cmd in pl["verify_commands"][:6]:
        try:
            proc = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                                  timeout=8, encoding="utf-8", errors="replace")
            out = ((proc.stdout or "") + (proc.stderr or "")).strip()[:400]
            results.append({"cmd": cmd, "code": proc.returncode, "out": out})
        except Exception as exc:  # noqa: BLE001
            results.append({"cmd": cmd, "code": -1, "out": f"{type(exc).__name__}: {exc}"[:200]})
    return {"ran": len(results), "results": results, "auto_executable": False}


def dispatch(rid: int, op: str = "info", text: str = ""):
    """Registry tools ka single entry point."""
    spec = get_spec(rid)
    if spec is None:
        return {"error": f"galaxy id {rid} catalog me nahi mila"}
    op = (op or "info").strip().lower()
    if op == "info":
        return info(spec)
    if op == "probe":
        return probe(spec)
    if op == "guide":
        return guide(spec)
    if op == "locate":
        return {"id": rid, "clone_path": local_clone(rid) or "", "url": spec.get("url")}
    if op == "spec":
        return spec
    if op == "plan":
        return plan(spec)
    if op == "run":
        return run(spec, text)
    return {"error": f"unknown op {op!r}", "ops": list(OWN_OPS)}


def summary() -> dict:
    specs = list_specs()
    cats: dict[str, int] = {}
    for s in specs:
        cats[s.get("category") or "general"] = cats.get(s.get("category") or "general", 0) + 1
    return {"repos": len(specs), "categories": cats,
            "platform": current_platform(),
            "clone_root": os.environ.get("OKTIMAS_GALAXY_CLONES", "S:\\OKTIMAS_GALAXY\\repos")}


__all__ = ["list_specs", "get_spec", "probe", "info", "guide", "dispatch",
           "local_clone", "summary", "current_platform", "BANDS", "OWN_OPS",
           "plan", "run"]
