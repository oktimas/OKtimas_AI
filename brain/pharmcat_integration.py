"""PharmCAT — VCF / pharmacogenomics report format (600-list #395).

Upstream: https://github.com/PharmGKB/PharmCAT (MPL-2.0, verified via GitHub API
2026-12-19). No Java/HTML code is copied; this module independently parses the
public **VCF genotype** lines and the PharmCAT **report JSON** shape.

Ops (offline, deterministic)
    parse_vcf(text)        VCF header + variants -> samples/genotypes
    summarize_report(payload)  PharmCAT report JSON -> genes/drugs/guidelines
    info()
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict, List

REPO = "https://github.com/PharmGKB/PharmCAT"
LICENSE = "MPL-2.0"
LICENSE_VERIFIED = "GitHub API license.spdx_id == MPL-2.0 (2026-12-19); no code copied"
MAX_TEXT = 20_000_000
MAX_VARIANTS = 50_000


def _text(value: Any, limit: int = 300) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def parse_vcf(payload: str) -> Dict[str, Any]:
    """Parse VCF text (header + genotype columns) (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    if len(payload) > MAX_TEXT:
        return {"ok": False, "error": f"VCF too large (> {MAX_TEXT} bytes)"}
    samples: List[str] = []
    variants: List[Dict[str, Any]] = []
    rsids: Dict[str, int] = {}
    header_seen = False
    for raw in payload.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("##"):
            continue
        if line.startswith("#CHROM"):
            header_seen = True
            cols = line.lstrip("#").split("\t")
            if len(cols) > 9:
                samples = [_text(c, 80) for c in cols[9:]]
            continue
        if line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) < 8:
            continue
        if len(variants) >= MAX_VARIANTS:
            break
        genotype_calls = []
        if len(parts) > 9:
            for index, call in enumerate(parts[9:]):
                gt = call.split(":")[0]
                name = samples[index] if index < len(samples) else f"sample{index}"
                genotype_calls.append({"sample": name, "gt": _text(gt, 20)})
        rsid = _text(parts[2], 40)
        if rsid.startswith("rs"):
            rsids[rsid] = rsids.get(rsid, 0) + 1
        variants.append({
            "chrom": _text(parts[0], 20), "pos": parts[1], "id": rsid,
            "ref": _text(parts[3], 60), "alt": _text(parts[4], 120),
            "qual": _text(parts[5], 20), "filter": _text(parts[6], 40),
            "genotypes": genotype_calls[:20],
        })
    if not header_seen and not variants:
        return {"ok": False, "error": "not a VCF (no #CHROM header or variants)"}
    return {"ok": True, "samples": samples, "sample_count": len(samples),
            "variants": len(variants), "rsids": len(rsids),
            "first_variants": variants[:20]}


def summarize_report(payload: Any) -> Dict[str, Any]:
    """Summarise a PharmCAT report JSON (offline)."""
    if isinstance(payload, str):
        try:
            data = json.loads(payload)
        except Exception as exc:
            return {"ok": False, "error": f"invalid JSON: {exc}"}
    else:
        data = payload
    if not isinstance(data, dict):
        return {"ok": False, "error": "report must be an object"}
    genes = data.get("genes") if isinstance(data.get("genes"), dict) else {}
    drugs = data.get("drugs") if isinstance(data.get("drugs"), dict) else {}
    gene_rows: List[Dict[str, Any]] = []
    for name, info in list(genes.items())[:500]:
        if not isinstance(info, dict):
            continue
        call = info.get("call") if isinstance(info.get("call"), dict) else {}
        diplo = call.get("diplotypes") or call.get("diplotype")
        if isinstance(diplo, (list, tuple)):
            diplo = diplo[0] if diplo else ""
        gene_rows.append({
            "gene": _text(name, 40),
            "phenotype": _text(call.get("phenotype"), 120),
            "diplotype": _text(diplo, 120),
            "recommendation": _text(call.get("recommendation"), 200),
        })
    drug_names = [_text(k, 80) for k in list(drugs.keys())[:500]]
    return {"ok": True, "genes": len(gene_rows), "drugs": len(drug_names),
            "gene_rows": gene_rows, "drug_names": drug_names}


def info() -> Dict[str, Any]:
    return {
        "number": 395,
        "name": "PharmCAT (VCF/report format)",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["parse_vcf", "summarize_report", "info"],
        "native_tools": ["pharmcat_vcf", "pharmcat_report", "pharmcat_info"],
        "limits": {"max_variants": MAX_VARIANTS},
        "note": "independent VCF/report parser; no PharmCAT code copied",
    }


def tool_vcf(payload: str) -> Dict[str, Any]:
    return parse_vcf(payload)


def tool_report(payload: Any) -> Dict[str, Any]:
    return summarize_report(payload)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "parse_vcf", "summarize_report", "info",
           "tool_vcf", "tool_report", "tool_info"]
