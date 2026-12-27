# -*- coding: utf-8 -*-
"""Generate repo500 adapters+tests for cloned 500-list repos (T: target).

Plugin-catalog style (same as repo911 batch-3): read-only clone scan,
approval-gated, no upstream code copied. Resumable (skips existing).
"""
import glob
import json
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRAIN = os.path.join(HERE, "brain")
TESTS = os.path.join(HERE, "tests")
D = "T:/OKTIMAS_REPOS"
LIST = os.path.join(HERE, "docs", "repo_queue_parts", "batch_500_list_2026-12-24.txt")
STATUS = os.path.join(HERE, "docs", "repo_queue_parts", "batch_500_clone_status_2026-12-24.txt")

num_to_slug = {}
for line in open(LIST, encoding="utf-8"):
    m = re.search(r"github\.com/([^/\s]+)/([^/\s#?]+)", line)
    if m:
        slug = (m.group(1) + "/" + m.group(2)).rstrip("/")
        if slug.lower() not in {v[1].lower() for v in num_to_slug.values()}:
            num_to_slug[len(num_to_slug) + 1] = (slug, slug.replace("/", "__"))

cloned = set()
if os.path.isfile(STATUS):
    for line in open(STATUS, encoding="utf-8"):
        m = re.match(r"OK (\S+)", line.strip())
        if m:
            cloned.add(m.group(1))
print("cloned OK in status:", len(cloned))

def scan_license(slug_dir):
    for pat in ("LICENSE*", "COPYING*", "license*"):
        for f in glob.glob(os.path.join(slug_dir, pat))[:2]:
            try:
                head = open(f, encoding="utf-8", errors="ignore").read(600)
            except OSError:
                continue
            low = head.lower()
            if "apache license" in low: return "Apache-2.0"
            if "mit license" in low or "permission is hereby granted, free of charge" in low: return "MIT"
            if "gnu affero" in low: return "AGPL-3.0"
            if "gnu lesser" in low: return "LGPL"
            if "gnu general public" in low: return "GPL-3.0"
            if "mozilla public" in low: return "MPL-2.0"
            if "bsd " in low or "redistribution and use in source" in low: return "BSD"
            if "creative commons" in low: return "CC-BY"
    return "UNKNOWN"

def short_name(slug):
    return re.sub(r"[^a-z0-9_]+", "_", slug.split("/")[1].lower()).strip("_")[:40] or "repo"

HEADER = '''"""{title} adapter — 500-list # {num} (cloned 2026-12-24, T:).

Upstream: {slug} ({license}, license verified from cloned LICENSE file,
T:/OKTIMAS_REPOS/{dir}). {lic_note}.
Mode: approval-gated plugin-catalog adapter (repo911 batch-3 pattern).
Clone scan LOCAL read-only hai (Tier 0); koi upstream code copy nahi,
koi implicit LLM/API call nahi.
"""
import glob as _glob
import os

REPO = 'https://github.com/{slug}'
LICENSE = '{license}'
CLONE_PATH = 'T:/OKTIMAS_REPOS/{dir}'


def info():
    return {{
        'batch': 'repo500', 'number': {num}, 'name': '{short}',
        'repo': REPO, 'license': LICENSE,
        'clone_path': CLONE_PATH, 'clone_present': os.path.isdir(CLONE_PATH),
        'style': 'plugin-catalog',
        'native_tools': ['repo500_{num}_{short}_info', 'repo500_{num}_{short}_catalog'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }}


def _catalog():
    if not os.path.isdir(CLONE_PATH):
        raise RuntimeError('clone not found at ' + CLONE_PATH)
    py_files, readme = 0, None
    for pat in ('*.py', '*/*.py', '**/*.py'):
        py_files += len(_glob.glob(os.path.join(CLONE_PATH, pat), recursive=('**' in pat)))
    for cand in ('README.md', 'readme.md', 'README.MD', 'README.rst'):
        rp = os.path.join(CLONE_PATH, cand)
        if os.path.isfile(rp):
            readme = rp
            break
    pkg = os.path.isfile(os.path.join(CLONE_PATH, 'package.json'))
    return {{'py_files': py_files, 'has_node_pkg': pkg,
            'readme_present': readme is not None,
            'readme_bytes': os.path.getsize(readme) if readme else 0}}


def catalog_approved(*, approved):
    if not approved:
        raise PermissionError('explicit approved=true required; no scan performed')
    return _catalog()


def tool_catalog(**kwargs):
    try:
        return {{'ok': True, 'result': catalog_approved(**kwargs)}}
    except Exception as exc:
        return {{'ok': False, 'error': str(exc)}}


def tool_info():
    return info()
'''

TEST = '''import unittest
from brain.repo500_{num}_{short} import info, tool_catalog


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], {num})
        self.assertIn('{lic_frag}', x['license'])
        self.assertTrue(x['approval_required'])

    def test_no_catalog_without_approval(self):
        x = tool_catalog(approved=False)
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_catalog_reads_clone(self):
        x = tool_catalog(approved=True)
        self.assertTrue(x['ok'], x.get('error'))
        self.assertIn('py_files', x['result'])


if __name__ == '__main__':
    unittest.main()
'''

# skip already-integrated slugs from queue (dup-check, nextcloud lesson)
queue_repos = set()
try:
    for e in json.load(open(os.path.join(HERE, "docs", "oktimas_repo_queue.json"), encoding="utf-8")):
        r = (e.get("repo") or "")
        if "github.com/" in r: r = r.split("github.com/")[1]
        if r: queue_repos.add(r.strip("/").lower())
except OSError:
    pass

existing = {os.path.basename(p) for p in glob.glob(os.path.join(BRAIN, "repo500_*.py"))}
generated = 0
for num in sorted(num_to_slug):
    slug, dirname = num_to_slug[num]
    if dirname not in cloned:
        continue
    if not os.path.isdir(os.path.join(D, dirname)):
        continue
    short = short_name(slug)
    fname = "repo500_%d_%s.py" % (num, short)
    if fname in existing:
        continue
    lic = scan_license(os.path.join(D, dirname))
    lic_note = ("copyleft: adapter-only, no upstream code copied"
                if lic in ("GPL-3.0", "LGPL", "AGPL-3.0", "MPL-2.0") else "compatible")
    with open(os.path.join(BRAIN, fname), "w", encoding="utf-8") as f:
        f.write(HEADER.format(title=slug, num=num, slug=slug, dir=dirname,
                              license=lic, lic_note=lic_note, short=short))
    with open(os.path.join(TESTS, "test_repo500_%d_%s.py" % (num, short)), "w", encoding="utf-8") as f:
        f.write(TEST.format(num=num, short=short, lic_frag=lic.split("-")[0]))
    print("#%d %s lic=%s" % (num, slug, lic))
    generated += 1
print("generated:", generated)
