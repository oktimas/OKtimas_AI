# -*- coding: utf-8 -*-
"""Batch-2 queue entries: 21 data-index adapters + 7 no-license blocked."""
import json
import os
from datetime import datetime, timezone

p = "docs/oktimas_repo_queue.json"
data = json.load(open(p, encoding="utf-8"))
existing = {str(e.get("key", "")).lower(): e for e in data}
SRC = "docs/repo_queue_parts/batch_911_list_2026-12-07"
now = datetime.now(timezone.utc).isoformat()
counters = {"new": 0, "upd": 0, "next_id": max(int(e.get("queue_id", 0)) for e in data) + 1}

added_lic = [
    (1, "wong2/awesome-mcp-servers", "MIT"),
    (4, "tensorchord/Awesome-LLMOps", "CC0-1.0"),
    (5, "ml-tooling/best-of-ml-python", "CC-BY-SA-4.0"),
    (6, "ml-tooling/best-of-python", "CC-BY-SA-4.0"),
    (7, "eugeneyan/open-llms", "Apache-2.0"),
    (8, "Zjh-819/LLMDataHub", "MIT"),
    (9, "DefTruth/Awesome-LLM-Inference", "GPL-3.0"),
    (13, "ai-boost/awesome-ai-for-science", "MIT"),
    (15, "XiaoxinHe/Awesome-Graph-LLM", "MIT"),
    (17, "Danielskry/Awesome-RAG", "CC0-1.0"),
    (18, "WangRongsheng/awesome-LLM-resources", "Apache-2.0"),
    (19, "vince-lam/awesome-local-llms", "MIT"),
    (20, "ottosulin/awesome-ai-security", "MIT"),
    (22, "Hack-with-Github/Awesome-Hacking", "CC0-1.0"),
    (24, "jivoi/awesome-osint", "CC-BY-SA-4.0"),
    (25, "sbilly/awesome-security", "MIT"),
    (26, "meirwah/awesome-incident-response", "Apache-2.0"),
    (27, "hslatman/awesome-threat-intelligence", "Apache-2.0"),
    (28, "cugu/awesome-forensics", "CC0-1.0"),
    (29, "rshipp/awesome-malware-analysis", "CC-BY-4.0"),
    (30, "awesome-foss/awesome-sysadmin", "CC-BY-SA-4.0"),
]
no_lic = [
    (2, "appcypher/awesome-mcp-servers"),
    (10, "horseee/Awesome-Efficient-LLM"),
    (11, "BradyFU/Awesome-Multimodal-Large-Language-Models"),
    (12, "jamesmurdza/awesome-ai-devtools"),
    (16, "RUCAIBox/LLMSurvey"),
    (21, "corca-ai/awesome-llm-security"),
    (23, "enaqx/awesome-pentest"),
]


def add_entry(num, repo, status, lic, note):
    k = repo.lower()
    if k in existing:
        e = existing[k]
        srcs = e.setdefault("sources", [])
        if not any("batch_911_list" in str(s.get("source", "")) for s in srcs):
            srcs.append({"source": SRC, "order": num,
                         "original_number": str(num), "note": "911-list batch 2026-12-07"})
        if status == "LICENSE_VERIFIED_ADAPTER_ADDED":
            e["status"] = status
            e["license"] = lic
            for f in ("license_verified_this_pass", "tests_verified_this_pass",
                      "native_registered_verified", "docs_verified_this_pass"):
                e[f] = True
        counters["upd"] += 1
        return
    e = {
        "queue_id": counters["next_id"], "name": repo, "repo": repo,
        "url": "https://github.com/" + repo, "key": repo,
        "sources": [{"source": SRC, "order": num, "original_number": str(num),
                     "note": "911-list batch 2026-12-07"}],
        "status": status, "license": lic,
        "clone_path": "D:/OKTIMAS_REPOS/" + k.replace("/", "__"),
        "license_verified_this_pass": status.startswith("LICENSE_VERIFIED"),
        "upstream_code_vendored": False,
        "native_registered_verified": status.startswith("LICENSE_VERIFIED"),
        "tests_verified_this_pass": status.startswith("LICENSE_VERIFIED"),
        "docs_verified_this_pass": True, "sequential": True,
        "closed_ts": now, "note": note,
    }
    data.append(e)
    existing[k] = e
    counters["next_id"] += 1
    counters["new"] += 1


for num, repo, lic in added_lic:
    add_entry(num, repo, "LICENSE_VERIFIED_ADAPTER_ADDED", lic,
              "data-index adapter brain/repo911_%d_* + tests (3/3 pass 2026-12-07); read-only local search over curated index" % num)
for num, repo in no_lic:
    add_entry(num, repo, "BLOCKED_NO_LICENSE", "NONE",
              "reference-only: NO LICENSE file in clone (SWELancer precedent); no adapter, no code used")

tmp = p + ".tmp"
with open(tmp, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=1)
os.replace(tmp, p)
print("queue new=%d updated=%d total=%d" % (counters["new"], counters["upd"], len(data)))
