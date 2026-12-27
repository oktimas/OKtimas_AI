"""Probe every plausible upstream for the 4 unresolved 650j rows.

Only a real 200 is recorded. A row that resolves nowhere is reported as `none`.
"""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def token() -> str:
    for line in (ROOT / ".env").read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.startswith("GITHUB_TOKEN="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


TOK = token()

CANDIDATES = {
    17: ["onnx/onnxscript", "onnx/onnx", "microsoft/onnxruntime",
         "microsoft/onnxruntime-training", "onnx/onnx-tensorrt"],
    95: ["OpenRouterTeam/openrouter", "OpenRouterTeam/openrouter-examples",
         "OpenRouterTeam/openrouter-runner", "OpenRouterTeam/typescript-sdk"],
    421: ["paypal/paypal-server-sdk", "paypal/PayPal-REST-API-SDK",
          "paypal/paypal-checkout-sdk", "paypal/PayPal-Java-SDK",
          "paypal/paypalhttp_python"],
    553: ["orthanc/orthanc", "orthanc-foundation/orthanc", "jodogne/Orthanc",
          "orthanc-server/orthanc-plugins", "orthanc-server/orthanc-documentation"],
}


def lookup(slug: str) -> dict | None:
    req = urllib.request.Request(
        "https://api.github.com/repos/" + slug,
        headers={"Accept": "application/vnd.github+json",
                 "User-Agent": "oktimas-repo-sync",
                 **({"Authorization": "Bearer " + TOK} if TOK else {})})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.load(r)
            return {"slug": d["full_name"],
                    "license": (d.get("license") or {}).get("spdx_id") or "NOASSERTION",
                    "size_kb": int(d.get("size") or 0),
                    "archived": bool(d.get("archived")),
                    "default_branch": d.get("default_branch") or "main",
                    "stars": int(d.get("stargazers_count") or 0),
                    "language": d.get("language") or "",
                    "description": (d.get("description") or "")[:300]}
    except urllib.error.HTTPError as exc:
        print(f"    {slug:45s} HTTP {exc.code}")
        return None
    except Exception as exc:  # noqa: BLE001
        print(f"    {slug:45s} ERR {exc}")
        return None


def main() -> int:
    found = {}
    for num, cands in CANDIDATES.items():
        print(f"row {num}:")
        for c in cands:
            got = lookup(c)
            if got:
                print(f"    {c:45s} 200 -> {got['slug']} ({got['stars']}*)")
                found[num] = got
                break
        if num not in found:
            print(f"    -> none verifiable")
    out = ROOT / "brain" / "data" / "empire_batch_650j_alias_probe.json"
    out.write_text(json.dumps({str(k): v for k, v in found.items()}, indent=1), encoding="utf-8")
    print(f"resolved {len(found)}/4 -> {out.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
