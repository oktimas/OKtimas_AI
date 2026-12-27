"""DICOM integration for OKTIMAS — row #554 (pydicom 3.x).

Real DICOM file handling via the official **pydicom** library:
* read metadata (patient/study/series/modality/transfer syntax)
* list tags (capped)
* validate required UIDs/attributes
* de-identify (best-effort PS3.15 Basic Application Level Confidentiality
  Profile subset: removes PatientName/ID/BirthDate/other patient attributes)

Backward compatible with the earlier shallow module: still exposes
``is_pydicom_available``, ``pydicom_memory_add``, ``pydicom_memory_search``,
``pydicom_get_info``.

Safety
------
* Import never blocked; pydicom missing => clean ``{"ok": False, ...}``.
* Read operations are offline & local.
* De-identify writes a new file only (never overwrites source unless
  ``overwrite=True`` explicitly).
"""

from __future__ import annotations

import logging
import os
from typing import Any

_logger = logging.getLogger("oktimas.pydicom")

_REPO = "https://github.com/pydicom/pydicom"
_LICENSE = "MIT"

# PS3.15 Basic Application Level Confidentiality Profile — common patient fields.
_PHI_TAGS = (
    "PatientName", "PatientID", "PatientBirthDate", "PatientSex", "PatientAge",
    "PatientAddress", "PatientTelephoneNumbers", "OtherPatientIDs",
    "OtherPatientNames", "ReferringPhysicianName", "PerformingPhysicianName",
    "OperatorsName", "InstitutionName", "InstitutionAddress",
    "StudyID", "AccessionNumber",
)


# --------------------------------------------------------------------------- #
# availability / memory (backward compatible)
# --------------------------------------------------------------------------- #
def _sdk() -> Any | None:
    try:
        import pydicom  # type: ignore
        return pydicom
    except Exception:  # pragma: no cover
        return None


def is_pydicom_available() -> bool:
    return _sdk() is not None


def _package_version() -> str | None:
    try:
        import importlib.metadata as md
        return md.version("pydicom")
    except Exception:
        return None


def pydicom_memory_add(text: str, namespace: str = "pydicom") -> str:
    """Add memory using pydicom namespace, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pydicom_memory_search(query: str, namespace: str = "pydicom", k: int = 3) -> list:
    """Search memory using pydicom namespace, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


# --------------------------------------------------------------------------- #
# DICOM operations
# --------------------------------------------------------------------------- #
def _read_ds(path: str) -> tuple[Any | None, dict[str, Any]]:
    sdk = _sdk()
    if sdk is None:
        return None, {"ok": False, "error": "pydicom not installed: pip install pydicom"}
    path = str(path or "").strip()
    if not path:
        return None, {"ok": False, "error": "path is required"}
    if not os.path.isfile(path):
        return None, {"ok": False, "error": "file not found"}
    try:
        ds = sdk.dcmread(path, force=False)
    except Exception as exc:
        return None, {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return ds, {"ok": True}


def _get(ds: Any, name: str) -> str:
    try:
        value = getattr(ds, name, "")
    except Exception:
        return ""
    return str(value) if value is not None else ""


def dicom_read_metadata(path: str) -> dict[str, Any]:
    """Read DICOM metadata summary (offline)."""
    ds, info = _read_ds(path)
    if ds is None:
        return info
    return {
        "ok": True,
        "patient_name": _get(ds, "PatientName"),
        "patient_id": _get(ds, "PatientID"),
        "modality": _get(ds, "Modality"),
        "study_date": _get(ds, "StudyDate"),
        "series_description": _get(ds, "SeriesDescription"),
        "study_instance_uid": _get(ds, "StudyInstanceUID"),
        "series_instance_uid": _get(ds, "SeriesInstanceUID"),
        "sop_instance_uid": _get(ds, "SOPInstanceUID"),
        "sop_class_uid": _get(ds, "SOPClassUID"),
        "rows": int(getattr(ds, "Rows", 0) or 0),
        "columns": int(getattr(ds, "Columns", 0) or 0),
        "transfer_syntax": str(getattr(getattr(ds, "file_meta", None), "TransferSyntaxUID", "") or ""),
    }


def dicom_list_tags(path: str, limit: int = 50) -> dict[str, Any]:
    """List DICOM data elements (tag, keyword, VR, value preview)."""
    ds, info = _read_ds(path)
    if ds is None:
        return info
    sdk = _sdk()
    rows = []
    try:
        for elem in list(ds)[: int(limit or 50)]:
            try:
                value = str(elem.value)
            except Exception:
                value = "<unprintable>"
            rows.append({"tag": str(elem.tag), "keyword": str(elem.keyword or ""),
                         "vr": str(getattr(elem, "VR", "")),
                         "value": value[:200]})
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "count": len(rows), "tags": rows}


def dicom_validate(path: str) -> dict[str, Any]:
    """Basic DICOM conformance checks (required UIDs + file meta)."""
    ds, info = _read_ds(path)
    if ds is None:
        return info
    issues: list[str] = []
    for required in ("SOPClassUID", "SOPInstanceUID", "StudyInstanceUID", "SeriesInstanceUID"):
        if not _get(ds, required):
            issues.append(f"missing {required}")
    meta = getattr(ds, "file_meta", None)
    if meta is None:
        issues.append("missing file_meta (not a Part 10 file?)")
    elif not getattr(meta, "TransferSyntaxUID", None):
        issues.append("missing file_meta.TransferSyntaxUID")
    return {"ok": True, "valid": not issues, "issues": issues,
            "modality": _get(ds, "Modality")}


def dicom_anonymize(path: str, output_path: str, overwrite: bool = False,
                    keep_study_uid: bool = False) -> dict[str, Any]:
    """Write a de-identified copy (removes PHI fields, new SOPInstanceUID)."""
    sdk = _sdk()
    if sdk is None:
        return {"ok": False, "error": "pydicom not installed"}
    ds, info = _read_ds(path)
    if ds is None:
        return info
    output_path = str(output_path or "").strip()
    if not output_path:
        return {"ok": False, "error": "output_path is required"}
    if os.path.exists(output_path) and not overwrite:
        return {"ok": False, "error": "output exists (pass overwrite=True to replace)"}
    try:
        uid = sdk.uid
        for tag in _PHI_TAGS:
            if tag in ds:
                try:
                    delattr(ds, tag)
                except Exception:
                    pass
        ds.SOPInstanceUID = uid.generate_uid()
        if not keep_study_uid:
            ds.StudyInstanceUID = uid.generate_uid()
            ds.SeriesInstanceUID = uid.generate_uid()
        ds.save_as(output_path, enforce_file_format=True)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
    return {"ok": True, "output": output_path, "removed_tags": len(_PHI_TAGS),
            "new_sop_instance_uid": str(ds.SOPInstanceUID)}


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def pydicom_get_info() -> dict[str, Any]:
    return {
        "name": "pydicom",
        "repo": _REPO,
        "license": _LICENSE,
        "package": "pydicom",
        "package_version": _package_version(),
        "available": is_pydicom_available(),
        "capabilities": [
            "is_pydicom_available",
            "dicom_read_metadata",
            "dicom_list_tags",
            "dicom_validate",
            "dicom_anonymize",
            "pydicom_memory_add",
            "pydicom_memory_search",
        ],
    }


__all__ = [
    "is_pydicom_available",
    "pydicom_get_info",
    "pydicom_memory_add",
    "pydicom_memory_search",
    "dicom_read_metadata",
    "dicom_list_tags",
    "dicom_validate",
    "dicom_anonymize",
]
