"""CycloneDX integration for OKTIMAS — official ``cyclonedx-python-lib`` (Apache-2.0).

Row #430. SBOM banane aur validate karne ke liye official library.
Verified API (2026-12-19):
* ``cyclonedx.model.bom.Bom``
* ``cyclonedx.model.component.Component(name=..., version=..., type=ComponentType.*)``
* ``cyclonedx.output.make_outputter(bom, OutputFormat.JSON, SchemaVersion.V1_6)``
* ``cyclonedx.validation.json.JsonValidator / xml.XmlValidator``
"""

from __future__ import annotations

import logging
from typing import Any, Iterable, Mapping

_logger = logging.getLogger("oktimas.cyclonedx")

_PACKAGE = "cyclonedx-python-lib"
_LICENSE = "Apache-2.0"
_REPO = "https://github.com/CycloneDX/cyclonedx-python-lib"


def _lib() -> Any | None:
    try:
        import cyclonedx  # type: ignore
        return cyclonedx
    except Exception:  # pragma: no cover
        return None


def is_cyclonedx_available() -> bool:
    return _lib() is not None


def _package_version() -> str | None:
    try:
        import importlib.metadata as md
        return md.version(_PACKAGE)
    except Exception:
        return None


def cyclonedx_schema_versions() -> dict[str, Any]:
    lib = _lib()
    if lib is None:
        return {"ok": False, "error": "cyclonedx-python-lib not installed"}
    try:
        from cyclonedx.schema import SchemaVersion  # type: ignore

        versions = [v.name for v in SchemaVersion]
        return {"ok": True, "versions": versions}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def cyclonedx_build_sbom(components: Iterable[Mapping[str, Any]],
                         name: str = "oktimas-sbom", version: str = "1.0",
                         schema_version: str = "V1_6", fmt: str = "json") -> dict[str, Any]:
    """Build a CycloneDX SBOM from a list of component dicts (name/version/type)."""
    lib = _lib()
    if lib is None:
        return {"ok": False, "error": "cyclonedx-python-lib not installed"}
    try:
        from cyclonedx.model.bom import Bom  # type: ignore
        from cyclonedx.model.component import Component, ComponentType  # type: ignore
        from cyclonedx.output import make_outputter  # type: ignore
        from cyclonedx.schema import OutputFormat, SchemaVersion  # type: ignore

        bom = Bom()
        bom.metadata.component = Component(
            name=str(name or "oktimas-sbom"), version=str(version or "1.0"),
            type=ComponentType.APPLICATION)
        for item in components or []:
            if not isinstance(item, Mapping) or not item.get("name"):
                continue
            ctype_name = str(item.get("type") or "library").lower()
            try:
                ctype = ComponentType(ctype_name)
            except Exception:
                ctype = ComponentType.LIBRARY
            comp = Component(name=str(item["name"]),
                             version=str(item.get("version") or ""),
                             type=ctype)
            bom.components.add(comp)

        version_enum = getattr(SchemaVersion, str(schema_version or "V1_6").upper(),
                               None) or SchemaVersion.V1_6
        fmt_enum = OutputFormat.XML if str(fmt or "json").lower() == "xml" else OutputFormat.JSON
        outputter = make_outputter(bom, fmt_enum, version_enum)
        text = outputter.output_as_string()
        return {"ok": True, "format": fmt_enum.name, "schema_version": version_enum.name,
                "component_count": len(list(bom.components)), "sbom": text}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def cyclonedx_validate(sbom_text: str, fmt: str = "json",
                       schema_version: str = "V1_6") -> dict[str, Any]:
    """Validate an SBOM string with the library's schema validators (offline)."""
    lib = _lib()
    if lib is None:
        return {"ok": False, "error": "cyclonedx-python-lib not installed"}
    text = str(sbom_text or "")
    if not text.strip():
        return {"ok": False, "error": "sbom_text is required"}
    try:
        from cyclonedx.schema import SchemaVersion  # type: ignore

        version_enum = getattr(SchemaVersion, str(schema_version or "V1_6").upper(),
                               None) or SchemaVersion.V1_6
        if str(fmt or "json").lower() == "xml":
            from cyclonedx.validation.xml import XmlValidator  # type: ignore
            validator = XmlValidator(version_enum)
        else:
            from cyclonedx.validation.json import JsonValidator  # type: ignore
            validator = JsonValidator(version_enum)
        error = validator.validate_str(text)
        valid = error is None or (isinstance(error, list) and len(error) == 0)
        return {"ok": True, "valid": bool(valid),
                "errors": [] if valid else [str(error)[:2000]]}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def cyclonedx_get_info() -> dict[str, Any]:
    return {
        "name": "CycloneDX",
        "repo": _REPO,
        "license": _LICENSE,
        "package": _PACKAGE,
        "package_version": _package_version(),
        "available": is_cyclonedx_available(),
        "capabilities": [
            "is_cyclonedx_available",
            "cyclonedx_schema_versions",
            "cyclonedx_build_sbom",
            "cyclonedx_validate",
        ],
    }


__all__ = [
    "is_cyclonedx_available",
    "cyclonedx_get_info",
    "cyclonedx_schema_versions",
    "cyclonedx_build_sbom",
    "cyclonedx_validate",
]
