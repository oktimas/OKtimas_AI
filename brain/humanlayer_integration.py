"""HumanLayer integration for OKTIMAS.

Human-in-the-loop approval workflows for AI agents.
HumanLayer (https://github.com/humanlayer/humanlayer) provides approval gates,
interrupt/resume flows, and human oversight for autonomous agents.

License: Apache-2.0 (compatible with OKTIMAS)
Original: https://github.com/humanlayer/humanlayer
"""
from __future__ import annotations

import logging
import os
import time
import uuid
from typing import Any, Dict, List, Optional

_logger = logging.getLogger("oktimas.humanlayer")

# The HumanLayer SDK is imported on FIRST USE, never at boot: pulling it in costs
# ~12s of the agent's startup (measured with -X importtime).  `_HUMANLAYER_AVAILABLE`
# stays None until something actually needs the SDK.
_HUMANLAYER_AVAILABLE: Optional[bool] = None
_HUMANLAYER_IMPORT_ERROR = ""


def _humanlayer_sdk() -> bool:
    """Probe (once) whether the HumanLayer SDK can be imported."""
    global _HUMANLAYER_AVAILABLE, _HUMANLAYER_IMPORT_ERROR
    if _HUMANLAYER_AVAILABLE is None:
        try:
            import humanlayer  # type: ignore  # noqa: F401
            _HUMANLAYER_AVAILABLE = True
        except Exception as exc:  # noqa: BLE001
            _HUMANLAYER_AVAILABLE = False
            _HUMANLAYER_IMPORT_ERROR = "%s: %s" % (type(exc).__name__, exc)
    return bool(_HUMANLAYER_AVAILABLE)

# Local approval store (used when humanlayer SDK is not installed)
_APPROVALS_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "data", "humanlayer_approvals.json"
)


def _approval_store_file() -> str:
    return os.environ.get("OKTIMAS_HUMANLAYER_APPROVALS_FILE", _APPROVALS_FILE)


def request_approval(
    agent_id: str,
    action: str,
    context: Optional[dict] = None,
    timeout_seconds: int = 300,
) -> dict:
    """Request human approval for an agent action.

    Creates an approval request that must be approved or rejected before
    the action can proceed. Integrates with OKTIMAS Trust & Control Core.

    Args:
        agent_id: ID of the requesting agent.
        action: Description of the action needing approval.
        context: Optional context dict.
        timeout_seconds: Approval timeout in seconds.

    Returns:
        Dict with status ("pending", "approved", "rejected", "timeout") and
        approval_id for tracking.
    """
    approval_id = str(uuid.uuid4())
    request = {
        "approval_id": approval_id,
        "agent_id": agent_id,
        "action": action,
        "context": context or {},
        "status": "pending",
        "created_at": time.time(),
        "timeout_seconds": timeout_seconds,
    }

    if _humanlayer_sdk():
        try:
            import humanlayer as hl  # type: ignore
            hl.request_approval(
                approval_id=approval_id,
                agent_id=agent_id,
                action=action,
                context=context or {},
                timeout_seconds=timeout_seconds,
            )
        except Exception as exc:
            _logger.error(f"HumanLayer SDK approval failed: {exc}")

    _save_approval(request)
    _logger.info(f"Approval requested: {approval_id} for agent {agent_id}: {action}")

    return {
        "status": "pending",
        "approval_id": approval_id,
        "agent_id": agent_id,
        "action": action,
        "message": "Approval requested — awaiting human decision",
    }


def is_humanlayer_available() -> bool:
    """Check if humanlayer SDK is importable."""
    return _humanlayer_sdk()


def humanlayer_get_info() -> dict:
    """Return HumanLayer integration info for discovery/registry."""
    return {
        "name": "HumanLayer",
        "repo": "https://github.com/humanlayer/humanlayer",
        "license": "Apache-2.0",
        "available": _humanlayer_sdk(),
        "capabilities": [
            "is_humanlayer_available",
            "request_approval",
            "check_approval",
            "approve",
            "reject",
            "list_pending",
            "humanlayer_memory_add",
            "humanlayer_memory_search",
        ],
    }


def check_approval(approval_id: str) -> dict:
    """Check the status of an approval request.

    Args:
        approval_id: The approval ID returned by request_approval().

    Returns:
        Dict with current status and details.
    """
    approval = _load_approval(approval_id)
    if not approval:
        return {"status": "not_found", "approval_id": approval_id}

    if approval["status"] == "pending":
        elapsed = time.time() - approval["created_at"]
        if elapsed > approval.get("timeout_seconds", 300):
            approval["status"] = "timeout"
            _save_approval(approval)

    return {
        "status": approval["status"],
        "approval_id": approval_id,
        "agent_id": approval.get("agent_id"),
        "action": approval.get("action"),
        "decision_at": approval.get("decision_at"),
        "decided_by": approval.get("decided_by"),
    }


def approve(approval_id: str, decided_by: str = "human") -> dict:
    """Approve a pending approval request.

    Args:
        approval_id: The approval ID.
        decided_by: Who made the decision.

    Returns:
        Dict with updated status.
    """
    approval = _load_approval(approval_id)
    if not approval:
        return {"status": "not_found", "approval_id": approval_id}

    if approval["status"] != "pending":
        return {
            "status": approval["status"],
            "approval_id": approval_id,
            "message": f"Already {approval['status']}",
        }

    approval["status"] = "approved"
    approval["decided_by"] = decided_by
    approval["decision_at"] = time.time()
    _save_approval(approval)

    _logger.info(f"Approval {approval_id} approved by {decided_by}")
    return {
        "status": "approved",
        "approval_id": approval_id,
        "decided_by": decided_by,
    }


def reject(approval_id: str, decided_by: str = "human", reason: str = "") -> dict:
    """Reject a pending approval request.

    Args:
        approval_id: The approval ID.
        decided_by: Who made the decision.
        reason: Optional reason for rejection.

    Returns:
        Dict with updated status.
    """
    approval = _load_approval(approval_id)
    if not approval:
        return {"status": "not_found", "approval_id": approval_id}

    if approval["status"] != "pending":
        return {
            "status": approval["status"],
            "approval_id": approval_id,
            "message": f"Already {approval['status']}",
        }

    approval["status"] = "rejected"
    approval["decided_by"] = decided_by
    approval["decision_at"] = time.time()
    approval["rejection_reason"] = reason
    _save_approval(approval)

    _logger.info(f"Approval {approval_id} rejected by {decided_by}: {reason}")
    return {
        "status": "rejected",
        "approval_id": approval_id,
        "decided_by": decided_by,
        "reason": reason,
    }


def list_pending(agent_id: Optional[str] = None) -> List[dict]:
    """List pending approval requests.

    Args:
        agent_id: Optional filter by agent ID.

    Returns:
        List of pending approval dicts.
    """
    approvals = _load_all_approvals()
    pending = [
        a for a in approvals
        if a["status"] == "pending"
        and (agent_id is None or a.get("agent_id") == agent_id)
    ]
    return pending


def humanlayer_memory_add(text: str, namespace: str = "humanlayer") -> str:
    """Add memory using HumanLayer format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def humanlayer_memory_search(
    query: str, namespace: str = "humanlayer", k: int = 3
) -> list:
    """Search memory using HumanLayer query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def _save_approval(approval: dict) -> None:
    """Persist an approval request to local JSON store."""
    approvals_file = _approval_store_file()
    try:
        os.makedirs(os.path.dirname(os.path.abspath(approvals_file)), exist_ok=True)
        approvals = _load_all_approvals()
        existing_idx = None
        for i, a in enumerate(approvals):
            if a.get("approval_id") == approval.get("approval_id"):
                existing_idx = i
                break
        if existing_idx is not None:
            approvals[existing_idx] = approval
        else:
            approvals.append(approval)
        import json as _json
        tmp = approvals_file + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            _json.dump(approvals, fh, indent=1, ensure_ascii=False)
        os.replace(tmp, approvals_file)
    except Exception as exc:
        _logger.error(f"Failed to save approval: {exc}")
        raise RuntimeError("Could not persist HumanLayer approval state") from exc


def _load_approval(approval_id: str) -> Optional[dict]:
    """Load a single approval by ID."""
    for a in _load_all_approvals():
        if a.get("approval_id") == approval_id:
            return a
    return None


def _load_all_approvals() -> List[dict]:
    """Load all approvals from local JSON store."""
    import json as _json
    try:
        approvals_file = _approval_store_file()
        if not os.path.isfile(approvals_file):
            return []
        with open(approvals_file, encoding="utf-8") as fh:
            data = _json.load(fh)
        if isinstance(data, list):
            return data
        return []
    except Exception:
        return []


__all__ = [
    "is_humanlayer_available",
    "humanlayer_get_info",
    "request_approval",
    "check_approval",
    "approve",
    "reject",
    "list_pending",
    "humanlayer_memory_add",
    "humanlayer_memory_search",
]

# Log integration status (never probes the SDK here — boot must stay fast)
if _HUMANLAYER_AVAILABLE is False:
    _logger.debug("HumanLayer SDK not available - using local approval store")
elif _HUMANLAYER_AVAILABLE is True:
    _logger.debug("HumanLayer SDK already imported")
else:
    _logger.debug("HumanLayer SDK deferred until first use")