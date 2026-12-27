"""Systems implementations — OS kernels, desktop apps, browsers, home automation, ECS.

This module backs six domains of batch #920 (see ``brain/domains_920.py``):

  os-kernel           seL4, xv6, FreeBSD, Linux-from-scratch, Redox, Haiku
  desktop-app         Electron, Tauri, Kivy, Qt, Flutter desktop, Neutralino
  web-browser         qutebrowser, Nyxt, Ladybird, Servo, Min, Zen
  browser-automation  browser-use, Skyvern, Playwright, Selenium, Puppeteer
  home-automation     Homebridge, Domoticz, Home Assistant, Zigbee2MQTT, ESPHome
  ecs                 Flecs, EnTT, Bevy ECS, shipyard, legion

These are HOUSE implementations: deterministic planning / budgeting / audit
functions computed from the arguments the caller supplies.  Nothing here boots
a kernel image, builds an installer, launches a browser, drives a session or
allocates an entity — every op is a plan, a budget or an audit, and the
safety-relevant ones (sign_plan, privacy_check, stealth_check) are real
analyses rather than slogans.  Every number is bounded, every division is
guarded, and a bad argument returns a payload instead of raising.

House code, stdlib only, offline.
"""
from __future__ import annotations

import json
import math
import re
from typing import Any, Dict, List

from brain import repo_bridge as rb


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def _as_list(value: Any) -> List[Any]:
    """None/list/tuple/set/JSON-list string/comma string/single item -> list."""
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    if isinstance(value, str):
        text = value.strip()
        if text.startswith("["):
            try:
                parsed = json.loads(text)
                if isinstance(parsed, list):
                    return parsed
            except Exception:
                pass
        if "," in text:
            parts = [p.strip() for p in text.split(",") if p.strip()]
            if parts:
                return parts
        return [text] if text else []
    return [value]


def _int(value: Any, default: int = 0) -> int:
    """Best-effort int coercion that never raises."""
    try:
        return int(float(value))
    except Exception:
        return default


def _num(value: Any, default: float = 0.0) -> float:
    """Best-effort float coercion that never raises."""
    try:
        return float(value)
    except Exception:
        return default


def _missing(what: str, example: Any) -> Dict[str, Any]:
    """Standard refusal payload for a required-but-absent input."""
    return {"ok": False, "error": what + " required", "example": example}


def _pct(part: Any, whole: Any) -> float:
    """Guarded percentage, rounded to 4 dp (0.0 when the whole is zero)."""
    try:
        total = float(whole)
        if not total:
            return 0.0
        value = 100.0 * float(part) / total
    except Exception:
        return 0.0
    if math.isnan(value) or math.isinf(value):
        return 0.0
    return round(value, 4)


def _names(value: Any, limit: int = 400) -> List[str]:
    """Cleaned, de-duplicated, order-preserving string list (never raises)."""
    out: List[str] = []
    for item in _as_list(value):
        name = rb.clean(item, 80).strip()
        if name and name.casefold() not in {n.casefold() for n in out}:
            out.append(name)
        if len(out) >= limit:
            break
    return out


# =========================================================================== #
# os-kernel
# =========================================================================== #
_KERNEL_CORE = ("sched", "mm", "ipc", "vfs", "net")
_KERNEL_EXTRA = ("drivers", "security")
_KERNEL_ALIAS = {
    "scheduler": "sched", "scheduling": "sched", "process": "sched",
    "processes": "sched", "threads": "sched",
    "memory": "mm", "memory-management": "mm", "paging": "mm", "vm": "mm",
    "heap": "mm",
    "messaging": "ipc", "syscall": "ipc", "syscalls": "ipc", "signals": "ipc",
    "fs": "vfs", "filesystem": "vfs", "file": "vfs", "files": "vfs",
    "network": "net", "networking": "net", "tcp-ip": "net", "tcpip": "net",
    "driver": "drivers", "device": "drivers", "devices": "drivers",
    "capabilities": "security", "capability": "security", "aslr": "security",
}
_KERNEL_LOC = {"sched": 6000, "mm": 5000, "ipc": 2000, "vfs": 3500,
               "net": 4000, "drivers": 8000, "security": 2500}


def kernel_plan(features: Any = None) -> Dict[str, Any]:
    """Audit a kernel feature list against the five subsystems a usable kernel needs."""
    if features is None:
        return _missing("features", ["sched", "mm", "ipc", "vfs", "net"])
    have: List[str] = []
    unknown: List[str] = []
    for item in _as_list(features):
        name = rb.clean(item, 40).strip().lower().replace("_", "-").replace(" ", "-")
        if not name:
            continue
        name = _KERNEL_ALIAS.get(name, name)
        if name in _KERNEL_CORE or name in _KERNEL_EXTRA:
            if name not in have:
                have.append(name)
        elif name not in unknown:
            unknown.append(name)
    implemented = [f for f in _KERNEL_CORE if f in have]
    missing = [f for f in _KERNEL_CORE if f not in have]
    extras = [f for f in _KERNEL_EXTRA if f in have]
    if missing:
        verdict = "implement %s first, then %s" % (
            missing[0], ", ".join(missing[1:]) if len(missing) > 1 else "the rest")
    elif extras:
        verdict = "core complete and extended (%s): a bootable kernel is in reach" % (
            ", ".join(extras))
    else:
        verdict = "core complete: add drivers then security before any hardware run"
    return {
        "ok": True,
        "required": list(_KERNEL_CORE),
        "implemented": implemented,
        "missing": missing,
        "extras": extras,
        "unknown": unknown,
        "coverage_pct": _pct(len(implemented), len(_KERNEL_CORE)),
        "next_subsystem": missing[0] if missing else "drivers",
        "loc_remaining_estimate": sum(_KERNEL_LOC[f] for f in missing),
        "dependency_order": list(_KERNEL_CORE),
        "verdict": verdict,
        "rule": "sched cannot be tested before mm, ipc needs sched, and vfs/net sit on ipc",
    }


_ISO_CODECS = {
    "none": {"ratio": 1.0, "read_mb_s": 4000.0, "cpu": "negligible",
             "note": "raw image: biggest download, zero decompression"},
    "gzip": {"ratio": 0.45, "read_mb_s": 220.0, "cpu": "one core busy",
             "note": "readable everywhere, slowest realistic option"},
    "xz": {"ratio": 0.35, "read_mb_s": 90.0, "cpu": "multi-core grind",
           "note": "smallest image, most expensive decompression"},
    "zstd": {"ratio": 0.40, "read_mb_s": 900.0, "cpu": "light",
             "note": "best size/speed balance for a live ISO"},
    "lz4": {"ratio": 0.60, "read_mb_s": 2500.0, "cpu": "almost free",
            "note": "bigger download, decompression is invisible"},
}


def iso_plan(size_mb: Any = 64.0, compression: str = "zstd") -> Dict[str, Any]:
    """Size a bootable ISO for one compression choice and report the decompression cost."""
    codec = rb.clean(compression or "zstd", 20).strip().lower()
    spec = _ISO_CODECS.get(codec)
    if spec is None:
        return {"ok": False, "error": "unknown compression %r" % codec,
                "known": sorted(_ISO_CODECS)}
    size = rb.clamp(size_mb, 0.0, 65536.0, 64.0)
    if size <= 0:
        return _missing("size_mb", {"size_mb": 64.0, "compression": "zstd"})
    final = round(size * float(spec["ratio"]), 4)
    saving = round(size - final, 4)
    throughput = float(spec["read_mb_s"]) or 1.0
    decompress_ms = round(final / throughput * 1000.0, 4)
    ranked = sorted(
        ({"compression": key, "final_mb": round(size * float(val["ratio"]), 4)}
         for key, val in _ISO_CODECS.items()),
        key=lambda row: (row["final_mb"], row["compression"]))
    if final < 64.0:
        tier = "tiny"
    elif final < 512.0:
        tier = "small"
    elif final < 2048.0:
        tier = "medium"
    else:
        tier = "dvd-scale"
    if codec == "none":
        verdict = "uncompressed: %s MB to download, no CPU spent at boot" % final
    elif decompress_ms > 250.0:
        verdict = "%s saves %s MB but costs ~%s ms of decompression per boot" % (
            codec, saving, decompress_ms)
    else:
        verdict = "%s lands at %s MB with ~%s ms of decompression" % (
            codec, final, decompress_ms)
    return {
        "ok": True,
        "compression": codec,
        "ratio": float(spec["ratio"]),
        "source_mb": size,
        "final_mb": final,
        "saving_mb": saving,
        "saving_pct": _pct(saving, size),
        "decompress_ms": decompress_ms,
        "decompress_cpu": spec["cpu"],
        "size_tier": tier,
        "ranked": ranked,
        "note": spec["note"],
        "verdict": verdict,
        "rule": "measure the decompress_ms against boot_budget: image time is boot time",
    }


_SYSCALL_NS = 50.0
_SYSCALL_ENTRY_BYTES = 16


def syscall_plan(n_syscalls: Any = 200, rate: Any = 1000.0) -> Dict[str, Any]:
    """Size the syscall dispatch table and check throughput against a call rate."""
    n = rb.int_in(n_syscalls, 1, 4096, 200)
    calls = rb.clamp(rate, 0.0, 1000000000.0, 1000.0)
    table_bytes = n * _SYSCALL_ENTRY_BYTES
    capacity = 1000000000.0 / _SYSCALL_NS
    utilisation = _pct(calls, capacity)
    headroom = round(capacity - calls, 4)
    if n <= 512:
        scheme = "flat table: one array index per syscall number, no search"
    elif n <= 4096:
        scheme = "flat table plus a hash fallback above the highest assigned number"
    else:
        scheme = "hash dispatch: %d entries is past what a flat table should carry" % n
    if utilisation < 5.0:
        verdict = "comfortable: %s calls/s uses %s%% of the %s M/s dispatch capacity" % (
            calls, utilisation, round(capacity / 1000000.0, 4))
    elif utilisation < 50.0:
        verdict = "workable but warm: %s%% of one core is spent in dispatch" % utilisation
    else:
        verdict = "saturated: move to per-CPU tables and a lock-free fast path"
    return {
        "ok": True,
        "n_syscalls": n,
        "table_bytes": table_bytes,
        "table_kb": round(table_bytes / 1024.0, 4),
        "entry_bytes": _SYSCALL_ENTRY_BYTES,
        "dispatch_ns": _SYSCALL_NS,
        "capacity_calls_s": round(capacity, 4),
        "calls_per_s": calls,
        "utilisation_pct": utilisation,
        "headroom_calls_s": headroom,
        "headroom_pct": _pct(headroom, capacity),
        "scheme": scheme,
        "verdict": verdict,
        "rule": "table memory is trivial; the cost that bites is the per-call indirection",
    }


_BOOT_STAGES = {"firmware": 10.0, "kernel": 40.0, "init": 20.0, "services": 30.0}


def boot_budget(budget_ms: Any = 1000.0, stages: Any = None) -> Dict[str, Any]:
    """Split a boot time budget across stages proportionally with a 1 ms floor each."""
    budget = rb.clamp(budget_ms, 0.0, 600000.0, 1000.0)
    if budget <= 0:
        return _missing("budget_ms", {"budget_ms": 1000.0,
                                      "stages": {"firmware": 10, "kernel": 40,
                                                 "init": 20, "services": 30}})
    requested: Dict[str, float] = {}
    if stages is None:
        requested = dict(_BOOT_STAGES)
    elif isinstance(stages, dict):
        for key, value in stages.items():
            name = rb.clean(key, 40).strip().lower()
            weight = _num(value, 1.0)
            if name and weight > 0:
                requested[name] = weight
    else:
        for item in _as_list(stages):
            if isinstance(item, dict):
                name = rb.clean(item.get("name") or item.get("stage"), 40).strip().lower()
                weight = _num(item.get("ms") or item.get("weight") or item.get("share"),
                              _BOOT_STAGES.get(name, 1.0))
            else:
                name = rb.clean(item, 40).strip().lower()
                weight = _BOOT_STAGES.get(name, 1.0)
            if name and weight > 0:
                requested[name] = weight
    if not requested:
        return _missing("stages", {"budget_ms": 1000.0, "stages": dict(_BOOT_STAGES)})
    total = sum(requested.values()) or 1.0
    rows: List[Dict[str, Any]] = []
    for name in sorted(requested):
        share = requested[name]
        raw_ms = round(budget * share / total, 4)
        allocated = round(max(1.0, raw_ms), 4)
        rows.append({"stage": name, "requested": round(share, 4),
                     "share_pct": _pct(share, total), "raw_ms": raw_ms,
                     "allocated_ms": allocated, "floor_applied": raw_ms < 1.0,
                     "overrun": round(share, 4) > budget})
    allocated_total = round(sum(r["allocated_ms"] for r in rows), 4)
    slack = round(budget - allocated_total, 4)
    tolerance = max(0.01, budget * 0.000001)
    feasible = allocated_total <= budget + tolerance
    if abs(slack) <= tolerance:
        slack = 0.0
    overruns = [r["stage"] for r in rows if r["overrun"]]
    largest = max(rows, key=lambda r: r["allocated_ms"])["stage"]
    if not feasible:
        verdict = "%s ms of 1 ms floors cannot fit a %s ms budget: raise the budget or cut stages" % (
            allocated_total, budget)
    elif overruns:
        verdict = "%s asks for more than the whole budget: cut it before anything else" % (
            ", ".join(overruns))
    elif slack <= 0.0:
        verdict = "fits exactly: %s takes the largest slice of %s ms" % (
            largest, budget)
    elif slack < budget * 0.05:
        verdict = "tight: only %s ms of slack, %s takes the largest slice" % (slack, largest)
    else:
        verdict = "fits with %s ms of slack; %s takes the largest slice" % (slack, largest)
    return {
        "ok": True,
        "budget_ms": budget,
        "stage_count": len(rows),
        "stages": rows,
        "allocated_ms": allocated_total,
        "slack_ms": slack,
        "feasible": feasible,
        "overruns": overruns,
        "largest_stage": largest,
        "verdict": verdict,
        "rule": "every stage keeps a 1 ms floor; the split is proportional to the requested share",
    }


# =========================================================================== #
# desktop-app
# =========================================================================== #
_DESKTOP_TARGETS = ("windows", "macos", "linux")
_DESKTOP_NOTES = {
    "windows": {"formats": ["nsis", "msi", "msix"], "signing": "Authenticode (EV preferred)",
                "store": "Microsoft Store optional; SmartScreen only trusts a signed installer"},
    "macos": {"formats": ["dmg", "pkg", "zip"], "signing": "Developer ID + notarization",
              "store": "Mac App Store needs the sandbox entitlement and a separate build"},
    "linux": {"formats": ["appimage", "deb", "rpm", "tar.zst"],
              "signing": "detached GPG signature over the checksums",
              "store": "Flathub / Snap Store ship their own sandbox rules"},
}
_CHANNEL_NOTES = {"stable": "promote only from a build that passed the full matrix",
                  "beta": "separate app id or update channel, otherwise two icons appear"}


def desktop_plan(platforms: Any = None, channels: Any = None) -> Dict[str, Any]:
    """Build the release matrix for a desktop app and name the per-platform duties."""
    if platforms is None:
        plats = list(_DESKTOP_TARGETS)
    else:
        plats = [p.casefold() for p in _names(platforms)]
        if not plats:
            return _missing("platforms", list(_DESKTOP_TARGETS))
    if channels is None:
        chans = ["stable", "beta"]
    else:
        chans = [c.casefold() for c in _names(channels)]
        if not chans:
            return _missing("channels", ["stable", "beta"])
    notes: Dict[str, Any] = {}
    warnings: List[str] = []
    matrix: List[Dict[str, Any]] = []
    for platform in plats:
        info = _DESKTOP_NOTES.get(platform)
        if info is None:
            warnings.append("%s has no house target: treat it as a linux variant" % platform)
            info = {"formats": ["generic"], "signing": "unknown, audit before release",
                    "store": "no store path known"}
        notes[platform] = {"formats": list(info["formats"]), "signing": info["signing"],
                           "store": info["store"]}
        for channel in chans:
            matrix.append({
                "platform": platform,
                "channel": channel,
                "artefacts": ["%s-%s.%s" % (platform, channel, f) for f in info["formats"]],
                "artefact_count": len(info["formats"]),
                "signing": info["signing"],
                "store": info["store"],
                "channel_note": _CHANNEL_NOTES.get(
                    channel, "custom channel: give it a distinct app id"),
            })
    artefacts = sum(row["artefact_count"] for row in matrix)
    return {
        "ok": True,
        "platforms": plats,
        "channels": chans,
        "builds": len(plats) * len(chans),
        "artefact_count": artefacts,
        "matrix": matrix,
        "platform_notes": notes,
        "warnings": warnings,
        "verdict": "%d build(s) produce %d artefact(s); sign windows and macos or they will not install" % (
            len(plats) * len(chans), artefacts),
        "rule": "one build per platform x channel, and never ship a channel that skipped signing",
    }


_BUNDLE_FACTOR = {"windows": 1.15, "macos": 1.10, "linux": 1.05}
_BUNDLE_NOTE = {"windows": "nsis/msi adds its own stub and installer data",
                "macos": "dmg adds the disk-image overhead plus stapled notarization",
                "linux": "appimage/deb are close to the raw payload"}


def bundle_plan(size_mb: Any = 100.0, assets: Any = None) -> Dict[str, Any]:
    """Estimate installer size per target after de-duplicating the asset list."""
    size = rb.clamp(size_mb, 0.0, 65536.0, 100.0)
    if size <= 0:
        return _missing("size_mb", {"size_mb": 100.0,
                                    "assets": ["app.asar", "app.asar", "logo.png"]})
    names: List[str] = []
    for item in _as_list(assets):
        name = rb.clean(item, 200).strip()
        if name:
            names.append(name)
        if len(names) >= 5000:
            break
    unique: Dict[str, str] = {}
    duplicates: List[str] = []
    for name in names:
        key = name.casefold()
        if key in unique:
            duplicates.append(name)
        else:
            unique[key] = name
    total_assets = len(names)
    unique_assets = len(unique)
    dedupe_ratio = round(unique_assets / total_assets, 4) if total_assets else 1.0
    effective = round(size * dedupe_ratio, 4)
    saved = round(size - effective, 4)
    targets = {target: round(effective * factor, 4)
               for target, factor in _BUNDLE_FACTOR.items()}
    largest = max(targets, key=lambda key: targets[key])
    if duplicates:
        verdict = "drop %d duplicate asset(s): %s MB saved before packing, %s is largest at %s MB" % (
            len(duplicates), saved, largest, targets[largest])
    elif total_assets:
        verdict = "no duplicate assets; %s installer is largest at %s MB" % (
            largest, targets[largest])
    else:
        verdict = "no asset list given, so nothing was de-duplicated; %s is largest at %s MB" % (
            largest, targets[largest])
    return {
        "ok": True,
        "source_mb": size,
        "assets_total": total_assets,
        "assets_unique": unique_assets,
        "duplicates": duplicates[:50],
        "duplicate_count": len(duplicates),
        "dedupe_ratio": dedupe_ratio,
        "effective_mb": effective,
        "dedupe_saving_mb": saved,
        "targets": targets,
        "target_notes": dict(_BUNDLE_NOTE),
        "largest_target": largest,
        "verdict": verdict,
        "rule": "a duplicated asset name is assumed to ship twice, so size scales with the unique ratio",
    }


_SIGN_STEPS = {
    "windows": ["keep the code-signing key in an HSM or token, never on disk",
                "sign every .exe/.dll with Authenticode (EV if SmartScreen must trust you)",
                "timestamp the signature so it outlives the certificate",
                "verify with signtool verify /pa /all before publishing"],
    "macos": ["codesign with a Developer ID Application certificate",
              "enable the hardened runtime, no exceptions without a reason",
              "submit to notarytool and wait for Accepted",
              "staple the ticket so the first offline launch works"],
    "linux": ["GPG-sign the release tarball and the checksums file",
              "sign repository metadata (InRelease / repomd)",
              "publish the public key and its fingerprint in the release notes"],
}
_KEY_STORES = {
    "hsm": {"level": 4, "label": "hardware security module", "secure": True,
            "detail": "key never leaves the device; Authenticode EV and notarization accept it"},
    "cloud-kms": {"level": 3, "label": "cloud KMS", "secure": True,
                  "detail": "hardware-backed and audited, but the vendor can reach the key"},
    "os-keychain": {"level": 2, "label": "OS keychain (Keychain / DPAPI)", "secure": True,
                    "detail": "fine on a developer machine, not on a shared CI runner"},
    "file": {"level": 0, "label": "key file on disk", "secure": False,
             "detail": "exportable: one bad backup or commit leaks it permanently"},
    "env": {"level": 0, "label": "environment variable", "secure": False,
            "detail": "leaks into logs, process listings and crash dumps"},
}
_KEY_STORE_ALIAS = {"kms": "cloud-kms", "cloud": "cloud-kms", "keychain": "os-keychain",
                    "keyring": "os-keychain", "token": "hsm", "usb-token": "hsm",
                    "disk": "file", "keyfile": "file", "environment": "env"}


def sign_plan(platforms: Any = None, key_store: str = "hsm") -> Dict[str, Any]:
    """List the signing steps per platform and block the ones the key store cannot satisfy."""
    store = rb.clean(key_store or "hsm", 30).strip().lower()
    store = _KEY_STORE_ALIAS.get(store, store)
    store_info = _KEY_STORES.get(store)
    if store_info is None:
        return {"ok": False, "error": "unknown key_store %r" % store,
                "known": sorted(_KEY_STORES)}
    if platforms is None:
        plats = list(_DESKTOP_TARGETS)
    else:
        plats = [p.casefold() for p in _names(platforms)]
        if not plats:
            return _missing("platforms", list(_DESKTOP_TARGETS))
    steps: Dict[str, List[str]] = {}
    warnings: List[str] = []
    for platform in plats:
        plan = _SIGN_STEPS.get(platform)
        if plan is None:
            warnings.append("%s has no house signing path: audit its requirement first" % platform)
            plan = ["read the platform's signing requirement",
                    "sign with the audit trail recording every key use",
                    "verify the signature before publishing"]
        steps[platform] = list(plan)
    blocked = [p for p in plats
               if not store_info["secure"] and p in ("windows", "macos")]
    allowed = [p for p in plats if p not in blocked]
    if blocked:
        verdict = "%s cannot be signed from %s: move the key to an HSM or cloud KMS" % (
            ", ".join(blocked), store_info["label"])
    elif not store_info["secure"]:
        verdict = "%s is not a safe store: every step below inherits an exportable key" % (
            store_info["label"])
    else:
        verdict = "%s keeps every step satisfiable for %s" % (
            store_info["label"], ", ".join(plats))
    return {
        "ok": True,
        "platforms": plats,
        "key_store": store,
        "key_store_label": store_info["label"],
        "key_store_level": store_info["level"],
        "secure": store_info["secure"],
        "key_store_detail": store_info["detail"],
        "steps": steps,
        "step_count": sum(len(v) for v in steps.values()),
        "blocked": blocked,
        "allowed": allowed,
        "warnings": warnings,
        "verdict": verdict,
        "rule": "a signing key is only as strong as the store it lives in; file keys are burned keys",
    }


def runtime_budget(binary_mb: Any = 20.0, ram_mb: Any = 60.0) -> Dict[str, Any]:
    """Estimate cold-start latency from the binary size and resident memory footprint."""
    binary = rb.clamp(binary_mb, 0.0, 4096.0, 20.0)
    ram = rb.clamp(ram_mb, 0.0, 1048576.0, 60.0)
    if binary <= 0 and ram <= 0:
        return _missing("binary_mb", {"binary_mb": 20.0, "ram_mb": 60.0})
    base_ms = 80.0
    binary_ms = round(6.0 * binary, 4)
    ram_ms = round(0.3 * ram, 4)
    cold = round(base_ms + binary_ms + ram_ms, 4)
    dominant = max((("binary", binary_ms), ("ram", ram_ms), ("base", base_ms)),
                   key=lambda pair: pair[1])[0]
    if cold < 250.0:
        tier = "light"
        verdict = "light: %s ms cold start, %s dominates and it is cheap" % (cold, dominant)
    elif cold < 800.0:
        tier = "normal"
        verdict = "normal: %s ms cold start, trim the %s term to go under 250 ms" % (
            cold, dominant)
    else:
        tier = "heavy"
        verdict = "heavy: %s ms cold start, the %s term is the whole problem" % (cold, dominant)
    return {
        "ok": True,
        "binary_mb": binary,
        "ram_mb": ram,
        "cold_start_ms": cold,
        "cold_start_s": round(cold / 1000.0, 4),
        "breakdown_ms": {"base": base_ms, "binary": binary_ms, "ram": ram_ms},
        "dominant_term": dominant,
        "tier": tier,
        "per_mb_ms": {"binary": 6.0, "ram": 0.3},
        "verdict": verdict,
        "rule": "cold start is 80 ms plus 6 ms per binary MB plus 0.3 ms per resident MB",
    }


# =========================================================================== #
# web-browser
# =========================================================================== #
_BROWSER_ENGINES = {
    "gecko": {"privacy_base": 65, "js_engine": "SpiderMonkey",
              "defaults": "content blocking and telemetry opt-out are config-only in Firefox",
              "strength": "the most configurable engine; qutebrowser and Nyxt sit on it"},
    "chromium": {"privacy_base": 45, "js_engine": "V8",
                 "defaults": "sends usage/crash beacons and talks to Google services unless flagged off",
                 "strength": "best site compatibility and the strongest process isolation"},
    "webkit": {"privacy_base": 55, "js_engine": "JavaScriptCore",
               "defaults": "no vendor services, but the OS network stack and keychain are shared",
               "strength": "lowest memory footprint, the most restrictive for automation"},
}
_HARDENING = {
    "js": {"points": 12,
           "tradeoff": "disabling JS breaks most sites; allow it per-site instead"},
    "telemetry": {"points": 8,
                  "tradeoff": "no crash reports or usage metrics reach the vendor"},
    "dns-over-https": {"points": 8,
                       "tradeoff": "needs a trusted resolver; local DNS names stop resolving"},
    "strict-fingerprint": {"points": 15,
                           "tradeoff": "ResistFingerprinting makes some logins and captchas fail"},
    "extensions-disabled": {"points": 5,
                            "tradeoff": "no ad/tracker blocker, so no extension-level hardening"},
}


def browser_profile(engine: str = "gecko", hardening: Any = None) -> Dict[str, Any]:
    """Score a browser profile's privacy posture and list the tradeoffs it buys."""
    name = rb.clean(engine or "gecko", 20).strip().lower()
    info = _BROWSER_ENGINES.get(name)
    if info is None:
        return {"ok": False, "error": "unknown engine %r" % name,
                "known": sorted(_BROWSER_ENGINES)}
    applied: List[str] = []
    tradeoffs: List[str] = []
    unknown: List[str] = []
    points = int(info["privacy_base"])
    for raw in _as_list(hardening):
        flag = rb.clean(raw, 40).strip().lower().replace("_", "-")
        if not flag:
            continue
        spec = _HARDENING.get(flag)
        if spec is None:
            if flag not in unknown:
                unknown.append(flag)
            continue
        if flag not in applied:
            applied.append(flag)
            points += int(spec["points"])
            tradeoffs.append("%s: %s" % (flag, spec["tradeoff"]))
    score = rb.clamp(points, 0.0, 100.0, 0.0)
    missed = [flag for flag in _HARDENING if flag not in applied]
    if score >= 85:
        verdict = "hardened profile (%s/100): expect breakage as the price" % score
    elif score >= 70:
        verdict = "privacy-first (%s/100): add %s to close the last gap" % (
            score, missed[0] if missed else "nothing")
    elif score >= 55:
        verdict = "balanced (%s/100): %s is the cheapest next win" % (
            score, missed[0] if missed else "nothing")
    elif score >= 40:
        verdict = "close to stock (%s/100): the engine default is doing most of the work" % score
    else:
        verdict = "leaky profile (%s/100): telemetry and fingerprinting are still open" % score
    return {
        "ok": True,
        "engine": name,
        "score": score,
        "base_score": int(info["privacy_base"]),
        "hardening": applied,
        "not_applied": missed,
        "tradeoffs": tradeoffs,
        "unknown": unknown,
        "js_engine": info["js_engine"],
        "engine_defaults": info["defaults"],
        "engine_strength": info["strength"],
        "verdict": verdict,
        "rule": "score = engine base + the hardening you actually enabled, capped at 100",
    }


_PRIVACY_REQUIRED = ("no-telemetry", "dns-encrypted", "third-party-cookie-block",
                     "fingerprint-resistance", "no-phone-home")
_PRIVACY_WEIGHTS = {"no-telemetry": 15, "dns-encrypted": 20, "third-party-cookie-block": 20,
                    "fingerprint-resistance": 30, "no-phone-home": 15}


def browser_privacy_check(features: Any = None) -> Dict[str, Any]:
    """Audit a browser feature list against the five-point privacy baseline."""
    if features is None:
        return _missing("features", ["no-telemetry", "dns-encrypted",
                                     "third-party-cookie-block",
                                     "fingerprint-resistance", "no-phone-home"])
    have: List[str] = []
    unknown: List[str] = []
    for raw in _as_list(features):
        flag = rb.clean(raw, 60).strip().lower().replace("_", "-").replace(" ", "-")
        if not flag:
            continue
        if flag in _PRIVACY_REQUIRED:
            if flag not in have:
                have.append(flag)
        elif flag not in unknown:
            unknown.append(flag)
    missing = [f for f in _PRIVACY_REQUIRED if f not in have]
    score = sum(_PRIVACY_WEIGHTS[f] for f in have)
    gaps = [{"feature": f, "weight": _PRIVACY_WEIGHTS[f]} for f in missing]
    if not missing:
        verdict = "privacy baseline met (100/100): keep it under test, defaults drift"
    else:
        verdict = "%d of %d gaps; close %s first (worth %d points)" % (
            len(missing), len(_PRIVACY_REQUIRED), missing[0], _PRIVACY_WEIGHTS[missing[0]])
    return {
        "ok": True,
        "required": list(_PRIVACY_REQUIRED),
        "satisfied": have,
        "missing": missing,
        "gaps": gaps,
        "unknown_or_extra": unknown,
        "coverage_pct": _pct(len(have), len(_PRIVACY_REQUIRED)),
        "score": rb.clamp(score, 0.0, 100.0, 0.0),
        "verdict": verdict,
        "rule": "fingerprint-resistance is the heaviest item: it is what links sessions" ,
    }


_ENGINE_TAB_MB = {"gecko": 150.0, "chromium": 120.0}


def engine_budget(tabs: Any = 20, ram_mb: Any = 8192.0) -> Dict[str, Any]:
    """Estimate tab memory against the machine's RAM (150 MB gecko / 120 MB chromium per tab)."""
    n = rb.int_in(tabs, 0, 5000, 20)
    if n <= 0:
        return _missing("tabs", {"tabs": 20, "ram_mb": 8192.0})
    ram = rb.clamp(ram_mb, 128.0, 1048576.0, 8192.0)
    gecko = round(n * _ENGINE_TAB_MB["gecko"], 4)
    chromium = round(n * _ENGINE_TAB_MB["chromium"], 4)
    used = gecko
    headroom = round(ram - used, 4)
    utilisation = _pct(used, ram)
    fit_gecko = int(math.floor(ram * 0.85 / _ENGINE_TAB_MB["gecko"]))
    fit_chromium = int(math.floor(ram * 0.85 / _ENGINE_TAB_MB["chromium"]))
    if utilisation <= 60.0:
        verdict = "comfortable: %s MB for %d tabs is %s%% of %s MB" % (
            used, n, utilisation, ram)
    elif utilisation <= 85.0:
        verdict = "close to the limit (%s%%): suspend or discard inactive tabs" % utilisation
    elif utilisation <= 100.0:
        verdict = "at the limit (%s%%): swapping starts before the tabs finish loading" % utilisation
    else:
        verdict = "over RAM by %s MB: the engine will OOM or evict tabs" % abs(headroom)
    return {
        "ok": True,
        "tabs": n,
        "ram_mb": ram,
        "per_tab_mb": dict(_ENGINE_TAB_MB),
        "total_mb_gecko": gecko,
        "total_mb_chromium": chromium,
        "headroom_mb": headroom,
        "headroom_pct": _pct(headroom, ram),
        "utilisation_pct": utilisation,
        "max_tabs_gecko": fit_gecko,
        "max_tabs_chromium": fit_chromium,
        "verdict": verdict,
        "rule": "the worst case (gecko, 150 MB/tab) is the number that decides the tier",
    }


# =========================================================================== #
# browser-automation
# =========================================================================== #
_ROBUST_TOKENS = ("role=", "text=", "data-testid", "data-test-id", "aria-label",
                  "getbyrole", "getbytext", "getbylabel", "getbytestid", "[name=")


def _selector_kind(selector: str) -> Dict[str, str]:
    """Classify one selector as robust, brittle or unclassifiable (with a reason)."""
    text = rb.clean(selector, 300).strip()
    low = text.lower()
    if not low:
        return {"kind": "empty", "reason": "empty selector"}
    if any(token in low for token in _ROBUST_TOKENS):
        return {"kind": "robust", "reason": "role/text/testid hook survives a redesign"}
    if low.startswith(("//", "(//", "xpath=")) or "/" in low[:2]:
        return {"kind": "brittle", "reason": "xpath: breaks on any structural change"}
    if "nth-child(" in low or "nth-of-type(" in low:
        return {"kind": "brittle", "reason": "positional css: breaks when a sibling is added"}
    if low.count(">") >= 1 or low.count(" ") >= 1:
        return {"kind": "brittle", "reason": "descendant chain: implies the whole tree"}
    if low.startswith("#"):
        return {"kind": "brittle",
                "reason": "id selector: survives only while the id is not generated"}
    return {"kind": "unknown", "reason": "no role/text/testid hook found"}


def automation_plan(steps: Any = None, selectors: Any = None) -> Dict[str, Any]:
    """Plan a browser-automation run: brittle selectors, retries and expected success."""
    if steps is None:
        return _missing("steps", {"steps": 12,
                                  "selectors": ["role=button", "[data-testid=save]"]})
    if isinstance(steps, (int, float)) and not isinstance(steps, bool):
        step_count = max(0, _int(steps, 0))
    else:
        step_count = len([s for s in _as_list(steps) if rb.clean(s, 300).strip()])
    if step_count <= 0:
        return _missing("steps", {"steps": 12,
                                  "selectors": ["role=button", "[data-testid=save]"]})
    if selectors is None:
        return _missing("selectors", {"steps": 12,
                                      "selectors": ["role=button", "[data-testid=save]"]})
    rows: List[Dict[str, Any]] = []
    counts = {"robust": 0, "brittle": 0, "unknown": 0, "empty": 0}
    for raw in _as_list(selectors):
        text = rb.clean(raw, 300).strip()
        if not text:
            continue
        kind = _selector_kind(text)
        counts[kind["kind"]] += 1
        rows.append({"selector": text, "kind": kind["kind"], "reason": kind["reason"]})
    measured = len(rows)
    risky = counts["brittle"] + counts["unknown"]
    ratio = round(risky / measured, 4) if measured else 0.0
    if ratio <= 0.0:
        retries = 0
    elif ratio < 0.25:
        retries = 1
    elif ratio < 0.5:
        retries = 2
    elif ratio < 0.8:
        retries = 3
    else:
        retries = 4
    penalty = ratio * 0.30 + min(0.15, max(0, step_count - 5) * 0.005)
    success = rb.clamp(0.97 - penalty, 0.05, 0.99, 0.0)
    if not measured:
        verdict = "no selectors supplied: brittleness unmeasured, treat the run as unproven"
    elif ratio >= 0.5:
        verdict = "%d of %d selectors are brittle (xpath/positional): rewrite them as role= or data-testid= before trusting this flow" % (
            risky, measured)
    elif ratio > 0.0:
        verdict = "%d brittle selector(s) of %d: fix them and retries can drop to %d" % (
            risky, measured, max(0, retries - 1))
    else:
        verdict = "every selector is a stable hook: no retries needed beyond the default"
    return {
        "ok": True,
        "steps": step_count,
        "selectors": measured,
        "selector_kinds": counts,
        "brittle": risky,
        "brittle_ratio": ratio,
        "retries_recommended": retries,
        "estimated_success": success,
        "estimated_success_pct": _pct(success, 1.0),
        "detail": rows[:50],
        "verdict": verdict,
        "rule": "role/text/data-testid survive a redesign; xpath and nth-child do not",
    }


_STEALTH_SURFACES = {
    "webdriver": "navigator.webdriver is true under an automation driver",
    "canvas": "canvas pixel hashes differ per browser build",
    "webgl": "the WebGL renderer/vendor string names the GPU and driver",
    "timezone": "Intl timezone and locale contradict the claimed geography",
    "navigator": "plugins, mimeTypes and permissions reveal the headless profile",
    "cdc": "driver globals such as $cdc_asdjflasutopfhvcZLmcfl_ leak ChromeDriver",
    "plugin": "the empty plugin array is itself a headless fingerprint",
    "ua": "the user-agent string announces HeadlessChrome",
}


def stealth_check(flags: Any = None) -> Dict[str, Any]:
    """Score which fingerprintable surfaces an automation session already covers."""
    if flags is None:
        return _missing("flags", ["webdriver", "cdc", "ua", "timezone", "canvas"])
    covered: List[str] = []
    unknown: List[str] = []
    for raw in _as_list(flags):
        flag = rb.clean(raw, 40).strip().lower()
        if not flag:
            continue
        if flag in _STEALTH_SURFACES:
            if flag not in covered:
                covered.append(flag)
        elif flag not in unknown:
            unknown.append(flag)
    total = len(_STEALTH_SURFACES)
    exposed = [{"surface": name, "detail": _STEALTH_SURFACES[name]}
               for name in _STEALTH_SURFACES if name not in covered]
    risk = round(100.0 * (total - len(covered)) / total, 4)
    if risk <= 25.0:
        verdict = "low risk (%s): %d of %d surfaces covered" % (risk, len(covered), total)
    elif risk <= 50.0:
        verdict = "moderate risk (%s): the next cheapest surface is %s" % (
            risk, exposed[0]["surface"] if exposed else "none")
    elif risk <= 75.0:
        verdict = "high risk (%s): %d surfaces still identify the session" % (
            risk, len(exposed))
    else:
        verdict = "critical (%s): this session is fingerprintable, hide nothing else first" % risk
    return {
        "ok": True,
        "flags": covered,
        "unknown": unknown,
        "surfaces_total": total,
        "surfaces_covered": len(covered),
        "covered_pct": _pct(len(covered), total),
        "exposed": exposed,
        "risk_score": rb.clamp(risk, 0.0, 100.0, 100.0),
        "verdict": verdict,
        "rule": "use only on infrastructure you own or are authorised to test; "
                "evading a site's bot policy is a terms-of-service decision, not a technical one",
    }


_ROTATE_AT = 10


def session_budget(sessions: Any = 50, proxies: Any = None) -> Dict[str, Any]:
    """Split automation sessions across proxies and decide whether rotation is required."""
    n = rb.int_in(sessions, 0, 100000, 50)
    if n <= 0:
        return _missing("sessions", {"sessions": 50, "proxies": ["10.0.0.1:8080",
                                                                 "10.0.0.2:8080"]})
    if proxies is None:
        pool: List[str] = []
    elif isinstance(proxies, (int, float)) and not isinstance(proxies, bool):
        pool = ["proxy-%d" % i for i in range(1, rb.int_in(proxies, 0, 5000, 0) + 1)]
    else:
        pool = _names(proxies, limit=5000)
    count = len(pool) or 1
    per_proxy = round(n / count, 4)
    cap = count * 4
    concurrency = min(cap, n)
    needed = int(math.ceil(n / float(_ROTATE_AT)))
    rotation = per_proxy > _ROTATE_AT
    if not pool:
        verdict = "no proxy pool: %d sessions on one egress, rotation required" % n
    elif rotation:
        verdict = "%s session(s) per proxy is over the %d cap: rotate, %d proxies short" % (
            per_proxy, _ROTATE_AT, max(0, needed - count))
    else:
        verdict = "%s session(s) per proxy stays under the %d cap: rotation optional" % (
            per_proxy, _ROTATE_AT)
    return {
        "ok": True,
        "sessions": n,
        "proxies": count,
        "sessions_per_proxy": per_proxy,
        "rotate_at": _ROTATE_AT,
        "rotation_required": bool(rotation),
        "proxies_required": needed,
        "proxies_short": max(0, needed - count),
        "concurrency_cap": concurrency,
        "concurrency_per_proxy": 4,
        "verdict": verdict,
        "rule": "more than %d sessions per egress is the point a single IP starts to look like a bot"
                % _ROTATE_AT,
    }


# =========================================================================== #
# home-automation
# =========================================================================== #
_PROTOCOL_NOTES = {
    "zigbee": "needs a coordinator (Zigbee2MQTT / deCONZ) and a mesh that reaches the room",
    "zwave": "needs a USB stick and a node-id plan before pairing",
    "wifi": "no coordinator, but every device polls its own access point",
    "mqtt": "needs the broker plus a topic naming scheme",
    "bluetooth": "range-limited; keep a proxy within a few metres",
    "esphome": "flashes firmware over wifi and talks to the same broker as the rest",
    "homekit": "needs a bridge (Homebridge) because the device speaks no HomeKit",
    "modbus": "wired and polled: fix the scan interval before adding more nodes",
    "matter": "one fabric per controller; pairing is per-controller",
    "thread": "needs a border router before any device is reachable",
}


def device_map(devices: Any = None) -> Dict[str, Any]:
    """Group home-automation devices by protocol and flag duplicates and gaps."""
    if devices is None:
        return _missing("devices", [{"name": "lamp", "protocol": "zigbee", "room": "hall"}])
    entries: List[Dict[str, str]] = []
    no_protocol: List[str] = []
    no_room: List[str] = []
    for item in _as_list(devices):
        if isinstance(item, dict):
            name = rb.clean(item.get("name") or item.get("device") or item.get("id"), 80).strip()
            proto = rb.clean(item.get("protocol") or item.get("bus") or "", 40).strip().lower()
            room = rb.clean(item.get("room") or item.get("area") or item.get("zone") or "",
                            60).strip()
        else:
            text = rb.clean(item, 200).strip()
            parts = [p.strip() for p in re.split(r"[|:;/\t]+", text) if p.strip()]
            name = parts[0] if parts else ""
            proto = parts[1].lower() if len(parts) > 1 else ""
            room = parts[2] if len(parts) > 2 else ""
        if not name:
            continue
        if not proto:
            no_protocol.append(name)
        if not room:
            no_room.append(name)
        entries.append({"name": name, "protocol": proto or "unknown",
                        "room": room or "unassigned"})
    by_protocol: Dict[str, List[str]] = {}
    by_room: Dict[str, List[str]] = {}
    seen: Dict[str, int] = {}
    duplicates: List[Dict[str, Any]] = []
    for entry in entries:
        by_protocol.setdefault(entry["protocol"], []).append(entry["name"])
        by_room.setdefault(entry["room"], []).append(entry["name"])
        key = entry["name"].casefold()
        seen[key] = seen.get(key, 0) + 1
    for entry in entries:
        key = entry["name"].casefold()
        if seen[key] > 1 and not any(d["name"].casefold() == key for d in duplicates):
            duplicates.append({"name": entry["name"], "count": seen[key]})
    protocol_counts = {name: len(v) for name, v in sorted(by_protocol.items())}
    notes = {name: _PROTOCOL_NOTES[name]
             for name in protocol_counts if name in _PROTOCOL_NOTES}
    if no_protocol:
        verdict = "%d device(s) have no protocol: set it before writing automations (e.g. lamp:zigbee:hall)" % len(no_protocol)
    elif duplicates:
        verdict = "rename %d duplicated device name(s): automations would address the wrong one" % len(duplicates)
    elif not entries:
        verdict = "no devices supplied: nothing to map"
    else:
        verdict = "%d device(s) across %d protocol(s) and %d room(s)" % (
            len(entries), len(protocol_counts), len(by_room))
    return {
        "ok": True,
        "devices": len(entries),
        "protocols": protocol_counts,
        "protocol_count": len(protocol_counts),
        "by_protocol": {name: sorted(v) for name, v in sorted(by_protocol.items())},
        "rooms": {name: sorted(v) for name, v in sorted(by_room.items())},
        "room_count": len(by_room),
        "duplicates": duplicates,
        "duplicate_count": len(duplicates),
        "no_protocol": no_protocol[:50],
        "no_room": no_room[:50],
        "protocol_notes": notes,
        "verdict": verdict,
        "rule": "one canonical device name, one protocol per device, one room per device",
    }


def home_scene_plan(scenes: Any = None) -> Dict[str, Any]:
    """Audit home-automation scenes: action totals, device spread and duplicate actions."""
    if scenes is None:
        return _missing("scenes", [{"name": "evening",
                                    "actions": ["lamp on", "blind close"],
                                    "devices": ["lamp", "blind"]}])
    rows: List[Dict[str, Any]] = []
    problems: List[str] = []
    duplicates: List[Dict[str, Any]] = []
    action_total = 0
    scene_names: List[str] = []
    for index, item in enumerate(_as_list(scenes), 1):
        if not isinstance(item, dict):
            problems.append("scene %d is not a dict" % index)
            continue
        name = rb.clean(item.get("name") or item.get("scene") or ("scene %d" % index),
                        80).strip() or ("scene %d" % index)
        scene_names.append(name)
        raw_actions = item.get("actions")
        if isinstance(raw_actions, (int, float)) and not isinstance(raw_actions, bool):
            actions = [("action %d" % i) for i in range(1, max(0, _int(raw_actions, 0)) + 1)]
        else:
            actions = [rb.clean(a, 120).strip() for a in _as_list(raw_actions)]
            actions = [a for a in actions if a]
        devices = [rb.clean(d, 80).strip() for d in _as_list(item.get("devices"))]
        devices = [d for d in devices if d]
        counts: Dict[str, int] = {}
        label: Dict[str, str] = {}
        for action in actions:
            key = action.casefold()
            counts[key] = counts.get(key, 0) + 1
            label.setdefault(key, action)
        for key, count in sorted(counts.items()):
            if count > 1:
                duplicates.append({"scene": name, "action": label[key], "count": count})
        action_total += len(actions)
        if not actions:
            problems.append("scene %s has no actions" % name)
        if not devices:
            problems.append("scene %s touches no device" % name)
        rows.append({"scene": name, "actions": len(actions), "devices": len(devices),
                     "device_list": devices[:50], "unique_actions": len(counts)})
    unique_scenes = {n.casefold() for n in scene_names}
    if len(unique_scenes) < len(scene_names):
        problems.append("duplicate scene name(s): %d of %d are distinct"
                        % (len(unique_scenes), len(scene_names)))
    if duplicates:
        verdict = "%d duplicate action(s) inside a scene: one physical command fires twice" % len(
            duplicates)
    elif problems:
        verdict = "%d scene problem(s): start with %s" % (len(problems), problems[0])
    elif not rows:
        verdict = "no scenes supplied: nothing to plan"
    else:
        verdict = "%d action(s) across %d scene(s), all single-fire" % (action_total, len(rows))
    return {
        "ok": True,
        "scenes": len(rows),
        "actions": action_total,
        "action_rows": rows[:50],
        "devices_per_scene": {r["scene"]: r["devices"] for r in rows},
        "duplicate_actions": duplicates[:50],
        "duplicate_count": len(duplicates),
        "problems": problems[:50],
        "verdict": verdict,
        "rule": "a scene is a list of idempotent commands; the same command twice is a bug",
    }


_BROKER_CAPACITY = 1000.0


def event_budget(devices: Any = 50, events_per_min: Any = 4.0) -> Dict[str, Any]:
    """Convert home-automation event rates into broker load and headroom."""
    n = rb.int_in(devices, 0, 1000000, 50)
    if n <= 0:
        return _missing("devices", {"devices": 50, "events_per_min": 4.0})
    epm = rb.clamp(events_per_min, 0.0, 60000.0, 4.0)
    per_device = round(epm / 60.0, 4)
    total = round(n * per_device, 4)
    headroom = round(_BROKER_CAPACITY - total, 4)
    utilisation = _pct(total, _BROKER_CAPACITY)
    daily = round(total * 86400.0, 4)
    if utilisation <= 50.0:
        verdict = "comfortable: %s msg/s of %s, %s%% used" % (
            total, round(_BROKER_CAPACITY, 4), utilisation)
    elif utilisation <= 80.0:
        verdict = "watch: %s%% of the broker is busy, %s msg/s left" % (utilisation, headroom)
    elif utilisation <= 100.0:
        verdict = "at capacity: %s%% of the broker, no burst headroom" % utilisation
    else:
        verdict = "over capacity by %s msg/s: shard the broker or drop the chatty pollers" % abs(
            headroom)
    return {
        "ok": True,
        "devices": n,
        "events_per_min": epm,
        "per_device_msg_s": per_device,
        "per_device_msg_hour": round(per_device * 3600.0, 4),
        "messages_per_s": total,
        "messages_per_day": daily,
        "broker_capacity": round(_BROKER_CAPACITY, 4),
        "headroom_msg_s": headroom,
        "headroom_pct": _pct(headroom, _BROKER_CAPACITY),
        "utilisation_pct": utilisation,
        "verdict": verdict,
        "rule": "one retained-state message per state change; polling multiplies the rate by the poll interval",
    }


# =========================================================================== #
# ecs
# =========================================================================== #
_DEFAULT_COMPONENTS = ("transform", "render", "physics", "ai")
_BYTES_PER_COMPONENT = 16
_L2_BYTES = 65536


def entity_plan(entities: Any = 10000, components: Any = None) -> Dict[str, Any]:
    """Size entity and component storage for an ECS world and suggest a chunk size."""
    n = rb.int_in(entities, 0, 2000000000, 10000)
    if n <= 0:
        return _missing("entities", {"entities": 10000,
                                     "components": ["transform", "render", "physics", "ai"]})
    if components is None:
        names = list(_DEFAULT_COMPONENTS)
    elif isinstance(components, dict):
        names = [rb.clean(key, 40).strip().lower() for key in components]
    else:
        names = [rb.clean(item, 40).strip().lower() for item in _as_list(components)]
    names = sorted({name for name in names if name})
    if not names:
        names = list(_DEFAULT_COMPONENTS)
    count = len(names)
    per_entity = count * _BYTES_PER_COMPONENT
    total_bytes = n * per_entity
    total_mb = round(total_bytes / (1024.0 * 1024.0), 4)
    target = max(64, _L2_BYTES // max(per_entity, 1))
    chunk = 1 << int(math.floor(math.log2(target))) if target >= 64 else 64
    chunk_bytes = chunk * per_entity
    if total_mb < 128.0:
        tier = "small"
        verdict = "%s MB for %d entities: fits comfortably, chunk at %d entities" % (
            total_mb, n, chunk)
    elif total_mb < 1024.0:
        tier = "normal"
        verdict = "%s MB for %d entities: normal, keep chunks at %d entities (%s KB)" % (
            total_mb, n, chunk, round(chunk_bytes / 1024.0, 4))
    else:
        tier = "large"
        verdict = "%s MB for %d entities: page the archetype storage, never one flat table" % (
            total_mb, n)
    return {
        "ok": True,
        "entities": n,
        "components": names,
        "component_count": count,
        "bytes_per_component": _BYTES_PER_COMPONENT,
        "bytes_per_entity": per_entity,
        "total_bytes": total_bytes,
        "total_mb": total_mb,
        "chunk_entities": chunk,
        "chunk_bytes": chunk_bytes,
        "chunk_kb": round(chunk_bytes / 1024.0, 4),
        "tier": tier,
        "verdict": verdict,
        "rule": "n x components is the dense upper bound; real cost is chunks x archetypes",
    }


def archetype_plan(component_sets: Any = None) -> Dict[str, Any]:
    """Count unique archetypes from component sets and score table fragmentation."""
    if component_sets is None:
        return _missing("component_sets", [["transform", "render"],
                                           ["transform", "physics", "ai"]])
    seen: Dict[tuple, int] = {}
    order: List[tuple] = []
    malformed = 0
    for item in _as_list(component_sets):
        parts: List[str] = []
        if isinstance(item, dict):
            parts = [rb.clean(key, 40).strip().lower() for key in item]
        elif isinstance(item, str):
            parts = [p.strip().lower() for p in re.split(r"[,;|+\s]+", item)]
        elif isinstance(item, (list, tuple, set)):
            parts = [rb.clean(p, 40).strip().lower() for p in item]
        else:
            malformed += 1
            continue
        key = tuple(sorted({p for p in parts if p}))
        if key in seen:
            seen[key] += 1
        else:
            seen[key] = 1
            order.append(key)
    if not seen:
        return _missing("component_sets", [["transform", "render"],
                                           ["transform", "physics", "ai"]])
    unique = len(seen)
    entities = sum(seen.values()) + malformed
    avg_components = round(sum(len(key) for key in seen) / unique, 4)
    fragmentation = _pct(unique, entities)
    single = len([key for key in seen if len(key) <= 1])
    rows = [{"components": list(key), "entities": seen[key]} for key in order[:50]]
    if fragmentation >= 75.0:
        verdict = "%d%% fragmentation: almost every entity is its own archetype, batch the component adds" % fragmentation
    elif fragmentation >= 40.0:
        verdict = "%d%% fragmentation: normal for a mid-size game, watch the archetype count" % (
            fragmentation)
    elif single > unique / 2.0:
        verdict = "%d of %d archetypes hold one component: the table will thrash on queries" % (
            single, unique)
    else:
        verdict = "healthy: %d archetype(s) for %d entity set(s), %s components each on average" % (
            unique, entities, avg_components)
    return {
        "ok": True,
        "component_sets": entities,
        "archetypes": unique,
        "unique_archetypes": unique,
        "avg_components": avg_components,
        "fragmentation_pct": fragmentation,
        "single_component_archetypes": single,
        "malformed": malformed,
        "archetype_rows": rows,
        "verdict": verdict,
        "rule": "fragmentation here is unique archetypes / supplied component sets (the entity proxy)",
    }


def query_cost(component_counts: Any = None) -> Dict[str, Any]:
    """Cost a component query from per-component entity counts (the smallest list drives)."""
    if component_counts is None:
        return _missing("component_counts", {"transform": 10000, "render": 8000,
                                             "physics": 2000})
    items: List[Any] = []
    if isinstance(component_counts, dict):
        items = list(component_counts.items())
    else:
        for item in _as_list(component_counts):
            if isinstance(item, dict):
                items.append((item.get("component") or item.get("name"), item.get("count")))
            else:
                return {"ok": False,
                        "error": "component_counts must be a mapping of component -> count",
                        "example": {"transform": 10000, "render": 8000, "physics": 2000}}
    counts: Dict[str, int] = {}
    for key, value in items:
        name = rb.clean(key, 60).strip().lower()
        if not name:
            continue
        counts[name] = max(0, _int(value, 0))
    if not counts:
        return {"ok": False,
                "error": "component_counts must be a mapping of component -> count",
                "example": {"transform": 10000, "render": 8000, "physics": 2000}}
    ordered = sorted(counts.items(), key=lambda pair: (pair[1], pair[0]))
    rarest, min_count = ordered[0]
    largest = ordered[-1][1]
    world = max(largest, 1)
    naive = sum(counts.values())
    selectivity = round(min_count / float(world), 6)
    zero = [name for name, value in ordered if value <= 0]
    if zero:
        verdict = "%s has %d entities: the full query is empty, do not allocate for it" % (
            zero[0], counts[zero[0]])
    else:
        verdict = "drive from %s (%d entities, %s%% of the world) and filter the rest" % (
            rarest, min_count, round(selectivity * 100.0, 4))
    return {
        "ok": True,
        "components": len(counts),
        "counts": dict(sorted(counts.items())),
        "rarest": rarest,
        "rarest_count": min_count,
        "largest": ordered[-1][0],
        "largest_count": largest,
        "drive_order": [name for name, _ in ordered],
        "query_all_count": min_count,
        "query_any_upper": min(naive, world),
        "naive_scan": naive,
        "saving_pct": _pct(naive - min_count, naive),
        "selectivity": selectivity,
        "selectivity_pct": _pct(min_count, world),
        "zero_components": zero,
        "verdict": verdict,
        "rule": "an AND query costs the smallest list; an OR query is bounded by the world, not by the sum",
    }


__all__ = [
    "kernel_plan", "iso_plan", "syscall_plan", "boot_budget",
    "desktop_plan", "bundle_plan", "sign_plan", "runtime_budget",
    "browser_profile", "browser_privacy_check", "engine_budget",
    "automation_plan", "stealth_check", "session_budget",
    "device_map", "home_scene_plan", "event_budget",
    "entity_plan", "archetype_plan", "query_cost",
]
