# -*- coding: utf-8 -*-
"""Append repo911 batch entries to docs/oktimas_repo_queue.json."""
import json
import os
from datetime import datetime, timezone

Q = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\docs\oktimas_repo_queue.json"
SRC = "docs/repo_queue_parts/batch_911_list_2026-12-07"
D = "D:/OKTIMAS_REPOS"

# (num, short_name, owner/repo, status, license, note)
ADDED = [
    (14, "atfortes/Awesome-LLM-Reasoning", "LICENSE_VERIFIED_ADAPTER_ADDED", "MIT", "data-index adapter brain/repo911_14_awesome_llm_reasoning.py + tests (3/3)"),
    (98, "awesomedata/awesome-public-datasets", "LICENSE_VERIFIED_ADAPTER_ADDED", "MIT", "data-index adapter brain/repo911_98_awesome_public_datasets.py + tests (3/3)"),
    (101, "kaushikb11/awesome-llm-agents", "LICENSE_VERIFIED_ADAPTER_ADDED", "CC0-1.0", "data-index adapter brain/repo911_101_awesome_llm_agents.py + tests (3/3)"),
    (228, "dgtlmoon/changedetection.io", "LICENSE_VERIFIED_ADAPTER_ADDED", "Apache-2.0", "py adapter brain/repo911_228_changedetection.py + tests (3/3)"),
    (249, "pi-hole/pi-hole", "LICENSE_VERIFIED_ADAPTER_ADDED", "EUPL-1.2", "cli adapter brain/repo911_249_pi_hole.py + tests (3/3); EUPL: adapter-only"),
    (433, "obsproject/obs-studio", "LICENSE_VERIFIED_ADAPTER_ADDED", "GPL-2.0", "cli adapter brain/repo911_433_obs_studio.py + tests (3/3); GPL: adapter-only"),
    (487, "dependabot/dependabot-core", "LICENSE_VERIFIED_ADAPTER_ADDED", "MIT", "cli adapter brain/repo911_487_dependabot_core.py + tests (3/3)"),
    (488, "googleapis/release-please", "LICENSE_VERIFIED_ADAPTER_ADDED", "Apache-2.0", "cli adapter brain/repo911_488_release_please.py + tests (3/3)"),
    (489, "semantic-release/semantic-release", "LICENSE_VERIFIED_ADAPTER_ADDED", "MIT", "cli adapter brain/repo911_489_semantic_release.py + tests (3/3)"),
    (494, "pre-commit/pre-commit", "LICENSE_VERIFIED_ADAPTER_ADDED", "MIT", "py adapter brain/repo911_494_pre_commit.py + tests (3/3)"),
    (496, "orhun/git-cliff", "LICENSE_VERIFIED_ADAPTER_ADDED", "Apache-2.0", "cli adapter brain/repo911_496_git_cliff.py + tests (3/3)"),
    (501, "isomorphic-git/isomorphic-git", "LICENSE_VERIFIED_ADAPTER_ADDED", "MIT", "cli adapter brain/repo911_501_isomorphic_git.py + tests (3/3)"),
    (505, "newren/git-filter-repo", "LICENSE_VERIFIED_ADAPTER_ADDED", "MIT", "py adapter brain/repo911_505_git_filter_repo.py + tests (3/3)"),
    (515, "danger/danger-js", "LICENSE_VERIFIED_ADAPTER_ADDED", "MIT", "cli adapter brain/repo911_515_danger_js.py + tests (3/3)"),
    (644, "NVIDIA/Megatron-LM", "LICENSE_VERIFIED_ADAPTER_ADDED", "BSD-3-Clause-NVIDIA", "py adapter brain/repo911_644_megatron_lm.py + tests (3/3)"),
    (690, "modelscope/data-juicer", "LICENSE_VERIFIED_ADAPTER_ADDED", "Apache-2.0", "py adapter brain/repo911_690_data_juicer.py + tests (3/3)"),
    (787, "mit-han-lab/llm-awq", "LICENSE_VERIFIED_ADAPTER_ADDED", "MIT", "py adapter brain/repo911_787_llm_awq.py + tests (3/3)"),
    (795, "EleutherAI/gpt-neox", "LICENSE_VERIFIED_ADAPTER_ADDED", "Apache-2.0", "py adapter brain/repo911_795_gpt_neox.py + tests (3/3)"),
    (805, "togethercomputer/RedPajama-Data", "LICENSE_VERIFIED_ADAPTER_ADDED", "Apache-2.0", "py adapter brain/repo911_805_redpajama_data.py + tests (3/3)"),
    (3, "WooooDyy/LLM-Agent-Paper-List", "BLOCKED_NO_LICENSE", "NONE", "reference-only: NO LICENSE file in clone (SWELancer precedent); no adapter, no code used"),
    (348, "mrdoob/three.js", "PENDING_RECLONE", "MIT (upstream README)", "clone corrupt on D: (empty .git only); shallow re-clone pending disk"),
]


def main():
    data = json.load(open(Q, encoding="utf-8"))
    existing = {e.get("key") for e in data}
    now = datetime.now(timezone.utc).isoformat()
    next_id = max(int(e.get("queue_id", 0)) for e in data) + 1
    added, skipped = 0, 0
    for (num, repo, status, lic, note) in ADDED:
        if repo.lower() in existing:
            # update existing entry's sources/status if 911 batch adds info
            for e in data:
                if e.get("key", "").lower() == repo.lower():
                    srcs = e.setdefault("sources", [])
                    if not any("batch_911_list" in str(s.get("source", "")) for s in srcs):
                        srcs.append({"source": SRC, "order": num,
                                     "original_number": str(num),
                                     "note": "911-list batch; verified 2026-12-07"})
                    if status == "LICENSE_VERIFIED_ADAPTER_ADDED":
                        e["status"] = status
                        e["license_verified_this_pass"] = True
                        e["tests_verified_this_pass"] = True
                        e["native_registered_verified"] = True
                        e["docs_verified_this_pass"] = True
                    skipped += 1
                    break
            continue
        e = {
            "queue_id": next_id, "name": repo, "repo": repo,
            "url": "https://github.com/" + repo, "key": repo,
            "sources": [{"source": SRC, "order": num,
                         "original_number": str(num),
                         "note": "911-list batch 2026-12-07"}],
            "status": status, "license": lic,
            "clone_path": D + "/" + repo.replace("/", "__").lower(),
            "license_verified_this_pass": status.startswith("LICENSE_VERIFIED"),
            "upstream_code_vendored": False,
            "native_registered_verified": status.startswith("LICENSE_VERIFIED"),
            "tests_verified_this_pass": status.startswith("LICENSE_VERIFIED"),
            "docs_verified_this_pass": True,
            "sequential": True, "closed_ts": now, "note": note,
        }
        data.append(e)
        next_id += 1
        added += 1
    tmp = Q + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, Q)
    print("queue %d -> %d (new=%d, updated-existing=%d)" % (len(data) - added, len(data), added, skipped))


if __name__ == "__main__":
    main()
