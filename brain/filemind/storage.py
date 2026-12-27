"""OKtIMAS FileMind Storage Module

Storage backend for file analysis data.
"""
from __future__ import annotations
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime
from .inventory import FileInfo, FileResult, FileType, PermissionState


class FileStore:
    """Storage backend for file analysis data."""
    
    def __init__(self, db_path: str = "filemind_store.db"):
        self.db_path = db_path
        self._conn = None
    
    def initialize(self):
        """Initialize the storage backend."""
        import sqlite3
        import os
        os.makedirs(os.path.dirname(self.db_path) or ".", exist_ok=True)
        self._conn = sqlite3.connect(self.db_path)
        c = self._conn.cursor()
        c.execute("""CREATE TABLE IF NOT EXISTS files (
            path TEXT PRIMARY KEY,
            name TEXT,
            size INTEGER,
            type TEXT,
            scope TEXT,
            created TEXT,
            modified TEXT,
            content TEXT,
            sensitivity TEXT
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            action TEXT,
            file_path TEXT,
            details TEXT
        )""")
        self._conn.commit()
    
    def store_file(self, file_info: FileInfo, content: str, content_type: str = "text") -> bool:
        """Store file information and content."""
        try:
            c = self._conn.cursor()
            c.execute("""INSERT OR REPLACE INTO files 
                (path, name, size, type, scope, created, modified, content, sensitivity)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (file_info.path, file_info.name, file_info.size,
                 file_info.type.value, file_info.scope,
                 datetime.now().isoformat(),
                 datetime.now().isoformat(),
                 content, file_info.sensitivity))
            self._conn.commit()
            return True
        except Exception as e:
            return False
    
    def read_file(self, path: str) -> Optional[Dict[str, Any]]:
        """Read file content from storage."""
        if self._conn is None:
            return None
        c = self._conn.cursor()
        c.execute("SELECT * FROM files WHERE path = ?", (path,))
        row = c.fetchone()
        # columns: path, name, size, type, scope, created, modified,
        #          content, sensitivity
        if row:
            return {
                "path": row[0],
                "name": row[1],
                "size": row[2],
                "type": row[3],
                "scope": row[4],
                "created": row[5],
                "modified": row[6],
                "content": row[7],
                "sensitivity": row[8]
            }
        return None
    
    def search_content(self, query: str, scope: Optional[str] = None) -> List[Dict[str, Any]]:
        """Search content across stored files."""
        results = []
        if self._conn is None:
            return results
        c = self._conn.cursor()
        c.execute("""SELECT path, name, size FROM files 
            WHERE content LIKE ? OR name LIKE ? OR scope LIKE ?""",
            (f"%{query}%", f"%{query}%", f"%{query}%"))
        for row in c.fetchall():
            results.append({
                "path": row[0],
                "name": row[1],
                "size": row[2]
            })
        return results
    
    def close(self):
        """Close the storage connection."""
        if self._conn:
            self._conn.close()
            self._conn = None


# ======================================================================
# MODULE-LEVEL CONVENIENCE (brain/filemind/__init__.py exports)
# ======================================================================

def read_file(path: str, db_path: str = "filemind_store.db") -> Optional[Dict[str, Any]]:
    """Read a stored file record (storage layer) — convenience wrapper."""
    store = FileStore(db_path)
    store.initialize()
    data = store.read_file(path)
    store.close()
    return data


def search_content(query: str, scope: Optional[str] = None,
                   db_path: str = "filemind_store.db") -> List[Dict[str, Any]]:
    """Search stored files — convenience wrapper."""
    store = FileStore(db_path)
    store.initialize()
    rows = store.search_content(query, scope=scope)
    store.close()
    return rows