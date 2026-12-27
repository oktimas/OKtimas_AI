# Real Integration — Security/DFIR/Recon CLI Toolchain (#390–#434 subset)

**Date:** 2026-12-19 · **Status:** ✅ real local binary bindings, tests green
**Module:** `brain/sec_cli_integration.py` · **Tests:** `tests/test_sec_cli_real.py`

---

## 1. Approach

In rows **390–434** of the list, most tools are **CLI binaries** (YARA, capa,
radare2, Ghidra headless, osquery, Suricata, Zeek, Snort3, Lynis, OpenSCAP,
Plaso, Volatility3, Sleuth Kit, ClamAV, Trivy, Grype, Syft, gitleaks,
trufflehog, nuclei, subfinder, assetfinder, amass, theHarvester, sherlock,
holehe, dnstwist, falco). Upstream licences are GPL/AGPL/Apache/MIT — **koi
upstream code copy nahi**, sirf installed binaries ko invoke kiya jata hai.

Har tool ke liye:
- `shutil.which(binary)` (ya `SEC_CLI_BIN_DIR` override) se resolve
- `subprocess.run(shell=False, timeout=...)`, capped output (20k chars)
- **network tools** (nuclei, subfinder, assetfinder, amass, theHarvester,
  sherlock, holehe, dnstwist) ke liye `SEC_ALLOW_NETWORK=1` ya
  `allow_network=True` gate (explicit scope)

## 2. Covered rows

| Row | Tool | Wrapper |
|---|---|---|
| 390 | osquery | `osquery_query`, `sec_cli_run("osquery", ...)` |
| 393 | Suricata | `suricata_scan` |
| 394 | Zeek | `zeek_analyze` |
| 395 | Snort3 | `snort_scan` |
| 396 | YARA | `yara_scan` |
| 397 | capa | `capa_analyze` |
| 398 | Ghidra | `sec_cli_run("ghidra", ...)` / `sec_cli_version("ghidra")` |
| 399 | radare2 | `radare2_info` |
| 402 | Sleuth Kit | `sleuthkit_list` |
| 403 | Volatility3 | `volatility3_pslist` |
| 405 | Plaso | `plaso_timeline`, `plaso_export` |
| 409 | theHarvester | `theharvester_search` (network gate) |
| 410 | Amass | `amass_enum` (network gate) |
| 412 | sherlock | `sherlock_search` (network gate) |
| 413 | holehe | `holehe_search` (network gate) |
| 416 | dnstwist | `dnstwist_scan` (network gate) |
| 417 | subfinder | `subfinder_enum` (network gate) |
| 418 | assetfinder | `assetfinder_enum` (network gate) |
| 420 | nuclei | `nuclei_scan` (network gate) |
| 424 | gitleaks | `gitleaks_scan` |
| 425 | trufflehog | `trufflehog_scan` |
| 426 | falco | `sec_cli_version("falco")` + generic runner |
| 427 | Trivy | `trivy_scan` |
| 428 | Grype | `grype_scan` |
| 429 | Syft | `syft_scan` |
| 433 | OpenSCAP | `openscap_scan` |
| 434 | Lynis | `lynis_audit` |

## 3. Verification (offline)

`tests/test_sec_cli_real.py` temp dir mein `.cmd` shims banata hai aur
`SEC_CLI_BIN_DIR` set karta hai — yani asli subprocess plumbing test hota hai
bina kisi real tool ke:

```
python -m unittest discover -s tests -p "test_sec_cli_real.py" -v
-> Ran 11 tests ... OK (3.4s)
```

Coverage: catalog/availability, real invocation arg passing, wrapper args
(yara, trivy, osquery), unknown tool, missing binary, network gate (refused by
default, allowed explicitly / via env).

## 4. Limits (honest)

1. Ye binaries system par installed honi chahiye (warna clean error:
   `binary not found`). Is environment mein koi bhi real binary install nahi kiya.
2. Output parsers nahi (raw stdout/stderr JSON/text capped) — caller parse kare.
3. Rows 382–389, 391–392, 400–401, 404, 406–408, 411, 414–415, 421–423, 430–432
   (SOC platforms / GUIs / libs) alag modules mein aayenge.
