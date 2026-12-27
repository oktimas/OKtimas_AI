"""Patch row 117 (wwebjs/whatsapp-web.js): licence fields proven from LICENSE.

The earlier list (650b) seeded this manifest row without licence evidence; the
210 batch's live GitHub check says Apache-2.0 and the raw LICENSE file at HEAD
is the Apache License 2.0 text.  Back up the manifest first, then add the
evidence fields — nothing else is touched.
"""
import json
import shutil
import time
from pathlib import Path

p = Path("brain/data/empire_specs.json")
backup = p.with_name("empire_specs.%s.bak.json" % time.strftime("%Y%m%d_%H%M%S"))
shutil.copy2(p, backup)
print("backup:", backup)

data = json.loads(p.read_text(encoding="utf-8"))
hits = [r for r in data if isinstance(r, dict)
        and str(r.get("slug", "")).lower() == "wwebjs/whatsapp-web.js"]
print("hits:", len(hits))
for r in hits:
    before = dict(r)
    r["license"] = "Apache-2.0"
    r["license_verified"] = True
    r["license_detail"] = "Apache-2.0 (read from LICENSE)"
    r["license_source"] = "file"
    r["license_evidence"] = "https://raw.githubusercontent.com/wwebjs/whatsapp-web.js/HEAD/LICENSE"
    print("patched num=%s slug=%s" % (r.get("num"), r.get("slug")))
    print("  before:", {k: before.get(k) for k in ("license", "license_verified", "license_source")})
    print("  after :", {k: r.get(k) for k in ("license", "license_verified", "license_source")})

p.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
print("written", p, "rows", len(data))
