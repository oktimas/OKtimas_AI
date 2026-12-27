"""Security / DFIR / recon CLI tooling for OKTIMAS — real local tool bindings.

Ye module 20+ security CLI tools ko OKTIMAS mein bind karta hai. Har tool:
* ``shutil.which`` se resolve hota hai (ya ``SEC_CLI_BIN_DIR`` override);
* direct binary + args ke sath ``subprocess.run(shell=False)`` se chalta hai
  (koi shell injection nahi, timeout + capped output);
* network-based tools (nuclei, subfinder, amass, assetfinder, theHarvester,
  sherlock, holehe, dnstwist) ke liye ``SEC_ALLOW_NETWORK=1`` gate hai;
* destructive/write operations nahi karta (scans/analysis only).

Covered rows (audit aliases): 388–418, 420, 424–429, 433, 434 etc.
Licence note: ye sirf installed binaries ko invoke karta hai — koi upstream
code copy nahi. Upstream licences (GPL/AGPL/Apache/MIT) un binaries par lagti
hain, is module par nahi.
"""

from __future__ import annotations

import logging
import os
import shutil
import subprocess
from typing import Any, Mapping

_logger = logging.getLogger("oktimas.sec_cli")

_MAX_OUTPUT = 20000

# name -> (binary, category, network?, description)
_CATALOG: dict[str, dict[str, Any]] = {
    "yara": {"binary": "yara", "category": "malware", "network": False,
             "desc": "YARA malware pattern scan"},
    "capa": {"binary": "capa", "category": "malware", "network": False,
             "desc": "capa capability analysis"},
    "radare2": {"binary": "r2", "category": "malware", "network": False,
                "desc": "radare2 reverse engineering"},
    "ghidra": {"binary": "analyzeHeadless", "category": "malware", "network": False,
               "desc": "Ghidra headless analysis"},
    "dbg": {"binary": "osqueryi", "category": "dfir", "network": False,
            "desc": "osquery interactive SQL"},
    "osquery": {"binary": "osqueryi", "category": "dfir", "network": False,
                "desc": "osquery interactive SQL"},
    "volatility3": {"binary": "vol", "category": "dfir", "network": False,
                    "desc": "Volatility3 memory forensics"},
    "sleuthkit": {"binary": "fls", "category": "dfir", "network": False,
                  "desc": "Sleuth Kit file listing"},
    "plaso": {"binary": "log2timeline.py", "category": "dfir", "network": False,
              "desc": "Plaso timeline creation"},
    "psort": {"binary": "psort.py", "category": "dfir", "network": False,
              "desc": "Plaso timeline output"},
    "suricata": {"binary": "suricata", "category": "netsec", "network": False,
                 "desc": "Suricata IDS/IPS"},
    "zeek": {"binary": "zeek", "category": "netsec", "network": False,
             "desc": "Zeek network security monitor"},
    "snort": {"binary": "snort", "category": "netsec", "network": False,
              "desc": "Snort3 IDS/IPS"},
    "lynis": {"binary": "lynis", "category": "audit", "network": False,
              "desc": "Lynis system audit"},
    "openscap": {"binary": "oscap", "category": "audit", "network": False,
                 "desc": "OpenSCAP compliance scan"},
    "trivy": {"binary": "trivy", "category": "appsec", "network": False,
              "desc": "Trivy vulnerability scanner"},
    "grype": {"binary": "grype", "category": "sbom", "network": False,
              "desc": "Grype vulnerability scanner"},
    "syft": {"binary": "syft", "category": "sbom", "network": False,
             "desc": "Syft SBOM generator"},
    "gitleaks": {"binary": "gitleaks", "category": "appsec", "network": False,
                 "desc": "gitleaks secret scanner"},
    "trufflehog": {"binary": "trufflehog", "category": "appsec", "network": False,
                   "desc": "trufflehog secret scanner"},
    "falco": {"binary": "falco", "category": "runtime", "network": False,
              "desc": "Falco runtime security"},
    "nuclei": {"binary": "nuclei", "category": "recon", "network": True,
               "desc": "nuclei template scanner"},
    "subfinder": {"binary": "subfinder", "category": "recon", "network": True,
                  "desc": "subfinder subdomain enumeration"},
    "assetfinder": {"binary": "assetfinder", "category": "recon", "network": True,
                    "desc": "assetfinder subdomain enumeration"},
    "amass": {"binary": "amass", "category": "recon", "network": True,
              "desc": "amass attack surface mapping"},
    "theharvester": {"binary": "theHarvester", "category": "recon", "network": True,
                     "desc": "theHarvester OSINT"},
    "sherlock": {"binary": "sherlock", "category": "recon", "network": True,
                 "desc": "sherlock username search"},
    "holehe": {"binary": "holehe", "category": "recon", "network": True,
               "desc": "holehe email registration check"},
    "dnstwist": {"binary": "dnstwist", "category": "recon", "network": True,
                 "desc": "dnstwist typosquat detection"},
    "clamscan": {"binary": "clamscan", "category": "malware", "network": False,
                 "desc": "ClamAV scanner"},
    "lynis2": {"binary": "lynis", "category": "audit", "network": False,
               "desc": "Lynis (alias)"},
}


# --------------------------------------------------------------------------- #
# resolution / run
# --------------------------------------------------------------------------- #
def _resolve_binary(binary: str) -> str | None:
    override_dir = (os.getenv("SEC_CLI_BIN_DIR") or "").strip()
    if override_dir:
        for suffix in ("", ".exe", ".cmd", ".bat"):
            candidate = os.path.join(override_dir, binary + suffix)
            if os.path.isfile(candidate):
                return candidate
    return shutil.which(binary)


def is_sec_cli_available(name: str) -> bool:
    spec = _CATALOG.get(str(name or "").strip().lower())
    if not spec:
        return False
    return _resolve_binary(spec["binary"]) is not None


def sec_cli_catalog() -> dict[str, Any]:
    rows = []
    for name, spec in _CATALOG.items():
        rows.append({"name": name, "binary": spec["binary"],
                     "category": spec["category"], "network": spec["network"],
                     "available": _resolve_binary(spec["binary"]) is not None,
                     "desc": spec["desc"]})
    return {"ok": True, "count": len(rows), "tools": rows}


def sec_cli_run(name: str, args: list[str] | None = None,
                timeout: int = 120, cwd: str = "",
                allow_network: bool = False) -> dict[str, Any]:
    """Run a catalogued CLI tool directly (no shell), capped output."""
    spec = _CATALOG.get(str(name or "").strip().lower())
    if not spec:
        return {"ok": False, "error": f"unknown tool {name!r}",
                "available": sorted(_CATALOG)}
    if spec["network"] and not allow_network and os.getenv("SEC_ALLOW_NETWORK") != "1":
        return {"ok": False, "network": True,
                "error": ("network tool refused: pass allow_network=True or set "
                          "SEC_ALLOW_NETWORK=1 (explicit scope/authorisation needed)")}
    binary = _resolve_binary(spec["binary"])
    if not binary:
        return {"ok": False, "available": False,
                "error": f"binary not found: {spec['binary']} (install it or set SEC_CLI_BIN_DIR)"}
    argv = [binary] + [str(a) for a in (args or [])]
    try:
        proc = subprocess.run(argv, capture_output=True, text=True,
                              timeout=int(timeout or 120), shell=False,
                              cwd=cwd or None)
    except subprocess.TimeoutExpired:
        return {"ok": False, "timeout": True, "error": f"{spec['binary']} timed out after {timeout}s"}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    stdout = (proc.stdout or "")[:_MAX_OUTPUT]
    stderr = (proc.stderr or "")[:_MAX_OUTPUT]
    return {"ok": proc.returncode == 0, "tool": name, "binary": spec["binary"],
            "returncode": proc.returncode, "stdout": stdout, "stderr": stderr}


def sec_cli_version(name: str) -> dict[str, Any]:
    spec = _CATALOG.get(str(name or "").strip().lower())
    if not spec:
        return {"ok": False, "error": f"unknown tool {name!r}"}
    for flag in ("--version", "-version", "version"):
        out = sec_cli_run(name, [flag], timeout=20)
        if out.get("ok"):
            first = (out.get("stdout") or out.get("stderr") or "").strip().splitlines()
            return {"ok": True, "tool": name, "version": first[0] if first else ""}
    return {"ok": False, "tool": name, "error": "no version output"}


# --------------------------------------------------------------------------- #
# per-tool convenience wrappers (real invocations)
# --------------------------------------------------------------------------- #
def yara_scan(rules: str, target: str, recursive: bool = True) -> dict[str, Any]:
    args = (["-r"] if recursive else []) + [rules, target]
    return sec_cli_run("yara", args)


def capa_analyze(sample: str, json_output: bool = True) -> dict[str, Any]:
    return sec_cli_run("capa", (["-j"] if json_output else []) + [sample])


def radare2_info(binary: str, commands: str = "iI;ie;ii") -> dict[str, Any]:
    return sec_cli_run("radare2", ["-q", "-c", commands, binary])


def trivy_scan(target: str, scan_type: str = "fs", timeout: int = 300) -> dict[str, Any]:
    return sec_cli_run("trivy", [scan_type, "--format", "json", "--quiet", target],
                       timeout=timeout)


def grype_scan(target: str, timeout: int = 300) -> dict[str, Any]:
    return sec_cli_run("grype", ["-o", "json", target], timeout=timeout)


def syft_scan(target: str, timeout: int = 300) -> dict[str, Any]:
    return sec_cli_run("syft", ["-o", "json", target], timeout=timeout)


def gitleaks_scan(path: str, timeout: int = 300) -> dict[str, Any]:
    return sec_cli_run("gitleaks", ["detect", "--no-git", "--source", path,
                                    "--report-format", "json", "--report-path", "-"],
                       timeout=timeout)


def trufflehog_scan(path: str, timeout: int = 300) -> dict[str, Any]:
    return sec_cli_run("trufflehog", ["filesystem", path, "--json"],
                       timeout=timeout)


def osquery_query(sql: str, timeout: int = 60) -> dict[str, Any]:
    return sec_cli_run("osquery", ["--json", sql], timeout=timeout)


def zeek_analyze(pcap: str, cwd: str = "") -> dict[str, Any]:
    return sec_cli_run("zeek", ["-C", "-r", pcap], cwd=cwd)


def suricata_scan(pcap: str, logdir: str = ".", extra: list[str] | None = None) -> dict[str, Any]:
    return sec_cli_run("suricata", ["-r", pcap, "-l", logdir] + list(extra or []))


def snort_scan(config: str, pcap: str) -> dict[str, Any]:
    return sec_cli_run("snort", ["-c", config, "-r", pcap])


def lynis_audit() -> dict[str, Any]:
    return sec_cli_run("lynis", ["audit", "system", "--quick"], timeout=600)


def openscap_scan(xccdf: str, profile: str = "", results: str = "") -> dict[str, Any]:
    args = ["xccdf", "eval"]
    if profile:
        args += ["--profile", profile]
    if results:
        args += ["--results", results]
    args.append(xccdf)
    return sec_cli_run("openscap", args, timeout=600)


def plaso_timeline(source: str, storage: str) -> dict[str, Any]:
    return sec_cli_run("plaso", [storage, source], timeout=900)


def plaso_export(storage: str, output: str) -> dict[str, Any]:
    return sec_cli_run("psort", ["-o", "json", "-w", output, storage], timeout=900)


def volatility3_pslist(memory: str, plugin: str = "windows.pslist") -> dict[str, Any]:
    return sec_cli_run("volatility3", ["-f", memory, plugin], timeout=600)


def sleuthkit_list(image: str) -> dict[str, Any]:
    return sec_cli_run("sleuthkit", ["-r", image], timeout=300)


def clamscan_scan(path: str) -> dict[str, Any]:
    return sec_cli_run("clamscan", ["-r", "--infected", "--no-summary", path], timeout=600)


def nuclei_scan(url: str, allow_network: bool = False) -> dict[str, Any]:
    return sec_cli_run("nuclei", ["-u", url, "-jsonl"], timeout=600,
                       allow_network=allow_network)


def subfinder_enum(domain: str, allow_network: bool = False) -> dict[str, Any]:
    return sec_cli_run("subfinder", ["-d", domain, "-json"], timeout=300,
                       allow_network=allow_network)


def assetfinder_enum(domain: str, allow_network: bool = False) -> dict[str, Any]:
    return sec_cli_run("assetfinder", [domain], timeout=300,
                       allow_network=allow_network)


def amass_enum(domain: str, allow_network: bool = False) -> dict[str, Any]:
    return sec_cli_run("amass", ["enum", "-d", domain], timeout=900,
                       allow_network=allow_network)


def theharvester_search(domain: str, source: str = "all",
                        allow_network: bool = False) -> dict[str, Any]:
    return sec_cli_run("theharvester", ["-d", domain, "-b", source], timeout=600,
                       allow_network=allow_network)


def sherlock_search(username: str, allow_network: bool = False) -> dict[str, Any]:
    return sec_cli_run("sherlock", [username, "--json"], timeout=300,
                       allow_network=allow_network)


def holehe_search(email: str, allow_network: bool = False) -> dict[str, Any]:
    return sec_cli_run("holehe", [email], timeout=300, allow_network=allow_network)


def dnstwist_scan(domain: str, allow_network: bool = False) -> dict[str, Any]:
    return sec_cli_run("dnstwist", ["--json", domain], timeout=300,
                       allow_network=allow_network)


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def sec_cli_get_info() -> dict[str, Any]:
    catalog = sec_cli_catalog()
    available = [row["name"] for row in catalog["tools"] if row["available"]]
    return {
        "name": "OKTIMAS Security CLI toolchain",
        "license": "invokes installed binaries only (no upstream code copied)",
        "available": True,
        "tool_count": catalog["count"],
        "available_tools": available,
        "network_gate": "SEC_ALLOW_NETWORK=1 or allow_network=True",
        "bin_override": "SEC_CLI_BIN_DIR",
        "capabilities": [
            "is_sec_cli_available",
            "sec_cli_catalog",
            "sec_cli_run",
            "sec_cli_version",
            "yara_scan",
            "capa_analyze",
            "radare2_info",
            "trivy_scan",
            "grype_scan",
            "syft_scan",
            "gitleaks_scan",
            "trufflehog_scan",
            "osquery_query",
            "zeek_analyze",
            "suricata_scan",
            "snort_scan",
            "lynis_audit",
            "openscap_scan",
            "plaso_timeline",
            "plaso_export",
            "volatility3_pslist",
            "sleuthkit_list",
            "clamscan_scan",
            "nuclei_scan",
            "subfinder_enum",
            "assetfinder_enum",
            "amass_enum",
            "theharvester_search",
            "sherlock_search",
            "holehe_search",
            "dnstwist_scan",
        ],
    }


__all__ = [
    "is_sec_cli_available",
    "sec_cli_catalog",
    "sec_cli_run",
    "sec_cli_version",
    "sec_cli_get_info",
    "yara_scan",
    "capa_analyze",
    "radare2_info",
    "trivy_scan",
    "grype_scan",
    "syft_scan",
    "gitleaks_scan",
    "trufflehog_scan",
    "osquery_query",
    "zeek_analyze",
    "suricata_scan",
    "snort_scan",
    "lynis_audit",
    "openscap_scan",
    "plaso_timeline",
    "plaso_export",
    "volatility3_pslist",
    "sleuthkit_list",
    "clamscan_scan",
    "nuclei_scan",
    "subfinder_enum",
    "assetfinder_enum",
    "amass_enum",
    "theharvester_search",
    "sherlock_search",
    "holehe_search",
    "dnstwist_scan",
]

