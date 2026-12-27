"""OKtIMAS Permission Memory

Manages user consent and permission preferences with full control and privacy."""
from enum import Enum
from dataclasses import dataclass
from typing import Dict, Optional, Any
from datetime import datetime, timedelta


class PermissionState(Enum):
    """States of permission."""
    PENDING = "pending"       # Awaiting user approval
    GRANTED = "granted"      # User has approved
    DENIED = "denied"        # User denied
    EXPIRED = "expired"      # Permission expired


@dataclass
class PermissionRecord:
    """A recorded permission preference."""
    id: str
    action_type: str  # e.g., "file_delete", "file_create", "web_navigate"
    target: str  # The target of the action
    duration: str = "one_time"  # "one_time", "session", "permanent"
    granted: bool = False
    granted_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    granted_by: str = "user"  # "user" or "system"
    description: str = ""
    reversible: bool = True
    
    def is_expired(self) -> bool:
        """Check if permission has expired."""
        if self.expires_at is None:
            return False
        return __import__('datetime').datetime.now() > self.expires_at
    
    def is_expired_at(self, check_time: datetime) -> bool:
        """Check if permission expired at specific time."""
        return self.expires_at is not None and check_time > self.expires_at


class PermissionMemory:
    """Manages user permission memories with full control."""
    
    def __init__(self):
        self._permissions: Dict[str, PermissionRecord] = {}
        self._history: list = []
    
    def record_permission(self, record: PermissionRecord) -> str:
        """Record a new permission."""
        self._permissions[record.id] = record
        self._history.append({
            "action": "grant_permission",
            "timestamp": __import__('datetime').datetime.now(),
            "permission_id": record.id
        })
        return record.id
    
    def get_permission(self, action_type: str, target: str) -> Optional[PermissionRecord]:
        """Get permission for specific action and target."""
        key = f"{action_type}:{target}"
        return self._permissions.get(key)
    
    def update_permission(self, permission_id: str, granted: bool,
                         granted_at: __import__('datetime').datetime = None) -> bool:
        """Update permission status."""
        if permission_id in self._permissions:
            self._permissions[action_type].granted = granted
            self._permissions[action_type].granted_at = granted_at or __import__('datetime').datetime.now()
            return True
        return False
    
    def revoke_permission(self, action_type: str, target: str) -> bool:
        """Revoke a permission."""
        key = f"{action_type}:{target}"
        if key in self._permissions:
            self._permissions[key].granted = False
            return True
        return False
    
    def get_all_permissions(self) -> dict:
        """Get all recorded permissions."""
        return self._permissions
    
    def clear_history(self) -> None:
        """Clear the permission history."""
        self._history.clear()