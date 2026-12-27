# -*- coding: utf-8 -*-
"""Generate a native adapter from a repo's own OpenAPI/Swagger spec.

Kyun
    Jahan repo khud `openapi.json` / `swagger.yaml` ship karta hai, wahan
    endpoints "yaad" karne ki zaroorat nahi — spec authoritative hai. Ye
    generator us spec se `brain/repo14_NNN_<slug>.py` banata hai (repo
    conventions ke mutabiq: SERVICE + info/plan/request_plan/call + TOOLS).

Safety / honesty
    * sirf woh endpoints liye jate hain jo spec me **hain**
    * auth spec ke `securitySchemes` se nikalta hai; na mile to "none" aur
      docstring me saaf likha jata hai
    * base_url spec ke `servers[0].url` se; na mile to instance placeholder
    * likhne wale verbs `write: True` (engine + tests dono verify karte hain)
    * licence audit file se; unverified ho to docstring me warning

Usage
  python scripts/gen_repo14_from_spec.py --check
  python scripts/gen_repo14_from_spec.py
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

OPENAPI = os.path.join(ROOT, "docs", "repo14_openapi_2026-12-10.json")
AUDIT = os.path.join(ROOT, "brain", "data", "batch14_license_check.jsonl")
BRAIN = os.path.join(ROOT, "brain")
HTTP_METHODS = ("get", "post", "put", "patch", "delete")
MAX_ENDPOINTS = 24


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:  # noqa: BLE001
        return default


def parse_spec_file(path):
    text = ""
    with open(path, encoding="utf-8", errors="replace") as fh:
        text = fh.read(3_000_000)
    if path.endswith((".yaml", ".yml")):
        import yaml  # type: ignore
        return yaml.safe_load(text)
    return json.loads(text)


def slug_for(repo, num):
    base = repo.split("/")[-1].lower()
    base = re.sub(r"[^a-z0-9]+", "_", base).strip("_")
    return "%03d_%s" % (num, base), base


def pick_endpoints(spec):
    """Read endpoints pehle, phir gated writes — spec ke andar se hi."""
    paths = spec.get("paths") or {}
    reads, writes = [], []
    for raw_path, ops in paths.items():
        if not isinstance(ops, dict):
            continue
        for method, body in ops.items():
            low = method.lower()
            if low not in HTTP_METHODS:
                continue
            item = {"method": method.upper(), "path": raw_path,
                    "write": low != "get",
                    "summary": ((body or {}).get("summary") or "")[:70]
                    if isinstance(body, dict) else ""}
            (writes if item["write"] else reads).append(item)
    return reads[: MAX_ENDPOINTS - 6] + writes[:6]


def action_name(item, used):
    path = item["path"].strip("/").replace("/", "_")
    path = re.sub(r"[{}]", "", path)
    path = re.sub(r"[^a-zA-Z0-9_]+", "_", path).strip("_").lower() or "root"
    name = ("%s_%s" % (item["method"].lower(), path))[:48]
    if name in used:
        i = 2
        while ("%s_%d" % (name, i)) in used:
            i += 1
        name = "%s_%d" % (name, i)
    used.add(name)
    return name


def auth_from_spec(spec):
    schemes = (((spec.get("components") or {}).get("securitySchemes")) or
               (spec.get("securityDefinitions") or {}))
    for _name, scheme in (schemes or {}).items():
        if not isinstance(scheme, dict):
            continue
        typ = (scheme.get("type") or "").lower()
        if typ == "http":
            return "bearer", scheme.get("scheme") or "bearer"
        if typ == "apikey":
            return "header", scheme.get("name") or "X-API-Key"
        if typ == "oauth2":
            return "bearer", "oauth2"
        if typ == "basic":
            return "basic", "basic"
    return "none", ""


def base_url_from_spec(spec, port_hint=""):
    servers = spec.get("servers") or []
    if servers and isinstance(servers[0], dict):
        url = servers[0].get("url") or ""
        url = re.sub(r"\{[^}]+\}", "", url).rstrip("/")
        if url:
            return url
    host = spec.get("host")
    if host:
        scheme = (spec.get("schemes") or ["https"])[0]
        base = spec.get("basePath") or ""
        return "%s://%s%s" % (scheme, host, base)
    if port_hint:
        return "http://localhost:%s" % port_hint
    return "http://localhost:8080"


def local_licence(root):
    """Clone ke andar LICENSE file dhoondo (root, phir shallow walk)."""
    from brain.license_detect import classify_file
    names = ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING", "LICENCE",
             "LICENSE.rst", "LICENSE-MIT", "LICENSE-APACHE")
    for name in names:
        path = os.path.join(root, name)
        if os.path.isfile(path):
            spdx = classify_file(path)
            if spdx:
                return spdx, name
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames
                       if d not in {".git", "node_modules", "vendor", "dist"}]
        if dirpath.count(os.sep) - root.count(os.sep) > 2:
            dirnames[:] = []
            continue
        for name in filenames:
            if name.upper().startswith(("LICENSE", "COPYING", "LICENCE")):
                spdx = classify_file(os.path.join(dirpath, name))
                if spdx:
                    return spdx, os.path.relpath(os.path.join(dirpath, name), root)
    return "", ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--force", action="store_true",
                    help="pehle se generated adapter ko dobara likho")
    args = ap.parse_args()

    rows = load_json(OPENAPI, [])
    audit = {}
    if os.path.exists(AUDIT):
        for line in open(AUDIT, encoding="utf-8"):
            line = line.strip()
            if line:
                rec = json.loads(line)
                audit[rec["num"]] = rec
    existing = {name.split("_")[1] for name in os.listdir(BRAIN)
                if re.match(r"^repo14_\d{3}_", name)}

    made = []
    for row in rows:
        if not row.get("specs"):
            continue
        num = row["num"]
        target_path = os.path.join(BRAIN, "repo14_%s.py" % slug_for(row["repo"], num)[0])
        if os.path.exists(target_path):
            try:
                with open(target_path, encoding="utf-8") as fh:
                    head = fh.read(2000)
            except OSError:
                head = ""
            if "GENERATED_FROM_SPEC" not in head:
                print("skip %3d %s (human-written adapter — chheda nahi)"
                      % (num, row["repo"]))
                continue
            if not args.force:
                print("skip %3d %s (adapter already exists)" % (num, row["repo"]))
                continue
        best = max(row["specs"], key=lambda s: s["endpoints"])
        spec_path = os.path.join(row["root"], best["file"])
        try:
            spec = parse_spec_file(spec_path)
        except Exception as exc:  # noqa: BLE001
            print("skip %3d %s (spec parse: %s)" % (num, row["repo"], exc))
            continue
        endpoints = pick_endpoints(spec)
        if len(endpoints) < 3:
            print("skip %3d %s (only %d endpoints)" % (num, row["repo"],
                                                       len(endpoints)))
            continue
        module_stem, slug = slug_for(row["repo"], num)
        auth, detail = auth_from_spec(spec)
        ports = row.get("ports") or []
        port_hint = str(ports[0]["host"]) if ports else ""
        base_url = base_url_from_spec(spec, port_hint)
        audited = audit.get(num) or {}
        licence = audited.get("spdx") or ""
        licence_note_extra = ""
        if licence in ("", "unknown"):
            local_spdx, local_file = local_licence(row["root"])
            if local_spdx:
                licence = local_spdx
                licence_note_extra = (" (clone ke `%s` se detect kiya, "
                                      "2026-12-10)" % local_file)
            else:
                licence = "unverified"
                licence_note_extra = (" — audit aur clone dono me licence file "
                                      "nahi mili; clean-room client, koi code "
                                      "copy nahi")
        elif licence in ("no_license_file", "unrecognised"):
            # audit ne file nahi payi — magar clone me ho sakti hai (monorepo)
            local_spdx, local_file = local_licence(row["root"])
            if local_spdx:
                licence = local_spdx
                licence_note_extra = (" (clone ke `%s` se detect kiya; remote "
                                      "probe me `%s` tha — 2026-12-10)"
                                      % (local_file, audited.get("spdx")))
            else:
                licence_note_extra = (" — upstream me licence file nahi mili "
                                      "(audit: %s); clean-room client, koi code "
                                      "copy nahi" % audited.get("spdx"))
        used = set()
        ep_lines = []
        for item in endpoints:
            name = action_name(item, used)
            entry = '        "%s": {"method": "%s", "path": "%s"%s},' % (
                name, item["method"], item["path"],
                ', "write": True' if item["write"] else "")
            ep_lines.append(entry)
        service = "\n".join([
            "SERVICE = {",
            '    "name": "%s",' % slug,
            '    "upstream": REPO,',
            '    "license": LICENSE,',
            '    "docs": DOCS,',
            '    "auth": "%s",' % auth,
            ('    "auth_header": "%s",' % detail) if auth == "header" else "",
            '    "base_url": "%s",' % base_url,
            '    "endpoints": {',
        ] + ep_lines + ["    },", "}"])
        service = re.sub(r"\n\n+", "\n", service)

        code = '''# -*- coding: utf-8 -*-
"""%(name)s — Batch 14, repo #%(num)d (%(repo)s).

GENERATED_FROM_SPEC — is file ko `scripts/gen_repo14_from_spec.py` banata hai;
haath se likhe adapters ke upar ye script nahi likhti (marker check hota hai).

Upstream: https://github.com/%(repo)s  ·  License: **%(license)s**
%(licence_note)s

Integration style: **REST**, generated from the repo ke apne spec se — koi path
guess nahi kiya gaya. Evidence: `%(spec_file)s` (inside the clone) —
%(endpoints)d endpoints me se %(taken)d liye gaye (reads pehle, phir gated writes).

Auth: spec ke securitySchemes se -> **%(auth)s**%(auth_detail)s
Base URL: spec ke `servers` se -> `%(base_url)s`
(apne instance ka URL `base_url` param se override kar sakte hain)

Network: sirf `approved=True` par. Koi upstream code copy nahi.
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/%(repo)s"
LICENSE = "%(license)s"
DOCS = REPO + "#readme"
CLONE_PATH = r"%(clone_path)s"
SPEC_EVIDENCE = "%(spec_file)s"

%(service)s


def info():
    return {"number": %(num)d, "name": "%(name)s", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH, "kind": "rest",
            "auth": SERVICE["auth"], "base_url": SERVICE["base_url"],
            "docs": DOCS, "spec_evidence": SPEC_EVIDENCE,
            "endpoints_from_spec": %(taken)d,
            "generated_from": "repo's own OpenAPI spec (2026-12-10)",
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False}


def plan():
    return service_plan(SERVICE)


def request_plan(action, **kwargs):
    return build_request(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = service_tools("%(slug)s", SERVICE, info=info)
''' % {
            "name": row["repo"].split("/")[-1],
            "num": num,
            "repo": row["repo"],
            "license": licence,
            "licence_note": ("" if licence != "unverified"
                             else "(audit me licence verify nahi hui — "
                                  "clean-room client, koi code copy nahi)"),
            "spec_file": best["file"],
            "endpoints": best["endpoints"],
            "taken": len(endpoints),
            "auth": auth,
            "auth_detail": (' (header: %s)' % detail) if auth == "header" else "",
            "base_url": base_url,
            "clone_path": row["root"],
            "service": service,
            "slug": slug,
        }
        target = os.path.join(BRAIN, "repo14_%s.py" % module_stem)
        if args.check:
            made.append(target)
            print("would write %s (%d endpoints)" % (target, len(endpoints)))
            continue
        with open(target, "w", encoding="utf-8") as fh:
            fh.write(code)
        made.append(target)
        print("wrote %s  (%d endpoints, auth=%s)" % (target, len(endpoints), auth))

    print("generated: %d" % len(made))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
