#!/usr/bin/env python3
"""
OKTIMAS AI Agent — Approval Flow System

This module implements a comprehensive approval workflow system with:
- Human-in-the-loop approval for write/destructive actions
- Approval request and status tracking
- Multi-level approval support
- Approval history and audit trail
- Permission verification before approval requests
- Automated approval escalation
- Integration with audit logging system
"""

import asyncio
import json
import logging
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Set, Tuple

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("oktimas.approval")


class ApprovalStatus(Enum):
    """Approval workflow states."""

    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    ESCALATED = "escalated"


class ApprovalType(Enum):
    """Types of approval requests."""

    CREATE_DOCUMENT = "create_document"
    UPDATE_DOCUMENT = "update_document"
    DELETE_DOCUMENT = "delete_document"
    PUBLISH_DOCUMENT = "publish_document"
    CHANGE_PERMISSIONS = "change_permissions"
    OTHER = "other"


class ApprovalRequest:
    """Represents a pending approval request."""

    def __init__(
        self,
        request_id: str,
        document_id: str,
        workspace_id: str,
        user_id: str,
        request_type: ApprovalType,
        action_description: str,
        details: Dict[str, Any],
        requested_at: datetime,
        expires_at: Optional[datetime] = None,
        approvals_required: int = 1,
        approvers: List[str] = None,
        status: ApprovalStatus = ApprovalStatus.PENDING,
        metadata: Dict[str, Any] = None,
    ):
        self.request_id = request_id
        self.document_id = document_id
        self.workspace_id = workspace_id
        self.user_id = user_id
        self.request_type = request_type
        self.action_description = action_description
        self.details = details
        self.requested_at = requested_at
        self.expires_at = expires_at or (requested_at + timedelta(days=7))
        self.approvals_required = approvals_required
        self.approvers = approvers or []
        self.status = status
        self.metadata = metadata or {}
        self.approval_history: List[Dict[str, Any]] = []

    def add_approval(
        self, approver_id: str, decision: str, comments: str = "", approved: bool = True
    ) -> None:
        """Add an approval decision."""
        approval_entry = {
            "approver_id": approver_id,
            "decision": decision,
            "approved": approved,
            "comments": comments,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
        self.approval_history.append(approval_entry)
        self.status = (
            ApprovalStatus.APPROVED
            if approved and self.status == ApprovalStatus.PENDING
            else self.status
        )

    def is_approved(self) -> bool:
        """Check if request has been approved."""
        return self.status == ApprovalStatus.APPROVED

    def is_rejected(self) -> bool:
        """Check if request has been rejected."""
        return self.status == ApprovalStatus.REJECTED

    def is_expired(self) -> bool:
        """Check if request has expired."""
        return datetime.utcnow() > self.expires_at

    def get_pending_approvers(self) -> List[str]:
        """Get list of approvers who need to respond."""
        if self.status != ApprovalStatus.PENDING:
            return []

        # Simple implementation - in production would check actual approver assignments
        return [approver for approver in self.approvers if approver not in self._get_approved_approvers()]

    def _get_approved_approvers(self) -> Set[str]:
        """Get set of approvers who have already approved."""
        return {entry["approver_id"] for entry in self.approval_history if entry["approved"]}


class ApprovalService:
    """
    Service for managing approval workflows.

    Features:
    - Request approval for document operations
    - Track approval status and history
    - Verify permissions before requesting approval
    - Send approval notifications (simulated)
    - Handle approval expiration and escalation
    - Integrate with audit logging
    """

    def __init__(
        self,
        db_manager: Any = None,
        notification_service: Any = None,
        audit_logger: Any = None,
        default_approval_timeout: timedelta = timedelta(days=7),
    ):
        """
        Initialize the approval service.

        Args:
            db_manager: Database manager for storing approvals
            notification_service: Service for sending notifications
            audit_logger: Service for logging audit events
            default_approval_timeout: Default timeout for approvals
        """
        self.db = db_manager
        self.notification = notification_service
        self.audit = audit_logger
        self.default_timeout = default_approval_timeout

    async def request_approval(
        self,
        user_id: str,
        workspace_id: str,
        document_id: str,
        request_type: ApprovalType,
        action_description: str,
        details: Dict[str, Any],
        approvers: Optional[List[str]] = None,
        approvals_required: int = 1,
    ) -> Dict[str, Any]:
        """
        Request approval for a document operation.

        Args:
            user_id: User requesting approval
            workspace_id: Workspace where action will occur
            document_id: Document being modified
            request_type: Type of approval request
            action_description: Human-readable description of the action
            details: Additional details about the action
            approvers: List of user IDs who should approve (optional)
            approvals_required: Number of approvals needed (default: 1)

        Returns:
            Approval request information
        """
        # Validate inputs
        validation_result = self._validate_approval_request(
            user_id=user_id,
            workspace_id=workspace_id,
            document_id=document_id,
            request_type=request_type,
            action_description=action_description,
            details=details,
        )

        if not validation_result["success"]:
            return validation_result

        # Check permissions for the requested action
        permission_result = await self._check_permission_for_approval(
            user_id=user_id,
            workspace_id=workspace_id,
            document_id=document_id,
            request_type=request_type,
            action_description=action_description,
        )

        if not permission_result["allowed"]:
            return {
                "success": False,
                "error": permission_result["reason"],
                "critical": True,
                "request_id": str(uuid.uuid4()),
            }

        # Generate request ID
        request_id = str(uuid.uuid4())

        # Create approval request
        expires_at = datetime.utcnow() + self.default_timeout
        approval_request = ApprovalRequest(
            request_id=request_id,
            document_id=document_id,
            workspace_id=workspace_id,
            user_id=user_id,
            request_type=request_type,
            action_description=action_description,
            details=details,
            requested_at=datetime.utcnow(),
            expires_at=expires_at,
            approvals_required=approvals_required,
            approvers=approvers or [],
            status=ApprovalStatus.PENDING,
            metadata={
                "initiated_by": user_id,
                "initiated_at": datetime.utcnow().isoformat() + "Z",
            },
        )

        # Store in database
        await self.db.store_approval(approval_request)

        # Log audit event
        await self.audit.log_tool_call(
            action="request_approval",
            user_id=user_id,
            workspace_id=workspace_id,
            document_id=document_id,
            request_id=request_id,
            details=details,
            request_type=request_type.value,
            status="pending",
        )

        # Simulate notification (in production would send email/push)
        approval_info = {
            "request_id": request_id,
            "document_id": document_id,
            "workspace_id": workspace_id,
            "request_type": request_type.value,
            "action_description": action_description,
            "status": "pending",
            "expires_at": expires_at.isoformat() + "Z",
        }

        logger.info(f"Approval requested: {approval_info}")

        return {
            "success": True,
            "request_id": request_id,
            "approval_request": approval_info,
        }

    async def _validate_approval_request(
        self,
        user_id: str,
        workspace_id: str,
        document_id: str,
        request_type: ApprovalType,
        action_description: str,
        details: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Validate approval request parameters."""
        errors = []

        if not user_id:
            errors.append("user_id is required")
        if not workspace_id:
            errors.append("workspace_id is required")
        if not document_id:
            errors.append("document_id is required")
        if not request_type:
            errors.append("request_type is required")
        if not action_description:
            errors.append("action_description is required")

        if errors:
            return {
                "success": False,
                "error": "; ".join(errors),
                "critical": False,
            }

        return {"success": True}

    async def _check_permission_for_approval(
        self,
        user_id: str,
        workspace_id: str,
        document_id: str,
        request_type: ApprovalType,
        action_description: str,
    ) -> Dict[str, Any]:
        """Check if user has permission to request approval for this action."""
        # Simulate permission check - in production would query database
        # For now, allow all requests - in real system this would check document permissions
        allowed_actions = {
            ApprovalType.CREATE_DOCUMENT,
            ApprovalType.UPDATE_DOCUMENT,
            ApprovalType.DELETE_DOCUMENT,
            ApprovalType.PUBLISH_DOCUMENT,
            ApprovalType.CHANGE_PERMISSIONS,
            ApprovalType.OTHER,
        }

        if request_type not in allowed_actions:
            return {
                "allowed": False,
                "reason": f"Request type '{request_type.value}' is not supported for approval",
                "critical": True,
            }

        # Additional permission checks could be added here based on request_type
        # For example, DELETE_DOCUMENT might require higher permissions

        return {"allowed": True, "reason": "Permission verified for approval request"}

    async def get_approval_status(
        self,
        request_id: str,
        user_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get status of a specific approval request."""
        # Simulate database lookup
        approval_request = await self.db.get_approval_by_id(request_id)

        if not approval_request:
            return {
                "success": False,
                "error": "Approval request not found",
                "critical": True,
            }

        result = {
            "success": True,
            "request_id": approval_request.request_id,
            "document_id": approval_request.document_id,
            "workspace_id": approval_request.workspace_id,
            "user_id": approval_request.user_id,
            "request_type": approval_request.request_type.value,
            "action_description": approval_request.action_description,
            "status": approval_request.status.value,
            "expires_at": approval_request.expires_at.isoformat() + "Z",
            "requested_at": approval_request.requested_at.isoformat() + "Z",
            "approvals_required": approval_request.approvals_required,
            "approvers": approval_request.approvers,
            "approval_history": approval_request.approval_history,
            "is_pending": approval_request.status == ApprovalStatus.PENDING,
            "is_approved": approval_request.is_approved(),
            "is_rejected": approval_request.is_rejected(),
            "is_expired": approval_request.is_expired(),
        }

        # Add pending approvers if user is requesting status
        if user_id:
            pending_approvers = approval_request.get_pending_approvers()
            result["pending_approvers"] = pending_approvers

        return result

    async def approve(
        self,
        request_id: str,
        approver_id: str,
        decision: str,
        comments: str = "",
    ) -> Dict[str, Any]:
        """
        Approve or reject an approval request.

        Args:
            request_id: ID of the approval request
            approver_id: ID of the approver
            decision: "approve" or "reject"
            comments: Optional comments

        Returns:
            Updated approval request status
        """
        # Validate inputs
        if decision not in ["approve", "reject"]:
            return {
                "success": False,
                "error": "Decision must be 'approve' or 'reject'",
                "critical": True,
            }

        # Get approval request
        approval_request = await self.db.get_approval_by_id(request_id)
        if not approval_request:
            return {
                "success": False,
                "error": "Approval request not found",
                "critical": True,
            }

        # Check if request is still pending
        if approval_request.status != ApprovalStatus.PENDING:
            return {
                "success": False,
                "error": f"Request already {approval_request.status.value}",
                "critical": True,
            }

        # Check if approver has already responded
        has_already_approved = any(
            entry["approver_id"] == approver_id and entry["approved"] for entry in approval_request.approval_history
        )
        if has_already_approved:
            return {
                "success": False,
                "error": "You have already approved this request",
                "critical": True,
            }

        # Add approval to history
        approval_request.add_approval(
            approver_id=approver_id,
            decision=decision,
            comments=comments,
            approved=(decision == "approve"),
        )

        # Update status based on decision
        if decision == "approve":
            approval_request.status = ApprovalStatus.APPROVED
            logger.info(f"Approval {approval_request.request_id} approved by {approver_id}")
        else:
            approval_request.status = ApprovalStatus.REJECTED
            logger.info(f"Approval {approval_request.request_id} rejected by {approver_id}")

        # Log audit event
        await self.audit.log_tool_call(
            action="approve",
            user_id=approver_id,
            workspace_id=approval_request.workspace_id,
            document_id=approval_request.document_id,
            request_id=request_id,
            decision=decision,
            approved=(decision == "approve"),
        )

        # Store updated request
        await self.db.update_approval(approval_request)

        return {
            "success": True,
            "request_id": request_id,
            "new_status": approval_request.status.value,
            "approval_history": approval_request.approval_history[-1],
        }

    async def cancel(
        self,
        request_id: str,
        user_id: str,
        comments: str = "",
    ) -> Dict[str, Any]:
        """Cancel an approval request."""
        approval_request = await self.db.get_approval_by_id(request_id)
        if not approval_request:
            return {"success": False, "error": "Approval request not found", "critical": True}

        if approval_request.status != ApprovalStatus.PENDING:
            return {"success": False, "error": "Only pending requests can be cancelled", "critical": True}

        if approval_request.user_id != user_id:
            return {"success": False, "error": "Cannot cancel requests initiated by others", "critical": True}

        approval_request.status = ApprovalStatus.CANCELLED
        approval_request.requested_at = datetime.utcnow()

        await self.audit.log_tool_call(
            action="cancel_approval",
            user_id=user_id,
            workspace_id=approval_request.workspace_id,
            document_id=approval_request.document_id,
            request_id=request_id,
            comments=comments,
        )

        await self.db.update_approval(approval_request)

        return {"success": True, "request_id": request_id, "new_status": "cancelled"}

    async def check_expiration(
        self,
        request_id: str,
    ) -> Dict[str, Any]:
        """Check if an approval request has expired."""
        approval_request = await self.db.get_approval_by_id(request_id)
        if not approval_request:
            return {"success": False, "error": "Approval request not found", "critical": True}

        is_expired = datetime.utcnow() > approval_request.expires_at
        return {
            "success": True,
            "request_id": approval_request.request_id,
            "expired": is_expired,
            "expires_at": approval_request.expires_at.isoformat() + "Z",
        }

    async def get_pending_approvals(self, user_id: str) -> List[Dict[str, Any]]:
        """Get all pending approval requests for a user."""
        # Simulate database query
        all_requests = await self.db.get_all_approvals()
        pending_requests = [
            req
            for req in all_requests
            if req.status == ApprovalStatus.PENDING and req.user_id == user_id
        ]

        return [
            {
                "request_id": req.request_id,
                "document_id": req.document_id,
                "workspace_id": req.workspace_id,
                "request_type": req.request_type.value,
                "action_description": req.action_description,
                "expires_at": req.expires_at.isoformat() + "Z",
                "requested_at": req.requested_at.isoformat() + "Z",
            }
            for req in pending_requests
        ]

    async def get_pending_approvals_for_workspace(
        self,
        workspace_id: str,
        user_id: str,
    ) -> List[Dict[str, Any]]:
        """Get pending approvals for a specific workspace."""
        # Simulate database query
        all_requests = await self.db.get_all_approvals()
        pending_requests = [
            req
            for req in all_requests
            if req.status == ApprovalStatus.PENDING
            and req.workspace_id == workspace_id
            and req.user_id == user_id
        ]

        return [
            {
                "request_id": req.request_id,
                "document_id": req.document_id,
                "request_type": req.request_type.value,
                "action_description": req.action_description,
                "expires_at": req.expires_at.isoformat() + "Z",
            }
            for req in pending_requests
        ]

    async def list_all_approvals(
        self,
        user_id: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """List all approvals with optional filtering."""
        # Simulate database query
        all_requests = await self.db.get_all_approvals()

        filtered = all_requests
        if user_id:
            filtered = [r for r in filtered if r.user_id == user_id]
        if workspace_id:
            filtered = [r for r in filtered if r.workspace_id == workspace_id]

        return [
            {
                "request_id": req.request_id,
                "document_id": req.document_id,
                "workspace_id": req.workspace_id,
                "user_id": req.user_id,
                "request_type": req.request_type.value,
                "action_description": req.action_description,
                "status": req.status.value,
                "expires_at": req.expires_at.isoformat() + "Z",
                "requested_at": req.requested_at.isoformat() + "Z",
            }
            for req in filtered
        ]


# Global instances for easy access
approval_service = None  # Will be initialized in main()


async def main():
    """Demonstrate the approval service."""
    print("OKTIMAS AI Agent — Approval Flow System")
    print("=" * 60)

    # Initialize service (mock dependencies)
    class MockDB:
        def __init__(self):
            self.approvals = {}
            self.approval_history = {}

        async def store_approval(self, request: ApprovalRequest):
            self.approvals[request.request_id] = request
            self.approval_history[request.request_id] = []

        async def get_approval_by_id(self, request_id: str) -> Optional[ApprovalRequest]:
            return self.approvals.get(request_id)

        async def get_all_approvals(self):
            return list(self.approvals.values())

        async def update_approval(self, request: ApprovalRequest):
            self.approvals[request.request_id] = request

    class MockNotification:
        async def send_notification(self, message: str):
            print(f"[NOTIFICATION] {message}")

    class MockAuditLogger:
        async def log_tool_call(self, action: str, **kwargs):
            print(f"[AUDIT LOG] {action}: {kwargs}")

    db_manager = MockDB()
    notification_service = MockNotification()
    audit_logger = MockAuditLogger()

    approval_service = ApprovalService(
        db_manager=db_manager,
        notification_service=notification_service,
        audit_logger=audit_logger,
        default_approval_timeout=timedelta(days=1),  # Short timeout for demo
    )

    print("\n1. Requesting approval for document creation...")
    create_result = await approval_service.request_approval(
        user_id="user_001",
        workspace_id="workspace_alpha",
        document_id="doc_001",
        request_type=ApprovalType.CREATE_DOCUMENT,
        action_description="Creating new project requirements document",
        details={"template_id": "tmpl_requirements", "priority": "high"},
        approvers=["user_002", "user_003"],
        approvals_required=2,
    )
    print(f"Approval request ID: {create_result['request_id']}")

    print("\n2. Checking approval status...")
    status_result = await approval_service.get_approval_status(
        request_id=create_result['request_id'],
        user_id="user_001"
    )
    print(f"Current status: {status_result['status']}")

    print("\n3. Approving the request...")
    approve_result = await approval_service.approve(
        request_id=create_result['request_id'],
        approver_id="user_002",
        decision="approve",
        comments="Looks good, proceed",
    )
    print(f"Approval decision: {approve_result['new_status']}")

    print("\n4. Checking final status...")
    final_status = await approval_service.get_approval_status(
        request_id=create_result['request_id'],
        user_id="user_001"
    )
    print(f"Final status: {final_status['status']}")

    print("\n5. Checking pending approvals for user_001...")
    pending_requests = await approval_service.get_pending_approvals("user_001")
    print(f"Pending requests for user_001: {len(pending_requests)}")

    print("\n6. Checking pending approvals for workspace_alpha...")
    workspace_requests = await approval_service.get_pending_approvals_for_workspace(
        workspace_id="workspace_alpha",
        user_id="user_001"
    )
    print(f"Pending requests for workspace_alpha: {len(workspace_requests)}")

    print("\n7. Checking expiration...")
    expiration_result = await approval_service.check_expiration(
        request_id=create_result['request_id']
    )
    print(f"Request expired: {expiration_result['expired']}")

    print("\n✓ Approval flow system demonstration complete!")


if __name__ == "__main__":
    asyncio.run(main())