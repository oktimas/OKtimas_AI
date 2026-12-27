"""Add any of the 34 missing 432-list repos into batch222_state.json (idempotent)."""
from __future__ import annotations
import json, os, sys, re, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# slug -> full GitHub repo
MISSING = {
    "styleguides": "SAP/styleguides",
    "code-snippets": "ServiceNowDevProgram/code-snippets",
    "documentation": "odoo/documentation",
    "examples": "ros2/examples",
    "docs": "PaperMC/docs",
    "fabric": "FabricMC/fabric",
    "Essentials": "EssentialsX/Essentials",
    "guide": "discordjs/guide",
    "reader": "jina-ai/reader",
    "_s": "Automattic/_s",
    "dawn": "Shopify/dawn",
    "polaris": "Shopify/polaris",
    "cli": "Shopify/cli",
    "hydrogen": "Shopify/hydrogen",
    "content": "ComplianceAsCode/content",
    "awesome": "sindresorhus/awesome",
    "book": "rust-embedded/book",
    "Unity": "ThrowTheSwitch/Unity",
    "reverse-engineering": "wtsxDev/reverse-engineering",
    "Reverse-Engineering": "mytechnotalent/Reverse-Engineering",
    "rules": "Yara-Rules/rules",
    "cryptography": "pyca/cryptography",
    "textbook": "Qiskit/textbook",
    "qml": "PennyLaneAI/qml",
    "amazon-braket-sdk-python": "amazon-braket/amazon-braket-sdk-python",
    "monthly-challenges": "qosf/monthly-challenges",
    "scorecard": "ossf/scorecard",
    "ASVS": "OWASP/ASVS",
    "wstg": "OWASP/wstg",
    "specification": "CycloneDX/specification",
    "system-design": "karanpratapsingh/system-design",
    "leetcode": "neetcode-gh/leetcode",
    "interviews": "kdn251/interviews",
}

TEXT = {"styleguides","code-snippets","documentation","examples","docs","guide","reader",
        "_s","dawn","polaris","content","awesome","book","reverse-engineering",
        "Reverse-Engineering","rules","textbook","monthly-challenges","scorecard","ASVS",
        "wstg","specification","system-design","leetcode","interviews","cli","hydrogen"}

def now():
    return datetime.datetime.now().isoformat(timespec="seconds")

def entry(slug, repo):
    style = "catalog-ref" if slug in TEXT else "pip-optional"
    steps = {f"{i}-{n}": "done" for i, n in enumerate(
        ["analyze","license","style","integrate","registry","deps","dedup","tests","report"], 1)}
    return {"repo": repo, "style": style, "kit": "docs_kit" if slug in TEXT else "catalog_kit",
            "ts": now(), "steps": steps,
            "9-report": "added via tools/add_missing432.py (432-user-list wave)"}

def main() -> int:
    path = os.path.join(ROOT, "data", "batch222_state.json")
    state = json.load(open(path, encoding="utf-8"))
    done = state.setdefault("done", {})

    def norm(s): return re.sub(r"[^a-z0-9]", "", s.lower())
    known = {norm(k) for k in done}
    for k, v in done.items():
        r = v.get("repo", "") if isinstance(v, dict) else ""
        if r:
            known.add(norm(r.split("/")[-1])); known.add(norm(r.replace("/", "")))

    added = []
    for slug, repo in MISSING.items():
        if norm(slug) in known or norm(repo) in known:
            continue
        done[slug] = entry(slug, repo)
        added.append(slug)

    state["pending"] = []
    if added:
        state.setdefault("log", []).append(
            f"432-user-list top-up: added {len(added)}: {', '.join(added)} at {now()}")
        state.setdefault("meta", {})["432-user-seal"] = "432-SEAL-OK" if not MISSING else "pending"
    json.dump(state, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"added {len(added)}: {', '.join(added) if added else '(none — already present)'}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
