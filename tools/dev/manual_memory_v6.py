"""Memory Fabric v6 self-test — provenance + owner namespace + consent +
expiry enforcement + confidence. ZERO LLM — temp DB par sab verify."""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import brain.memory_engine as me
from brain.memory_engine import MemoryEngine, _SOURCE_CONF

# Tests zero-network: cloud vector layer off (Gemini embed keys dead + speed)
try:
    import tools.vector_memory as vm
    vm.augment_recall = lambda *a, **k: None
except Exception:
    pass

TMP = os.path.join(tempfile.gettempdir(), "okt_mem_v6_test.db")
for f in (TMP, TMP + "-wal", TMP + "-shm"):
    try:
        os.remove(f)
    except Exception:
        pass

eng = MemoryEngine(db_path=TMP)
checks = []


def check(name, ok, detail=""):
    checks.append((name, bool(ok), str(detail)))


# 1 — provenance fields stored (source/owner/confidence/expiry/access)
mid = eng.remember("Hassan ko Python pasand hai", role="user",
                   source="user", ttl_hours=48)
m = eng.get_memory(mid)
check("provenance-fields", m and m["source"] == "user" and m["owner"] == "hassan"
      and abs(m["confidence"] - 1.0) < 1e-6 and m["expires_at"]
      and m["access_count"] == 0 and m["last_access"] is None,
      f"src={m['source']} own={m['owner']} conf={m['confidence']} exp={bool(m['expires_at'])}")

# 2 — confidence auto by source
mid_web = eng.remember("TechCrunch: naya AI model aaya", source="web", mtype="note")
mid_dream = eng.remember("Dream summary: din bhar coding hui", source="dream",
                         mtype="summary")
mid_user = eng.remember("Mera PC naam Falcon hai", source="user", mtype="note")
c_web = eng.get_memory(mid_web)["confidence"]
c_dream = eng.get_memory(mid_dream)["confidence"]
c_user = eng.get_memory(mid_user)["confidence"]
check("confidence-auto-source",
      abs(c_web - _SOURCE_CONF["web"]) < 1e-6
      and abs(c_dream - _SOURCE_CONF["dream"]) < 1e-6 and c_user == 1.0,
      f"web={c_web} dream={c_dream} user={c_user}")

# 3 — explicit confidence override
mid_c = eng.remember("Shayad kal barish hogi", source="web", confidence=0.9)
check("confidence-override", abs(eng.get_memory(mid_c)["confidence"] - 0.9) < 1e-6)

# 4 — per-user namespace: recall filter
eng.remember("Ayesha ka favorite color neela hai", owner="ayesha", mtype="note")
hits_all = eng.recall("favorite color", k=5)
hits_ay = eng.recall("favorite color", k=5, owner="ayesha")
hits_hz = eng.recall("favorite color", k=5, owner="hassan")
check("owner-recall-filter",
      any("Ayesha" in h["content"] for h in hits_ay)
      and all(h["owner"] == "ayesha" for h in hits_ay)
      and all(h["owner"] == "hassan" for h in hits_hz)
      and hits_all,
      f"all={len(hits_all)} ayesha={len(hits_ay)} hassan={len(hits_hz)}")

# 5 — owners() list
owners = dict(eng.owners())
check("owners-list", owners.get("ayesha") == 1 and owners.get("hassan", 0) >= 5,
      str(owners))

# 6 — recall result carries provenance
hz = eng.recall("Python pasand", k=3, owner="hassan")
check("recall-provenance", hz and "confidence" in hz[0] and "owner" in hz[0]
      and "source" in hz[0], f"keys ok, top conf={hz[0]['confidence'] if hz else '-'}")

# 7 — recall-time expiry: expired memory recall me nahi aati
mid_exp = eng.remember("Aaj ka mausam 40 degree hai", source="web",
                       ttl_hours=-1, mtype="note")  # already expired
hits_exp = eng.recall("mausam 40 degree", k=5)
check("expiry-recall-block", all(h["id"] != mid_exp for h in hits_exp),
      f"expired id {mid_exp} hidden")

# 8 — purge expired removes it
n_purged = eng._purge_expired()
check("expiry-purge", n_purged >= 1 and eng.get_memory(mid_exp) is None,
      f"purged={n_purged}")

# 9 — set_confidence (user trust)
ok, msg = eng.set_confidence(mid_web, 0.95)
check("set-confidence", ok and abs(eng.get_memory(mid_web)["confidence"] - 0.95) < 1e-6, msg)

# 10 — edit_memory bump to 1.0 (user touched = verified)
ok, _ = eng.edit_memory(mid_web, "TechCrunch: naya AI model aaya (Hassan ne confirm)")
check("edit-bumps-confidence",
      ok and abs(eng.get_memory(mid_web)["confidence"] - 1.0) < 1e-6)

# 11 — near-duplicate merge keeps max confidence
eng.remember("Mera PC naam Falcon hai", source="user", mtype="note")  # dup of #2-block
check("merge-max-confidence", eng.get_memory(mid_user)["confidence"] == 1.0)

# 12 — stats mein provenance health
s = eng.stats()
check("stats-provenance", s["owners"] >= 2 and "avg_confidence" in s
      and s["expired_pending"] == 0,
      f"owners={s['owners']} avg={s['avg_confidence']:.2f}")

# 13 — command render: prove / trust / owners (temp engine par)
_real = me.memory_engine
me.memory_engine = eng  # command dispatcher temp engine use kare
try:
    r_prove = me.memory_command(f"memory prove {mid_user}")
    r_trust = me.memory_command(f"memory trust {mid_user} 0.8")
    r_owners = me.memory_command("memory owners")
    r_own = me.memory_command("memory owner ayesha")
    r_recent = me.memory_command("memory recent 3")
    check("cmd-prove", r_prove and "PROVENANCE" in r_prove
          and "namespace" in r_prove and "bharosa" in r_prove)
    check("cmd-trust", r_trust and "0.80" in r_trust)
    check("cmd-owners", r_owners and "hassan" in r_owners and "ayesha" in r_owners)
    check("cmd-owner-view", r_own and "ayesha" in r_own)
    check("cmd-recent", r_recent and "#" in r_recent)
    # trust wapas 1.0 (test residue clean)
    me.memory_command(f"memory trust {mid_user} 1.0")
finally:
    me.memory_engine = _real

# 14 — persistence: reopen se fields survive
eng.stop()
eng2 = MemoryEngine(db_path=TMP)
m2 = eng2.get_memory(mid_web)
check("persistence", m2 and m2["confidence"] == 1.0 and m2["owner"] == "hassan"
      and m2["source"] == "web")
eng2.stop()

# 15 — consent gate master_brain wiring (zero-LLM, deterministic route)
import brain.master_brain as mb
from brain.emotional_engine import engine as emo  # noqa: F401 (import side-effect early)
captured = []
real_remember = mb.memory_engine.remember
mb.memory_engine.remember = lambda *a, **k: captured.append(k.get("role", a[1] if len(a) > 1 else "?"))
_tmp_consent = me._CONSENT_FILE
me._CONSENT_FILE = os.path.join(tempfile.gettempdir(), "okt_consent_test.json")
_real_eng = me.memory_engine
me.memory_engine = eng2  # route smoke temp DB par
try:
    me._save_json(me._CONSENT_FILE, {"auto_capture": False})
    from brain.master_brain import MasterBrain
    brain = MasterBrain(memory_engine=eng2)
    r = brain.process("memory stats")
    off_count = len(captured)
    captured.clear()
    me._save_json(me._CONSENT_FILE, {"auto_capture": True})
    r2 = brain.process("memory stats")
    on_count = len(captured)
    check("consent-gate-master-brain",
          off_count == 0 and on_count >= 2 and isinstance(r, str) and isinstance(r2, str),
          f"off={off_count} on={on_count}")
finally:
    mb.memory_engine.remember = real_remember
    me.memory_engine = _real_eng
    me._CONSENT_FILE = _tmp_consent
    try:
        os.remove(_tmp_consent)
    except Exception:
        pass

# ---------------- REPORT ----------------
passed = sum(1 for _, ok, _ in checks if ok)
print(f"\nMEMORY FABRIC v6 — {passed}/{len(checks)} PASS")
for name, ok, detail in checks:
    mark = "OK " if ok else "FAIL"
    print(f"  [{mark}] {name}" + (f"  ({detail})" if detail else ""))

for f in (TMP, TMP + "-wal", TMP + "-shm"):
    try:
        os.remove(f)
    except Exception:
        pass
sys.exit(0 if passed == len(checks) else 1)
