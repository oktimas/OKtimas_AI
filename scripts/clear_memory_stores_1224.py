# -*- coding: utf-8 -*-
"""Empty OKTIMAS runtime memory stores with a full backup first (2026-12-24).

Hassan's order: "jitni memory ha sari empty kar do".

Backup : _archive/memory_backup_2026-12-24/<db>.bak (+ MANIFEST.json, sha256)
Cleared: every memory table in the agent's runtime SQLite memory stores.
Kept   : schema (tables stay), files stay, code/docs untouched.
Exit prints before/after counts so the result is verifiable.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sqlite3
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKUP = os.path.join(ROOT, "_archive", "memory_backup_2026-12-24")

# relpath -> tables to empty (all memory-bearing tables in that store)
STORES = {
    "memory_store.db": ["memories", "audit_log"],
    "brain/oktimas_memory_v2.db": ["memories", "links", "entities", "relations"],
    "brain/vector_vault.db": ["memory_nodes"],
    "brain/data/letta_archival.db": ["memories", "audit_log"],
    "imported_from_desktop/brain/oktimas_memory_v2.db": ["memories", "links", "entities", "relations"],
}


def counts(db: str, tables: list[str]) -> dict:
    con = sqlite3.connect(db)
    cur = con.cursor()
    out = {}
    for t in tables:
        try:
            out[t] = cur.execute('select count(*) from "%s"' % t).fetchone()[0]
        except Exception as exc:  # noqa: BLE001
            out[t] = "err:%s" % exc
    con.close()
    return out


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    os.makedirs(BACKUP, exist_ok=True)
    manifest = {"created": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "dbs": {}}
    for rel, tables in STORES.items():
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            manifest["dbs"][rel] = {"status": "missing"}
            continue
        before = counts(path, tables)
        bak_name = rel.replace("/", "__").replace("\\", "__") + ".bak"
        bak = os.path.join(BACKUP, bak_name)
        shutil.copy2(path, bak)
        rec = {
            "backup": os.path.relpath(bak, ROOT),
            "bytes": os.path.getsize(path),
            "sha256": sha256(path),
            "rows_before": before,
        }
        con = sqlite3.connect(path)
        cur = con.cursor()
        for t in tables:
            try:
                cur.execute('delete from "%s"' % t)
            except sqlite3.OperationalError:
                pass  # table absent in this store
        try:
            cur.execute("delete from sqlite_sequence where name in (%s)"
                        % ",".join("?" * len(tables)), tables)
        except sqlite3.OperationalError:
            pass
        con.commit()
        cur.execute("vacuum")
        con.close()
        rec["rows_after"] = counts(path, tables)
        manifest["dbs"][rel] = rec
    with open(os.path.join(BACKUP, "MANIFEST.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=1, ensure_ascii=False)
    print(json.dumps(manifest, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
