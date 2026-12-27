# -*- coding: utf-8 -*-
"""Inspect the memory SQLite stores (tables + row counts) without changing them."""
import sqlite3

for db in ("memory_store.db", "kg_memory.db", "test_memory.db"):
    try:
        con = sqlite3.connect(db)
        cur = con.cursor()
        tabs = [r[0] for r in cur.execute(
            "select name from sqlite_master where type='table' order by name")]
        print("==", db, len(tabs), "tables")
        for t in tabs:
            try:
                n = cur.execute('select count(*) from "%s"' % t).fetchone()[0]
            except Exception as exc:  # noqa: BLE001
                n = "err:%s" % exc
            print("   %-40s %s" % (t, n))
        con.close()
    except Exception as exc:  # noqa: BLE001
        print("==", db, "OPEN ERROR", exc)
