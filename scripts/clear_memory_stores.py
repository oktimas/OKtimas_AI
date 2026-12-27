# -*- coding: utf-8 -*-
"""Empty the agent memory stores with a full backup first.

Backup  : _archive/memory_backup_2026-12-07/<db>.bak (+ manifest with counts)
Cleared : memory_store.db, kg_memory.db, test_memory.db
Kept    : schema (tables stay), sqlite_sequence reset, files themselves stay
Not touched: memory/ (holds vector_store.py code), repos/memory (cloned repos)
Exit prints before/after counts so the result is verifiable.
"""
import hashlib
import json
import os
import shutil
import sqlite3
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DBS = ["memory_store.db", "kg_memory.db", "test_memory.db"]
CLEAR = {"memory_store.db": ["memories", "audit_log"],
         "kg_memory.db": ["entities", "entity_history", "relations"],
         "test_memory.db": ["memories", "audit_log"]}
BACKUP = os.path.join(ROOT, "_archive", "memory_backup_2026-12-07")


def counts(db, tables):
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


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    os.makedirs(BACKUP, exist_ok=True)
    manifest = {"created": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "dbs": {}}
    for db in DBS:
        path = os.path.join(ROOT, db)
        if not os.path.exists(path):
            manifest["dbs"][db] = {"status": "missing"}
            continue
        before = counts(path, CLEAR[db])
        bak = os.path.join(BACKUP, db + ".bak")
        shutil.copy2(path, bak)
        manifest["dbs"][db] = {"backup": os.path.relpath(bak, ROOT),
                               "bytes": os.path.getsize(path),
                               "sha256": sha256(path),
                               "rows_before": before}
        con = sqlite3.connect(path)
        cur = con.cursor()
        for t in CLEAR[db]:
            cur.execute('delete from "%s"' % t)
        cur.execute("delete from sqlite_sequence where name in (%s)"
                    % ",".join("?" * len(CLEAR[db])), CLEAR[db])
        con.commit()
        cur.execute("vacuum")
        con.close()
        manifest["dbs"][db]["rows_after"] = counts(path, CLEAR[db])
    with open(os.path.join(BACKUP, "MANIFEST.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=1)
    print(json.dumps(manifest, indent=1))


if __name__ == "__main__":
    main()
