"""Wave 99 registry — AAGE KA ROADMAP (2026-11-22) integration (OKTIMAS).
Roadmap phases ko memory layer me ik ik kar ke register karta hai (idempotent).
ns = w99_<phase_id>. Zero-LLM, zero-network — planner/registry only.
"""
from __future__ import annotations
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import memory_layer as ml

ROADMAP = [
    ("phase0_repo_era_finish", "PHASE 0: Repo era finish — Part M 84/153, 69 rows baqi, ~18 waves, MISSION checkpoint #1 on close"),
    ("phase1_repo_close", "PHASE 1: Repo era close/consolidation — audit 10%, capability consolidation, registry freeze v1, compliance pack, docs refresh; Milestone M1"),
    ("phase2_brain_core", "PHASE 2: Brain core — router v3, local tier, memory v2, KG, RAG v2, tool schema, planner v3, reflection, guardrails v2, observability; Milestone M2"),
    ("phase3_perception", "PHASE 3: Perception & control — screen v2, browser/desktop safety, docs intelligence, vision/voice, watch mode, remote SIM gate; Milestone M3"),
    ("phase4_product", "PHASE 4: Product surface — desktop app v2, secrets UI masked, health dashboard, installer, plugin SDK, bilingual UX; Milestone M4"),
    ("phase5_eval", "PHASE 5: Eval & reliability — flake hunt, eval harness, soak 7-day, backup/restore drill, DR runbook; Milestone M5"),
    ("phase6_pillars", "PHASE 6: Pillars — YouTube 51-58, Ecommerce 59-68, Social 69-76, Trading 77-86 (paper 30-din first, live sirf human approve); Milestone M6"),
    ("phase7_money", "PHASE 7: Money ops & scale — invoicing, payments read-first, first $1, 30-day autonomous trial, mission checkpoint; Milestones M7/M8"),
    ("risk_register", "RISK REGISTER top: C: disk 99% full, Mega backup poisoned, OneDrive 27 placeholders, RAM low, GPU missing, keys missing, license slip, fake success, queue wipe"),
    ("human_checklist", "HUMAN ACTION CHECKLIST: 1 disk cleanup approve, 2 Mega re-auth, 3 OneDrive repair, 4 SIM insert, 5 mic permission, 6 GPU decision, 7 platform keys, 8 live trading approve"),
    ("governance", "GOVERNANCE: boss verify + worker integrate ik ik kar ke; har wave report + QUEUE_NEXT log; no hidden work; keys masked; Twilio forbidden; self-code sirf evolve ask/approve"),
    ("total_timeline", "TOTAL: repo era ~3-4 din + ~2 hafte close; brain->product->eval ~4-5 mahine; pillars+money ~2 mahine; realistic mission checkpoint 6-9 mahine"),
]

DOC = "docs/AAGE_KA_ROADMAP_2026-11-22.md"

def register_all() -> dict:
    done, skipped = 0, 0
    for rid, text in ROADMAP:
        ns = f"w99_{rid}"
        existing = ml.mem_search(rid, ns=ns, k=1)
        if "registered" in existing:
            skipped += 1
            continue
        ml.mem_add(f"registered {rid} :: {text} :: doc={DOC}", ns=ns)
        done += 1
    return {"total": len(ROADMAP), "registered": done, "already": skipped}

def status() -> str:
    r = register_all()
    return (f"Wave99 roadmap registry: {r['total']}/{len(ROADMAP)} items registered "
            f"(new={r['registered']}, already={r['already']}) — doc={DOC}")

if __name__ == "__main__":
    print(status())
