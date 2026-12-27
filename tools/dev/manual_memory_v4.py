"""
Manual Memory Engine v4 test — knowledge graph, timeline, and fuzzy recall.
Run with: python manual_memory_v4.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from brain.memory_engine import MemoryEngine

DB = "_test_mem_v4.db"
passed = failed = 0


def check(name, cond):
    global passed, failed
    if cond:
        passed += 1
        print(f"  PASS  {name}")
    else:
        failed += 1
        print(f"  FAIL  {name}")


for suf in ("", "-wal", "-shm"):
    try:
        os.remove(DB + suf)
    except OSError:
        pass

e = MemoryEngine(db_path=DB)
e.stop()  # dream thread test mein interfere na kare

print("== 1. FACTS -> GRAPH ==")
e.remember("mera naam Hassan hai")
e.remember("main Lahore mein rehta hoon")
e.remember("mujhe biryani pasand hai")
e.remember("Kal main ne OKtimas project par kaam kiya aur VS Code khola")

g = e.graph("Hassan")
check("name_is relation exists", any(r[1] == "name_is" and "hassan" in r[2].lower()
                                     for r in g["relations"]))
check("Hassan entity typed person",
      g["entity"] is not None and g["entity"][1] == "person")

g2 = e.graph("Lahore")
check("lives_in relation exists", any(r[1] == "lives_in" for r in g2["relations"]))
check("Lahore entity typed place", g2["entity"] is not None and g2["entity"][1] == "place")

g3 = e.graph()
check("graph() all relations >= 3", len(g3["relations"]) >= 3)

print("== 2. ENTITY EXTRACTION ==")
ents = {x[0] for x in e.entities(50)}
check("capitalized OKtimas extracted", "OKtimas" in ents)
check("capitalized VS Code extracted", "VS Code" in ents)

print("== 3. TIMELINE ==")
prefix, items = e.timeline("aaj")
check("timeline aaj has entries", len(items) >= 4)
check("timeline items have time+role", all("time" in x and "role" in x for x in items))
prefix2, items2 = e.timeline("kal")
check("timeline kal empty (no yesterday data)", items2 == [])

print("== 4. FUZZY RECALL (typo) ==")
e.remember("Hassan Ali se miliye, wo expert Python developer hain")
hits = e.recall("hsn ali kon hai", k=3)
check("typo 'hsn ali' still finds Hassan",
      any("hassan" in h["content"].lower() for h in hits))

print("== 5. DREAM (no crash) ==")
r = e.dream_once()
check("dream_once returns dict", isinstance(r, dict) and "links_total" in r)

print("== 6. PERSISTENCE ==")
e.stop()
e2 = MemoryEngine(db_path=DB)
e2.stop()
g4 = e2.graph("Hassan")
check("relations survive restart", any(r[1] == "name_is" for r in g4["relations"]))
ents2 = {x[0] for x in e2.entities(50)}
check("entities survive restart", "Lahore" in ents2)
s = e2.stats()
check("stats has entities/relations counts",
      "entities" in s and "relations" in s and s["entities"] >= 2)

e.con.close()
e2.con.close()
for suf in ("", "-wal", "-shm"):
    try:
        os.remove(DB + suf)
    except OSError:
        pass

print(f"\n{'=' * 40}\nRESULT: {passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
