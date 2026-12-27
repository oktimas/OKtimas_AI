# -*- coding: utf-8 -*-
"""Netlify CMS — Batch 14, repo #114 (netlify/netlify-cms).

Upstream: https://github.com/netlify/netlify-cms · License: **MIT**
(audit `brain/data/batch14_license_check.jsonl`). Netlify CMS aaj **Decap CMS**
ke naam se jaana jata hai (#86) — same format (`admin/config.yml` + Markdown
front matter) aur same shared reader (`brain/cms_content.py`), is liye yahan
duplicate code nahi.

Integration style: **local git-based CMS reader**. Ops: `probe`, `config`,
`content`, `summary` (read-only, network zero).
"""
import os

from brain import cms_content
from brain.repo_local_engine import (local_plan, local_tools)

REPO = "https://github.com/netlify/netlify-cms"
LICENSE = "MIT"
CLONE_PATH = "D:/OKTIMAS_REPOS/netlify__netlify-cms"


def _probe(spec=None, root="", **kw):
    target = root or os.path.expanduser("~")
    cfg = cms_content.find_config(target)
    return {"ok": bool(cfg), "root": target, "config": cfg,
            "looked": cms_content.CONFIG_PATHS}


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
            "collections": cms_content.collections_from(config)}


def _content(spec=None, root="", limit=50, **kw):
    return cms_content.scan_content(root or os.path.expanduser("~"), limit=limit)


def _summary(spec=None, root="", **kw):
    return cms_content.summarize(cms_content.scan_content(
        root or os.path.expanduser("~"), limit=0))


SERVICE = {
    "name": "netlify_cms",
    "kind": "local",
    "upstream": REPO,
    "license": LICENSE,
    "docs": REPO + "#readme",
    "auth": "none",
    "base_url": "file://" + os.path.expanduser("~"),
    "data_paths": ["<site>/admin/config.yml"],
    "operations": {
        "probe": {"kind": "probe", "write": False,
                  "desc": "Site repo me admin/config.yml dhoondo."},
        "config": {"kind": "read_text", "write": False,
                   "desc": "Collections/backend batao."},
        "content": {"kind": "read_text", "write": False,
                    "desc": "Entries + drafts."},
        "summary": {"kind": "read_text", "write": False,
                    "desc": "Sirf counts."},
    },
    "_handlers": {"probe": _probe, "config": _config, "content": _content,
                  "summary": _summary},
}


def info():
    return {"number": 114, "name": "Netlify CMS", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH, "kind": "local",
            "auth": "none", "base_url": SERVICE["base_url"],
            "docs": SERVICE["docs"], "data_paths": SERVICE["data_paths"],
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False,
            "shared_code": "brain/cms_content.py (same as Decap CMS #86)",
            "how": "shared git-based CMS reader: config + markdown front matter"}


def plan():
    return local_plan(SERVICE)


def request_plan(action, **kwargs):
    from brain.repo_local_engine import dry_run
    return dry_run(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    from brain.repo_local_engine import call_approved
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = local_tools("netlify_cms", SERVICE, info=info)
