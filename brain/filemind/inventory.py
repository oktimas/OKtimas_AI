"""
OKtIMAS FileMind — Professional File Understanding Agent

A production-grade file analysis system that reads, summarizes, and answers questions
from documents, spreadsheets, and code files with proper permission handling, safety
checks, and evidence-backed results.

CORE PRINCIPLES:
- User permission first: Only access files explicitly shared/approved
- Never modify originals: Work on copies, return results
- Evidence-backed: Every claim backed by file content
- Proper formatting: Language, script, and technical terms preserved
- Complete evidence: Sources cited for all claims
"""

from typing import Optional, List, Dict, Any, Union
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import json
import os
import copy

# ─── ENUMS & DATACLASSES ──────────────────────────────────────────────
class FileType(Enum):
    """File type classification."""
    TEXT = "text"
    DOCUMENT = "document"  # .docx, .odt
    SPREADSHEET = "spreadsheet"  # .xlsx, .csv
    CODE = "code"  # .py, .js, etc.
    UNKNOWN = "unknown"

class PermissionState(Enum):
    """Permission state for file operations."""
    GRANTED = "granted"
    PENDING = "pending"
    DENIED = "denied"
    UNKNOWN = "unknown"

class MemoryType(Enum):
    """Type of memory record (FileMind knowledge base)."""
    TEXT = "text"
    STRUCTURED = "structured"
    EVENT = "event"

@dataclass
class FileInfo:
    """Metadata for a file."""
    path: str
    name: str
    size: int
    type: FileType
    created: Optional[datetime] = None
    modified: Optional[datetime] = None
    permissions: PermissionState = PermissionState.UNKNOWN
    scope: str = "global"
    sensitivity: str = "unknown"

@dataclass
class FileResult:
    """Result of file operations."""
    success: bool
    content: Optional[str] = None
    error: Optional[str] = None
    path: Optional[str] = None
    file_info: Optional[FileInfo] = None

@dataclass
class MemoryRecord:
    """Knowledge-base record (FileMind memory layer)."""
    id: str
    content: str
    type: MemoryType = MemoryType.TEXT
    scope: str = "global"
    created: Optional[datetime] = None
    meta: Dict[str, Any] = field(default_factory=dict)

# ======================================================================
# FILE REGISTRY & INVENTORY
# ======================================================================

class FileInventory:
    """Manages file inventory and discovery."""
    
    def __init__(self, allowed_dirs: List[str] = None):
        self.allowed_dirs = allowed_dirs or ["."]
        self.file_cache: Dict[str, FileInfo] = {}
        
    def scan_directory(self, path: str = "") -> Dict[str, FileInfo]:
        """Scan directory for supported files — restricted dirs skip,
        har file per-file try/except (ek broken file scan nahi totti)."""
        results: Dict[str, FileInfo] = {}
        base_path = path or "."
        restricted = ("__pycache__", ".git", "secrets")
        for dirpath, dirnames, files in os.walk(base_path):
            if any(token in dirpath for token in restricted):
                continue
            for file in files:
                filepath = os.path.join(dirpath, file)
                try:
                    stat = os.stat(filepath)
                except (OSError, PermissionError):
                    continue
                file_info = FileInfo(
                    path=filepath,
                    name=file,
                    size=stat.st_size,
                    type=self._classify_file(filepath),
                    created=datetime.fromtimestamp(stat.st_ctime),
                    modified=datetime.fromtimestamp(stat.st_mtime),
                    permissions=(
                        PermissionState.GRANTED
                        if os.access(filepath, os.R_OK)
                        else PermissionState.DENIED),
                )
                results[filepath] = file_info
                self.file_cache[filepath] = file_info
        return results
    
    def _classify_file(self, path: str) -> FileType:
        """Classify file by extension."""
        ext = os.path.splitext(path)[1].lower()
        ext_map = {
            '.py': FileType.CODE,
            '.pyx': FileType.CODE,
            '.pyi': FileType.CODE,
            '.ipynb': FileType.CODE,
            '.pdf': FileType.DOCUMENT,
            '.docx': FileType.DOCUMENT,
            '.txt': FileType.TEXT,
            '.csv': FileType.SPREADSHEET,
            '.xlsx': FileType.SPREADSHEET,
            '.jpg': FileType.TEXT,
            '.png': FileType.TEXT,
        }
        return ext_map.get(ext, FileType.UNKNOWN)
