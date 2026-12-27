# -*- coding: utf-8 -*-
"""Decap CMS — Batch 14, repo #86 (decaporg/decap-cms).

Upstream: https://github.com/decaporg/decap-cms · License: **MIT**
(audit `brain/data/batch14_license_check.jsonl`).

Integration style: **local git-based CMS reader** (shared engine
`brain/cms_content.py`). Decap CMS koi server nahi chalata — iska content
aap ke repo ki Markdown/YAML files aur `admin/config.yml` hoti hain. Ye adapter
wahi local surface padhta hai: collections, entries, drafts — network zero.

Ops: `probe` · `config` · `content` · `summary` (read-only).
"""
import os

from brain import cms_content
from brain.repo_local_engine import (local_plan, local_tools)

REPO = "https://github.com/decaporg/decap-cms"
LICENSE = "MIT"
CLONE_PATH = "D:/OKTIMAS_REPOS/decaporg__decap-cms"


def _probe(spec=None, root="", **kw):
    target = root or os.path.expanduser("~")
    cfg = cms_content.find_config(target)
    return {"ok": bool(cfg), "root": target, "config": cfg,
            "looked": cms_content.CONFIG_PATHS,
            "note": "Decap CMS ka config aksar `admin/config.yml` hota hai; "
                    "root = aap ki site repo ka path."}


def _config(spec=None, root="", **kw):
    target = root or os.path.expanduser("~")
    cfg = cms_content.find_config(target)
    if not cfg:
        return {"ok": False, "reason": "config_not_found", "root": target,
                "looked": cms_content.CONFIG_PATHS}
    try:
        with open(cfg, encoding="utf-8", errors="replace") as fh:
            config = cms_content.parse_config(fh.read(200_000))
    except OSError as exc:
        return {"ok": False, "error": str(exc)}
    return {"ok": True, "config": cfg,
            "backend": config.get("backend") or {},
            "media_folder": config.get("media_folder") or "",
            "local_backend": config.get("local_backend"),
            "collections": cms_content.collections_from(config)}


def _content(spec=None, root="", limit=50, **kw):
    target = root or os.path.expanduser("~")
    return cms_content.scan_content(target, limit=limit)


def _summary(spec=None, root="", **kw):
    return cms_content.summarize(cms_content.scan_content(
        root or os.path.expanduser("~"), limit=0))


SERVICE = {
    "name": "decap_cms",
    "kind": "local",
    "upstream": REPO,
    "license": LICENSE,
    "docs": "https://decapcms.org/docs/",
    "auth": "none",
    "base_url": "file://" + os.path.expanduser("~"),
    "data_paths": ["<site>/admin/config.yml"],
    "operations": {
        "probe": {"kind": "probe", "write": False,
                  "desc": "Site repo me admin/config.yml dhoondo."},
        "config": {"kind": "read_text", "write": False,
                   "desc": "Collections/backend/media_folder batao."},
        "content": {"kind": "read_text", "write": False,
                    "desc": "Har collection ke entries + drafts."},
        "summary": {"kind": "read_text", "write": False,
                    "desc": "Sirf counts (total entries/drafts)."},
    },
    "_handlers": {"probe": _probe, "config": _config, "content": _content,
                  "summary": _summary},
}


def info():
    return {"number": 86, "name": "Decap CMS", "repo": REPO, "license": LICENSE,
            "clone_path": CLONE_PATH, "kind": "local", "auth": "none",
            "base_url": SERVICE["base_url"], "docs": SERVICE["docs"],
            "data_paths": SERVICE["data_paths"], "approval_required": True,
            "no_implicit_network": True, "upstream_code_copied": False,
            "how": "shared git-based CMS reader (brain/cms_content.py): "
                   "config + markdown front matter"}


def plan():
    return local_plan(SERVICE)


def request_plan(action, **kwargs):
    from brain.repo_local_engine import dry_run
    return dry_run(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    from brain.repo_local_engine import call_approved
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = local_tools("decap_cms", SERVICE, info=info)
