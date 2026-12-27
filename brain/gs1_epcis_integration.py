"""GS1 EPCIS 2.0 integration for OKTIMAS — rows #375/#376.

Facts (GS1 EPCIS 2.0 public JSON schema, verified 2026-12-19):
* Event ``type``: ObjectEvent, AggregationEvent, TransactionEvent,
  TransformationEvent, AssociationEvent.
* Common event fields: ``eventTime``, ``recordTime``, ``eventID`` (URI),
  ``action`` in {OBSERVE, ADD, DELETE}, plus ``type``.
* Document: ``type`` = "EPCISDocument", ``schemaVersion`` (e.g. "2.0"),
  ``creationDate``, ``epcisBody.eventList`` (or queryResults).
* ``epcList`` / ``quantityList`` for ObjectEvent/TransactionEvent;
  ``parentID`` + ``childEPCs``/``childQuantityList`` for AggregationEvent/
  AssociationEvent; ``inputEPCList``/``inputQuantityList`` +
  ``outputEPCList``/``outputQuantityList`` for TransformationEvent.

GS1 repo note: ``gs1/epcis`` and ``gs1/EPCIS`` par licence NOASSERTION hai —
is liye koi file copy nahi ki; schema facts se clean-room validator/builder
banaya. Identifiers ke liye MIT ``epcpy`` package (PyPI) use hota hai.

Safety
------
* Import never blocked; epcpy missing => identifier helpers clean no-op,
  event validator still works (pure Python).
* No network at import; no network in tests.
* No writes/publishing — pure validation + event construction helpers.
"""

from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone
from typing import Any, Mapping

_logger = logging.getLogger("oktimas.epcis")

_REPO_URL = "https://github.com/gs1/EPCIS"
_LICENSE = "EPCIS 2.0 public schema (GS1 repo NOASSERTION: facts only, no code copied); epcpy: MIT"
_EVENT_TYPES = ("ObjectEvent", "AggregationEvent", "TransactionEvent",
                "TransformationEvent", "AssociationEvent")
_ACTIONS = ("OBSERVE", "ADD", "DELETE")
_ACTION_REQUIRED = ("ObjectEvent", "AggregationEvent", "TransactionEvent",
                    "AssociationEvent")


# --------------------------------------------------------------------------- #
# availability
# --------------------------------------------------------------------------- #
def _epcpy() -> Any | None:
    try:
        import epcpy  # type: ignore
        return epcpy
    except Exception:  # pragma: no cover
        return None


def is_epcpy_available() -> bool:
    return _epcpy() is not None


def is_gs1_epcis_available() -> bool:
    """EPCIS 2.0 validator/builder pure-Python hai — hamesha available."""
    return True


def _package_version() -> str | None:
    try:
        import importlib.metadata as md
        return md.version("epcpy")
    except Exception:
        return None


# --------------------------------------------------------------------------- #
# GS1 identifiers (epcpy, MIT)
# --------------------------------------------------------------------------- #
def gs1_parse_epc(epc_uri: str) -> dict[str, Any]:
    """Parse a GS1 EPC pure identity URI -> GS1 key (epcpy)."""
    epc_uri = str(epc_uri or "").strip()
    if not epc_uri:
        return {"ok": False, "error": "epc_uri is required"}
    lib = _epcpy()
    if lib is None:
        return {"ok": False, "error": "epcpy not installed: pip install epcpy==0.1.8"}
    try:
        key = lib.get_gs1_key(epc_uri)
        return {"ok": True, "epc_uri": epc_uri, "gs1_key": key}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def gs1_epc_scheme(epc_uri: str) -> dict[str, Any]:
    """EPC scheme name (e.g. SGTIN) for a pure identity URI."""
    epc_uri = str(epc_uri or "").strip()
    if not epc_uri:
        return {"ok": False, "error": "epc_uri is required"}
    lib = _epcpy()
    if lib is None:
        return {"ok": False, "error": "epcpy not installed: pip install epcpy==0.1.8"}
    try:
        scheme = lib.epc_pure_identity_to_scheme(epc_uri)
        return {"ok": True, "epc_uri": epc_uri,
                "scheme": getattr(scheme, "name", str(scheme))}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


# --------------------------------------------------------------------------- #
# EPCIS 2.0 validation (structural, clean-room)
# --------------------------------------------------------------------------- #
def _iso_ok(text: Any) -> bool:
    if not isinstance(text, str) or not text.strip():
        return False
    try:
        datetime.fromisoformat(text.replace("Z", "+00:00"))
        return True
    except Exception:
        return False


def epcis2_validate_event(event: Any) -> dict[str, Any]:
    """Structural validation of one EPCIS 2.0 JSON event (offline)."""
    errors: list[str] = []
    if not isinstance(event, Mapping):
        return {"ok": True, "valid": False, "errors": ["event must be an object"]}
    etype = event.get("type")
    if etype is None:
        # Allow type inference from distinctive fields (common in real docs)
        if "parentID" in event and "childEPCs" in event and "bizTransactionList" not in event:
            etype = "AggregationEvent"
        elif "inputEPCList" in event or "outputEPCList" in event:
            etype = "TransformationEvent"
        elif "bizTransactionList" in event:
            etype = "TransactionEvent"
        elif "epcList" in event or "quantityList" in event:
            etype = "ObjectEvent"
        else:
            errors.append("missing 'type' (cannot infer event type)")
    elif etype not in _EVENT_TYPES:
        errors.append(f"unknown event type {etype!r}")

    if not _iso_ok(event.get("eventTime")):
        errors.append("eventTime must be ISO-8601 date-time")
    if "recordTime" in event and event.get("recordTime") not in (None, "") and not _iso_ok(event.get("recordTime")):
        errors.append("recordTime must be ISO-8601 date-time")
    event_id = event.get("eventID")
    if event_id is not None and not isinstance(event_id, str):
        errors.append("eventID must be a string URI")

    if etype in _ACTION_REQUIRED:
        action = event.get("action")
        if action not in _ACTIONS:
            errors.append(f"action must be one of {list(_ACTIONS)}")

    if etype == "AggregationEvent":
        if event.get("parentID") in (None, ""):
            errors.append("AggregationEvent requires parentID")
        if not any(k in event for k in ("childEPCs", "childQuantityList")):
            errors.append("AggregationEvent requires childEPCs or childQuantityList")

    if etype == "TransformationEvent":
        if not any(k in event for k in ("inputEPCList", "inputQuantityList",
                                        "outputEPCList", "outputQuantityList")):
            errors.append("TransformationEvent requires input/output EPCs or quantity lists")

    for list_key in ("epcList", "childEPCs", "inputEPCList", "outputEPCList"):
        if list_key in event and not isinstance(event.get(list_key), list):
            errors.append(f"{list_key} must be a list")

    return {"ok": True, "valid": not errors, "errors": errors,
            "event_type": etype if etype in _EVENT_TYPES else None}


def epcis2_validate_document(doc: Any) -> dict[str, Any]:
    """Structural validation of an EPCIS 2.0 document."""
    errors: list[str] = []
    if not isinstance(doc, Mapping):
        return {"ok": True, "valid": False, "errors": ["document must be an object"]}
    if doc.get("type") not in (None, "EPCISDocument"):
        errors.append("type should be 'EPCISDocument'")
    if not atype_str(doc.get("schemaVersion")):
        errors.append("schemaVersion should be a string (e.g. '2.0')")
    if doc.get("creationDate") not in (None, "") and not _iso_ok(doc.get("creationDate")):
        errors.append("creationDate must be ISO-8601 date-time")
    body = doc.get("epcisBody")
    if not isinstance(body, Mapping):
        errors.append("epcisBody must be an object")
        return {"ok": True, "valid": False, "errors": errors}
    events = body.get("eventList")
    event_errors: list[dict[str, Any]] = []
    if events is not None:
        if not isinstance(events, list):
            errors.append("epcisBody.eventList must be a list")
        else:
            for index, event in enumerate(events):
                checked = epcis2_validate_event(event)
                if not checked.get("valid"):
                    event_errors.append({"index": index, "errors": checked.get("errors")})
    if not events and "queryResults" not in body:
        errors.append("epcisBody requires eventList (or queryResults)")
    return {"ok": True, "valid": not errors and not event_errors,
            "errors": errors, "event_errors": event_errors,
            "event_count": len(events) if isinstance(events, list) else 0}


def atype_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


# --------------------------------------------------------------------------- #
# EPCIS 2.0 event builder (pure)
# --------------------------------------------------------------------------- #
def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def epcis2_build_event(event_type: str = "ObjectEvent", action: str = "OBSERVE",
                       epc_list: list[str] | None = None,
                       biz_step: str = "", disposition: str = "",
                       read_point: str = "", biz_location: str = "",
                       event_time: str = "", record_time: str = "",
                       event_id: str = "", **extra: Any) -> dict[str, Any]:
    """Build an EPCIS 2.0 JSON event with required common fields."""
    etype = str(event_type or "ObjectEvent")
    if etype not in _EVENT_TYPES:
        return {"ok": False, "error": f"unknown event_type {etype!r}; valid: {list(_EVENT_TYPES)}"}
    if etype in _ACTION_REQUIRED and action not in _ACTIONS:
        return {"ok": False, "error": f"action must be one of {list(_ACTIONS)}"}
    now = _now_iso()
    event: dict[str, Any] = {
        "type": etype,
        "eventTime": str(event_time or now),
        "recordTime": str(record_time or now),
        "eventID": str(event_id or ("urn:uuid:" + str(uuid.uuid4()))),
    }
    if etype in _ACTION_REQUIRED:
        event["action"] = action
    if etype in ("ObjectEvent", "TransactionEvent", "AssociationEvent", "AggregationEvent"):
        epcs = [str(e) for e in (epc_list or [])]
        if etype == "AggregationEvent":
            pass  # parentID/childEPCs caller-supplied via extra
        else:
            event["epcList"] = epcs
    if etype == "TransformationEvent":
        event["inputEPCList"] = [str(e) for e in (epc_list or [])]
        event.setdefault("outputEPCList", [])
    if biz_step:
        event["bizStep"] = str(biz_step)
    if disposition:
        event["disposition"] = str(disposition)
    if read_point:
        event["readPoint"] = {"id": str(read_point)}
    if biz_location:
        event["bizLocation"] = {"id": str(biz_location)}
    for key, value in extra.items():
        if value is not None:
            event[key] = value
    return {"ok": True, "event": event}


def epcis2_build_document(events: list[Mapping[str, Any]],
                          schema_version: str = "2.0",
                          creation_date: str = "") -> dict[str, Any]:
    if not isinstance(events, list):
        return {"ok": False, "error": "events must be a list"}
    return {"ok": True, "document": {
        "@context": ["https://ref.gs1.org/standards/epcis/2.0.0/epcis-context.jsonld"],
        "type": "EPCISDocument",
        "schemaVersion": str(schema_version or "2.0"),
        "creationDate": str(creation_date or _now_iso()),
        "epcisBody": {"eventList": [dict(e) for e in events]},
    }}


# --------------------------------------------------------------------------- #
# info
# --------------------------------------------------------------------------- #
def gs1_epcis_get_info() -> dict[str, Any]:
    return {
        "name": "GS1 EPCIS 2.0",
        "repo": _REPO_URL,
        "license": _LICENSE,
        "available": is_gs1_epcis_available(),
        "epcpy_available": is_epcpy_available(),
        "epcpy_version": _package_version(),
        "event_types": list(_EVENT_TYPES),
        "actions": list(_ACTIONS),
        "capabilities": [
            "is_gs1_epcis_available",
            "is_epcpy_available",
            "gs1_parse_epc",
            "gs1_epc_scheme",
            "epcis2_validate_event",
            "epcis2_validate_document",
            "epcis2_build_event",
            "epcis2_build_document",
        ],
    }


__all__ = [
    "is_gs1_epcis_available",
    "is_epcpy_available",
    "gs1_parse_epc",
    "gs1_epc_scheme",
    "epcis2_validate_event",
    "epcis2_validate_document",
    "epcis2_build_event",
    "epcis2_build_document",
    "gs1_epcis_get_info",
]
