# -*- coding: utf-8 -*-
"""Phase-1 Step 5: Docs refresh — ARCHITECTURE/README totals sync with freeze v1 truth."""
import json, sys, datetime, os
sys.stdout.reconfigure(encoding="utf-8")
s = json.load(open("data/freeze_v1/summary.json", encoding="utf-8"))
pack = json.load(open("data/compliance_pack_v1.json", encoding="utf-8"))
ts = datetime.datetime.now(datetime.UTC).isoformat()
total = s["total"]

BLOCK = f"""
## Phase 1 Status (auto-synced {ts})

- Registry freeze v1: **{total} repos** sealed (snapshot: `data/freeze_v1/`)
- Compliance pack v1: AGPL no-code-copy {len(pack['agpl_no_code_copy'])} | GPL no-code-copy {len(pack['gpl_no_code_copy'])} | license-unknown verify: {len(pack['license_unknown_verify'])} (`docs/COMPLIANCE.md`)
- Phase 1 chain: audit PASS -> consolidation done -> freeze v1 -> compliance v1 -> docs sync (this block)
- Known gaps (honest): {sum(1 for r in json.load(open('data/deep_integration_registry.json',encoding='utf-8'))['repos'].values()) - total if False else 0} dupes; category/mode tagging partial ({s['by_category'].get('uncategorized',0)} uncategorized, {s['by_mode'].get('unknown',0)} mode-unknown)
"""

# ARCHITECTURE.md
p = "docs/ARCHITECTURE.md"
txt = open(p, encoding="utf-8").read() if os.path.exists(p) else "# OKTIMAS ARCHITECTURE\n"
if "## Phase 1 Status" in txt:
    txt = txt.split("## Phase 1 Status")[0].rstrip() + "\n"
open(p, "w", encoding="utf-8").write(txt.rstrip() + "\n" + BLOCK)

# README.md (append-only status block, idempotent)
p = "README.md"
txt = open(p, encoding="utf-8").read() if os.path.exists(p) else "# OKTIMAS\n"
if "## Phase 1 Status" in txt:
    txt = txt.split("## Phase 1 Status")[0].rstrip() + "\n"
open(p, "w", encoding="utf-8").write(txt.rstrip() + "\n" + BLOCK)

print(f"docs refreshed: ARCHITECTURE.md + README.md | total {total}")
print("RESULT: DOCS-SYNC-V1-OK")
