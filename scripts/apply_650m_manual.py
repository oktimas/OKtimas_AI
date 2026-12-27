#!/usr/bin/env python3
"""Record the hand-verified resolution for every 650m row the loose pass could not prove.

Rules applied here (documented, auditable):

* A row is accepted only when the repo is RE-FETCHED from api.github.com in this
  same run (status 200) — the recorded licence/size/branch are the API's, not a
  guess.
* `kind` says why the row maps there:
      exact-name   the repo the row names literally (normalised name match)
      moved        the project moved/changed name; GitHub redirect or the org
                   listing proves the successor
      label-mapped the URL was 404/typo'd; the repo is the one the LABEL names
* A row with no provable repo gets `none` plus the concrete reason.  Nothing is
  invented to make the numbers look better.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.lesson_650m_pipeline import API, get_json  # noqa: E402

DATA = ROOT / "brain" / "data"
MANUAL = DATA / "empire_batch_650m_manual.json"
ALIASES = DATA / "empire_batch_650m_aliases.json"

# num -> (slug or None, kind/evidence, note)
DECISIONS: dict[int, tuple[str | None, str, str]] = {
    15: ("jendrikseipp/vulture", "exact-name", "Find dead Python code; author jendrikseipp"),
    29: (None, "none", "python-devtools/devtools is 404; the candidates are Nuxt/Chrome "
                       "tooling, not the Python devtools project — left unresolved"),
    35: (None, "none", "openpyxl moved off GitHub (now on Heptapod); GitHub copies are "
                       "stale forks, so no upstream repo is integrated"),
    47: (None, "none", "digipolisgent/borer is 404 and 'Borer' is ambiguous (Scala CBOR "
                       "lib vs reverse-engineering tool) — left unresolved"),
    48: ("bealdav/odslib-python", "label-mapped", "auto-export of code.google.com/p/odslib-python"),
    55: ("matthewwardrop/formulaic", "exact-name", "Wilkinson formulas for Python"),
    58: ("Corey-Bryant/researchpy", "exact-name", "ResearchPy source"),
    61: (None, "none", "no repo named zeman; the only results are unrelated malware-lookalike "
                       "pages — left unresolved"),
    84: ("shichence/AutoInt", "exact-name", "official AutoInt paper implementation"),
    112: (None, "none", "loops-so org has no SDK repo matching loops-nodejs-sdk"),
    294: (None, "none", "foot's upstream lives on Codeberg; DNKL/foot is 404 on GitHub"),
    358: ("weaviate/typescript-client", "moved", "official TypeScript client (org listing)"),
    372: ("Yelp/py_zipkin", "moved", "openzipkin hosts no Python client; py_zipkin is the "
                                    "tracer wired into the Zipkin docs"),
    399: (None, "none", "socat upstream is not on GitHub (upstream is www.dest-unreach.org); "
                        "craSH/wuseman is a wrong URL"),
    424: (None, "none", "WPScan's database ships inside wpscanteam/wpscan; there is no "
                        "separate db repo"),
    450: ("paypal/PayPal-TypeScript-Server-SDK", "moved", "PayPal-node-SDK was retired; the "
                                                         "unified Node/TS server SDK is this repo"),
    451: ("paypal/PayPal-Python-Server-SDK", "moved", "Checkout-Python-SDK was retired; the "
                                                     "unified Python server SDK replaces it"),
    484: ("messagebird/go-rest-api", "exact-name", "MessageBird REST API for Go"),
    505: ("appwrite/sdk-for-web", "moved", "Appwrite's JavaScript/Web SDK repo"),
    512: ("prisma/prisma-client-extensions", "moved", "Accelerate ships as a client extension "
                                                     "inside this repo"),
    541: (None, "none", "Crafty Controller moved to GitLab (gitlab.com/crafty-controller)"),
    569: ("dzharii/awesome-typescript", "exact-name", "5.1k-star TypeScript resource list"),
    573: ("batoreh/awesome-ux", "exact-name", "curated UX list"),
    575: (None, "none", "no repo literally named awesome-mobile; candidates are different "
                        "topics (mobile security / mobile web) — left unresolved"),
    585: ("DolbyIO/awesome-audio", "exact-name", "audio technology resource list"),
    587: ("rogersilvasouza/awesome-photography", "exact-name", "photography learning list"),
    590: (None, "none", "no repo literally named awesome-3d; candidates are sub-topics "
                        "(Gaussian splatting / printing / reconstruction) — left unresolved"),
    593: ("simsieg/awesome-maps", "exact-name", "collection of great online maps"),
    594: (None, "none", "luka2chat/awesome-geo is Generative Engine Optimization, not "
                        "geospatial — left unresolved"),
    600: ("ps-micro/awesome-ros", "exact-name", "ROS robotics resource list"),
    601: ("janesmae/awesome-drones", "exact-name", "drone resource list"),
    604: ("erikgahner/awesome-statistics", "exact-name", "statistics material collection"),
    613: ("Danielskry/Awesome-RAG", "label-mapped", "the URL was a typo (Bawesome-RAG); this "
                                                   "is the 1.4k-star RAG list the label names"),
    614: ("ever-works/awesome-vector-databases", "exact-name", "vector database list"),
    618: ("JamzyWang/awesome-redis", "exact-name", "redis ecosystem list"),
    631: ("paul-schaaf/awesome-solana", "exact-name", "Solana resource list"),
    632: ("Lucas-Kohorst/awesome-defi", "exact-name", "DeFi applications/AMM list"),
    633: ("awelist/awesome-finance", "exact-name", "finance tools/data/list collection"),
    635: ("zachary/awesome-ecommerce", "exact-name", "open-source ecommerce projects"),
    637: (None, "none", "no credible awesome-erp list exists on GitHub (only list-farm or "
                        "ERPNext-specific repos) — left unresolved"),
    638: ("lusfern/awesome-education", "exact-name", "education discounts/programmes list"),
    639: ("kakoni/awesome-healthcare", "exact-name", "4.1k-star open-source healthcare list"),
    641: ("stevematthew/awesome-climate-change", "label-mapped", "nearest general climate "
                                                                "list; exact-name repo does not exist"),
    642: ("bpetit/awesome-energy", "exact-name", "energy publications list"),
    644: ("unseen1980/awesome-travel", "exact-name", "travel app building list"),
    645: ("AtomScott/awesome-sports-analytics", "label-mapped", "nearest sports list; no "
                                                               "awesome-sports repo exists"),
    646: ("abordage/awesome-fitness", "exact-name", "fitness apps/wearables list"),
    648: ("Vuizur/awesome-language-learning", "exact-name", "language learning projects list"),
}


def main() -> int:
    alias_payload = json.loads(ALIASES.read_text(encoding="utf-8"))
    rows = alias_payload["rows"]
    labels = json.loads((DATA / "empire_batch_650m_labels.json").read_text(encoding="utf-8"))

    out: dict[str, dict] = {}
    accepted = rejected = 0
    for num, (slug, kind, note) in sorted(DECISIONS.items()):
        key = str(num)
        listed = rows[key]["listed"]
        if slug is None:
            out[key] = {"listed_as": listed, "slug": "", "kind": "none",
                        "reason": note, "evidence": "api.github.com + org listing"}
            rejected += 1
            # keep the pipeline file in sync so dedupe/status tell the truth
            rows[key] = {"slug": "", "how": "none", "listed": listed, "evidence": note}
            continue
        data = get_json(f"{API}/repos/{slug}")
        if not data:
            out[key] = {"listed_as": listed, "slug": "", "kind": "none",
                        "reason": f"candidate {slug} did not verify in this run ({note})",
                        "evidence": "api.github.com"}
            rows[key] = {"slug": "", "how": "none", "listed": listed,
                         "evidence": "candidate failed verification"}
            rejected += 1
            continue
        full = data.get("full_name") or slug
        out[key] = {
            "listed_as": listed,
            "slug": full,
            "kind": kind,
            "label": labels.get(key, ""),
            "license": (data.get("license") or {}).get("spdx_id") or "NOASSERTION",
            "size_kb": int(data.get("size") or 0),
            "archived": bool(data.get("archived")),
            "stars": int(data.get("stargazers_count") or 0),
            "default_branch": data.get("default_branch") or "main",
            "description": (data.get("description") or "")[:200],
            "note": note,
            "evidence": "api.github.com 200 (this run)",
        }
        rows[key] = {"slug": full, "how": "alias", "listed": listed,
                     "evidence": f"{kind}: {note}"}
        accepted += 1

    MANUAL.write_text(json.dumps({
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "batch": "650m",
        "note": "hand-verified resolutions; every accepted slug re-fetched from api.github.com",
        "counts": {"accepted": accepted, "unresolved": rejected},
        "rows": out,
    }, indent=1, ensure_ascii=False), encoding="utf-8")

    alias_payload["counts"] = {}
    for v in rows.values():
        alias_payload["counts"][v["how"]] = alias_payload["counts"].get(v["how"], 0) + 1
    ALIASES.write_text(json.dumps(alias_payload, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"accepted {accepted} · unresolved {rejected}")
    print("alias counts:", alias_payload["counts"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
