# -*- coding: utf-8 -*-
"""License policy — OKTIMAS ke liye kaunsi upstream license kya allow karti hai.

Rule (Hassan ka mission + AGENTS.md safety):
  * Permissive  -> hum wrapper likh sakte hain, attribution lazmi. Vendoring
                   (code copy) allowed jab zaroorat ho.
  * Copyleft    -> wrapper-only: hum upstream code product me vendor NAHI
                   karte, sirf API/binary ko call karte hain + attribution.
  * Unknown / proprietary -> reference-only: sirf metadata + docs link.

Note: yahan koi legal fatwa nahi — ye engineering guardrail hai. Attribution
har case me SPEC me chali jati hai (name + url + license + copyright line).
"""
from __future__ import annotations

PERMISSIVE = {
    "mit", "apache-2.0", "bsd-2-clause", "bsd-3-clause", "bsd-3-clause-clear",
    "isc", "mpl-2.0", "unlicense", "cc0-1.0", "0bsd", "zlib", "boost",
    "postgresql", "python-2.0", "artistic-2.0", "wtfpl", "cc-by-4.0",
    "cc-by-3.0", "public-domain", "ncsa", "x11", "bsl-1.0",
}
COPYLEFT = {
    "gpl-2.0", "gpl-2.0-only", "gpl-2.0-or-later", "gpl-3.0", "gpl-3.0-only",
    "gpl-3.0-or-later", "agpl-3.0", "agpl-3.0-only", "agpl-3.0-or-later",
    "lgpl-2.1", "lgpl-2.1-only", "lgpl-2.1-or-later", "lgpl-3.0",
    "lgpl-3.0-only", "lgpl-3.0-or-later", "mpl-1.1", "epl-2.0", "eupl-1.2",
    "osl-3.0", "sspl-1.0",
}
RESTRICTED = {"busl-1.1", "elastic-2.0", "cc-by-nc-4.0", "cc-by-nc-sa-4.0",
              "cc-by-sa-4.0", "commons-clause", "unknown", ""}


def classify(spdx: str | None) -> dict:
    key = (spdx or "").strip().lower()
    if key in PERMISSIVE:
        return {"policy": "wrapper+vendor-allowed", "family": "permissive",
                "copy_ok": True}
    if key in COPYLEFT:
        return {"policy": "wrapper-only", "family": "copyleft", "copy_ok": False}
    if key in RESTRICTED:
        return {"policy": "reference-only", "family": "restricted", "copy_ok": False}
    if "gpl" in key or "agpl" in key:
        return {"policy": "wrapper-only", "family": "copyleft", "copy_ok": False}
    if key.startswith("cc-by") and "nc" not in key and "sa" not in key:
        return {"policy": "wrapper+vendor-allowed", "family": "permissive",
                "copy_ok": True}
    return {"policy": "reference-only", "family": "unknown", "copy_ok": False}


def attribution(name: str, url: str, license_spdx: str) -> str:
    lic = license_spdx or "license upstream repo me"
    return (f"{name} — {url} — upstream license: {lic}. "
            f"OKTIMAS ise wrapper/integration ke tor par use karta hai; "
            f"upstream code ka copyright upstream authors ke paas hai.")


__all__ = ["classify", "attribution", "PERMISSIVE", "COPYLEFT", "RESTRICTED"]
