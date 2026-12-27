"""SAML 2.0 metadata integration for OKTIMAS — rows #444 (SimpleSAMLphp) & #445 (Shibboleth).

Clean-room SAML metadata parser/validator (no upstream code copied; SimpleSAMLphp
GPL-3.0, Shibboleth Apache-2.0 style — sirf standard XML facts).

What it does
------------
* Parse IdP/SP metadata XML (defusedxml — XXE-safe) and summarise entities:
  entityID, roles (IDPSSODescriptor / SPSSODescriptor), SSO endpoints + bindings,
  ACS endpoints, signing certificates.
* Structural validation (missing entityID, no SSO endpoint, etc.).
* Optional metadata fetch over HTTP (network gated).

Safety
------
* Import never blocked; defusedxml missing => clean ``{"ok": False, ...}``.
* No network at import; no network in tests.
* Network metadata fetch requires ``SAML_ALLOW_NETWORK=1`` or ``allow_network=True``.
* Pure parsing is offline.
"""

from __future__ import annotations

import logging
import os
from typing import Any

_logger = logging.getLogger("oktimas.saml")

_NS = {
    "md": "urn:oasis:names:tc:SAML:2.0:metadata",
    "ds": "http://www.w3.org/2000/09/xmldsig#",
}


def _xml() -> Any | None:
    try:
        import defusedxml.ElementTree as ET  # type: ignore
        return ET
    except Exception:  # pragma: no cover
        return None


def is_saml_available() -> bool:
    return _xml() is not None


def _text(elem: Any) -> str:
    return (elem.text or "").strip() if elem is not None else ""


def saml_parse_metadata(xml_text: str) -> dict[str, Any]:
    """Parse SAML metadata XML -> entity summaries (offline, XXE-safe)."""
    ET = _xml()
    if ET is None:
        return {"ok": False, "error": "defusedxml not installed"}
    text = str(xml_text or "")
    if not text.strip():
        return {"ok": False, "error": "xml_text is required"}
    try:
        root = ET.fromstring(text)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}

    entities: list[dict[str, Any]] = []
    descriptors = root.findall(".//md:EntityDescriptor", _NS)
    if root.tag.endswith("EntityDescriptor"):
        descriptors = [root] + descriptors
    for desc in descriptors:
        entity_id = desc.get("entityID", "")
        roles: list[str] = []
        sso: list[dict[str, str]] = []
        acs: list[dict[str, str]] = []
        certs = 0
        for idp in desc.findall(".//md:IDPSSODescriptor", _NS):
            roles.append("idp")
            for s in idp.findall("md:SingleSignOnService", _NS):
                sso.append({"binding": s.get("Binding", ""), "location": s.get("Location", "")})
            certs += len(idp.findall(".//ds:X509Certificate", _NS))
        for sp in desc.findall(".//md:SPSSODescriptor", _NS):
            roles.append("sp")
            for a in sp.findall("md:AssertionConsumerService", _NS):
                acs.append({"binding": a.get("Binding", ""), "location": a.get("Location", ""),
                            "index": a.get("index", "")})
            certs += len(sp.findall(".//ds:X509Certificate", _NS))
        entities.append({"entity_id": entity_id, "roles": roles,
                         "sso_endpoints": sso, "acs_endpoints": acs,
                         "certificates": certs})
    return {"ok": True, "entity_count": len(entities), "entities": entities}


def saml_validate_metadata(xml_text: str) -> dict[str, Any]:
    """Structural validation of SAML metadata (offline)."""
    parsed = saml_parse_metadata(xml_text)
    if not parsed.get("ok"):
        return parsed
    issues: list[str] = []
    if not parsed["entities"]:
        issues.append("no EntityDescriptor found")
    for ent in parsed["entities"]:
        label = ent.get("entity_id") or "<no entityID>"
        if not ent.get("entity_id"):
            issues.append("EntityDescriptor missing entityID")
        if not ent.get("roles"):
            issues.append(f"{label}: no IDPSSODescriptor/SPSSODescriptor")
        if "idp" in ent.get("roles", []) and not ent.get("sso_endpoints"):
            issues.append(f"{label}: IdP has no SingleSignOnService")
        if "sp" in ent.get("roles", []) and not ent.get("acs_endpoints"):
            issues.append(f"{label}: SP has no AssertionConsumerService")
        if ent.get("certificates", 0) == 0:
            issues.append(f"{label}: no X509 signing certificate")
    return {"ok": True, "valid": not issues, "issues": issues,
            "entity_count": parsed["entity_count"], "entities": parsed["entities"]}


def saml_fetch_metadata(url: str, allow_network: bool = False,
                        timeout: int = 20) -> dict[str, Any]:
    """Fetch metadata XML over HTTP(S) — network gated."""
    url = str(url or "").strip()
    if not url:
        return {"ok": False, "error": "url is required"}
    if not allow_network and os.getenv("SAML_ALLOW_NETWORK") != "1":
        return {"ok": False, "network": True,
                "error": ("network fetch refused: pass allow_network=True or set "
                          "SAML_ALLOW_NETWORK=1")}
    try:
        import httpx  # type: ignore

        with httpx.Client(timeout=float(timeout or 20), follow_redirects=True) as client:
            response = client.get(url, headers={"Accept": "application/samlmetadata+xml, application/xml, text/xml"})
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    body = response.text
    out = {"ok": response.is_success, "status": response.status_code, "xml": body[:200000]}
    if not response.is_success:
        out["error"] = f"HTTP {response.status_code}"
    return out


def saml_get_info() -> dict[str, Any]:
    return {
        "name": "SAML 2.0 metadata (SimpleSAMLphp / Shibboleth)",
        "license": "clean-room parser (defusedxml); standard OASIS SAML metadata XML",
        "available": is_saml_available(),
        "network_gate": "SAML_ALLOW_NETWORK=1 or allow_network=True",
        "capabilities": [
            "is_saml_available",
            "saml_parse_metadata",
            "saml_validate_metadata",
            "saml_fetch_metadata",
        ],
    }


__all__ = [
    "is_saml_available",
    "saml_parse_metadata",
    "saml_validate_metadata",
    "saml_fetch_metadata",
    "saml_get_info",
]
