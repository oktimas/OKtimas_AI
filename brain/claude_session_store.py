"""Opt-in SQLite mirror for Claude Agent SDK session transcripts."""
import asyncio
from contextlib import closing
import json
import sqlite3
import threading
import time
from pathlib import Path


class SQLiteSessionStore:
    """Persist SDK transcript batches in a local SQLite database."""

    def __init__(self, database_path):
        self.database_path = Path(database_path).resolve()
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._run(self._initialize)

    def _run(self, operation, *args):
        with self._lock:
            return operation(*args)

    def _connect(self):
        return sqlite3.connect(str(self.database_path), timeout=5)

    def _initialize(self):
        with closing(self._connect()) as connection:
            with connection:
                connection.execute(
                    """
                    CREATE TABLE IF NOT EXISTS transcript_entries (
                        position INTEGER PRIMARY KEY AUTOINCREMENT,
                        project_key TEXT NOT NULL,
                        session_id TEXT NOT NULL,
                        subpath TEXT NOT NULL DEFAULT '',
                        entry_uuid TEXT,
                        entry_json TEXT NOT NULL,
                        created_at INTEGER NOT NULL,
                        UNIQUE (project_key, session_id, subpath, entry_uuid)
                    )
                    """
                )
                connection.execute(
                    """
                    CREATE INDEX IF NOT EXISTS transcript_sessions_idx
                    ON transcript_entries (project_key, subpath, session_id, created_at)
                    """
                )
                connection.execute(
                    """
                    CREATE TABLE IF NOT EXISTS session_summaries (
                        project_key TEXT NOT NULL,
                        session_id TEXT NOT NULL,
                        summary_json TEXT NOT NULL,
                        updated_at INTEGER NOT NULL,
                        PRIMARY KEY (project_key, session_id)
                    )
                    """
                )

    @staticmethod
    def _key(key):
        if not isinstance(key, dict):
            raise ValueError("Session store key must be a mapping.")
        project_key = key.get("project_key")
        session_id = key.get("session_id")
        subpath = key.get("subpath", "")
        if not isinstance(project_key, str) or not project_key:
            raise ValueError("Session store project_key must be a non-empty string.")
        if not isinstance(session_id, str) or not session_id:
            raise ValueError("Session store session_id must be a non-empty string.")
        if subpath is None:
            subpath = ""
        if not isinstance(subpath, str):
            raise ValueError("Session store subpath must be a string.")
        return project_key, session_id, subpath

    async def append(self, key, entries):
        project_key, session_id, subpath = self._key(key)
        if not isinstance(entries, list):
            raise ValueError("Session store entries must be a list.")

        encoded_entries = []
        for entry in entries:
            if not isinstance(entry, dict):
                raise ValueError("Each session store entry must be a mapping.")
            entry_uuid = entry.get("uuid")
            if entry_uuid is not None and not isinstance(entry_uuid, str):
                raise ValueError("Session entry UUIDs must be strings.")
            encoded_entries.append((
                entry_uuid,
                json.dumps(entry, ensure_ascii=False, allow_nan=False),
            ))
        await asyncio.to_thread(
            self._run,
            self._append,
            project_key,
            session_id,
            subpath,
            encoded_entries,
        )
        # SDK fold_session_summary — main-session summary sidecar live rakhta hai
        if subpath == "" and encoded_entries:
            try:
                from claude_agent_sdk import fold_session_summary
                prev = await self.load_summary(key)
                entry_dicts = [json.loads(e) for _, e in encoded_entries]
                folded = fold_session_summary(prev, key, entry_dicts)
                await asyncio.to_thread(
                    self._run, self._save_summary, project_key, session_id, folded
                )
            except ImportError:
                pass
            except Exception:
                # summary sidecar best-effort — transcript kabhi lose nahi hota
                pass

    def _append(self, project_key, session_id, subpath, entries):
        timestamp = time.time_ns() // 1_000_000
        with closing(self._connect()) as connection, connection:
            connection.executemany(
                """
                INSERT OR IGNORE INTO transcript_entries
                    (project_key, session_id, subpath, entry_uuid, entry_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [
                    (project_key, session_id, subpath, entry_uuid, encoded, timestamp)
                    for entry_uuid, encoded in entries
                ],
            )

    async def load(self, key):
        project_key, session_id, subpath = self._key(key)
        return await asyncio.to_thread(
            self._run, self._load, project_key, session_id, subpath
        )

    def _load(self, project_key, session_id, subpath):
        with closing(self._connect()) as connection, connection:
            rows = connection.execute(
                """
                SELECT entry_json FROM transcript_entries
                WHERE project_key = ? AND session_id = ? AND subpath = ?
                ORDER BY position
                """,
                (project_key, session_id, subpath),
            ).fetchall()
        if not rows:
            return None
        return [json.loads(row[0]) for row in rows]

    async def list_sessions(self, project_key):
        if not isinstance(project_key, str) or not project_key:
            raise ValueError("Session store project_key must be a non-empty string.")
        return await asyncio.to_thread(self._run, self._list_sessions, project_key)

    def _list_sessions(self, project_key):
        with closing(self._connect()) as connection, connection:
            rows = connection.execute(
                """
                SELECT session_id, MAX(created_at) AS mtime
                FROM transcript_entries
                WHERE project_key = ? AND subpath = ''
                GROUP BY session_id
                """,
                (project_key,),
            ).fetchall()
        return [{"session_id": session_id, "mtime": mtime} for session_id, mtime in rows]

    async def delete(self, key):
        project_key, session_id, subpath = self._key(key)
        await asyncio.to_thread(
            self._run, self._delete, project_key, session_id, subpath,
            bool(key.get("subpath")),
        )

    def _delete(self, project_key, session_id, subpath, targeted_subpath):
        with closing(self._connect()) as connection, connection:
            if targeted_subpath:
                connection.execute(
                    """
                    DELETE FROM transcript_entries
                    WHERE project_key = ? AND session_id = ? AND subpath = ?
                    """,
                    (project_key, session_id, subpath),
                )
            else:
                connection.execute(
                    """
                    DELETE FROM transcript_entries
                    WHERE project_key = ? AND session_id = ?
                    """,
                    (project_key, session_id),
                )

    async def list_subkeys(self, key):
        project_key, session_id, _ = self._key(key)
        return await asyncio.to_thread(
            self._run, self._list_subkeys, project_key, session_id
        )

    async def list_session_summaries(self, project_key, limit=None):
        """SDK SessionStore protocol — SessionSummaryEntry-compatible dicts.

        Har entry: {session_id, mtime, data:{cwd, first_prompt, created_at,
        tag, custom_title, summary_hint,...}} — SDK session_summary isi
        data dict se SessionInfo banata hai.
        """
        if not isinstance(project_key, str) or not project_key:
            raise ValueError("Session store project_key must be a non-empty string.")
        return await asyncio.to_thread(
            self._run, self._list_session_summaries, project_key,
            int(limit) if limit else None,
        )

    def _list_session_summaries(self, project_key, limit=None):
        cwd = str(Path.cwd())
        with closing(self._connect()) as connection, connection:
            sessions = connection.execute(
                """
                SELECT session_id, MAX(created_at) AS mtime
                FROM transcript_entries
                WHERE project_key = ? AND subpath = ''
                GROUP BY session_id
                ORDER BY mtime DESC
                """,
                (project_key,),
            ).fetchall()
            results = []
            for session_id, mtime in sessions:
                if limit is not None and len(results) >= limit:
                    break
                rows = connection.execute(
                    """
                    SELECT entry_json FROM transcript_entries
                    WHERE project_key = ? AND session_id = ? AND subpath = ''
                    ORDER BY position
                    """,
                    (project_key, session_id),
                ).fetchall()
                custom_title = None
                summary_hint = None
                first_prompt = None
                for (entry_json,) in rows:
                    try:
                        entry = json.loads(entry_json)
                    except (ValueError, TypeError):
                        continue
                    etype = entry.get("type")
                    if etype == "title" and custom_title is None:
                        custom_title = str(entry.get("title", ""))[:300] or None
                    elif etype == "summary" and summary_hint is None:
                        summary_hint = str(entry.get("summary", ""))[:300] or None
                    elif etype == "user" and first_prompt is None:
                        message = entry.get("message", {})
                        if isinstance(message, dict):
                            content = message.get("content", "")
                            if isinstance(content, list):
                                content = " ".join(
                                    item.get("text", "") for item in content
                                    if isinstance(item, dict)
                                    and item.get("type") == "text"
                                )
                            first_prompt = str(content)[:500] or None
                results.append({
                    "session_id": session_id,
                    "mtime": int(mtime),
                    "data": {
                        "cwd": cwd,
                        "created_at": int(mtime),
                        # SDK fast-path (summary_entry_to_sdk_info): first_prompt
                        # sirf tab use hota hai jab first_prompt_locked set ho,
                        # warna command_fallback/last_prompt dhoondta hai.
                        "first_prompt": first_prompt,
                        "first_prompt_locked": bool(first_prompt),
                        "last_prompt": None,
                        "command_fallback": None,
                        "custom_title": custom_title,
                        "summary_hint": summary_hint,
                        "tag": None,
                        "git_branch": None,
                        "is_sidechain": False,
                    },
                })
        return results

    async def load_summary(self, key):
        """Saved folded SessionSummaryEntry dict (ya None)."""
        project_key, session_id, _ = self._key(key)
        return await asyncio.to_thread(
            self._run, self._load_summary, project_key, session_id
        )

    def flush(self):
        """SDK SessionStore protocol — SQLite WAL checkpoint to main DB.

        Backup/copy se pehle call karo taake WAL file ke andar ka data
        main .sqlite3 file mein aa jaye.
        """
        with closing(self._connect()) as connection, connection:
            connection.execute("PRAGMA wal_checkpoint(TRUNCATE)")

    def _load_summary(self, project_key, session_id):
        with closing(self._connect()) as connection, connection:
            row = connection.execute(
                """
                SELECT summary_json FROM session_summaries
                WHERE project_key = ? AND session_id = ?
                """,
                (project_key, session_id),
            ).fetchone()
        if not row:
            return None
        try:
            return json.loads(row[0])
        except (ValueError, TypeError):
            return None

    def _save_summary(self, project_key, session_id, folded):
        import time as _time
        payload = json.dumps(folded, ensure_ascii=False, allow_nan=False,
                             default=str)
        with closing(self._connect()) as connection, connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO session_summaries
                    (project_key, session_id, summary_json, updated_at)
                VALUES (?, ?, ?, ?)
                """,
                (project_key, session_id, payload,
                 _time.time_ns() // 1_000_000),
            )

    def _list_subkeys(self, project_key, session_id):
        with closing(self._connect()) as connection, connection:
            rows = connection.execute(
                """
                SELECT DISTINCT subpath FROM transcript_entries
                WHERE project_key = ? AND session_id = ? AND subpath != ''
                ORDER BY subpath
                """,
                (project_key, session_id),
            ).fetchall()
        return [row[0] for row in rows]
