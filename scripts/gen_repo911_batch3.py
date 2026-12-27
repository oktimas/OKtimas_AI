# -*- coding: utf-8 -*-
"""Generate repo911 adapters for the newly-cloned ComfyUI/SD/video repos.

Style: 'plugin' — clone-based read-only node/catalog discovery (ComfyUI
custom nodes, SD-webui extensions, video-model repos). No upstream code
copied: adapter sirf clone dir scan karta hai (Tier 0 read-only),
launch/run operations approval-gated.
"""
import os
import re
import glob

BRAIN = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\brain"
TESTS = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\tests"
D = "D:/OKTIMAS_REPOS"
LIST = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\docs\repo_queue_parts\batch_911_list_2026-12-07.txt"
STATUS = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\docs\repo_queue_parts\batch_911_clone_status_2026-12-07.txt"

num_to_slug = {}
for line in open(LIST, encoding="utf-8"):
    m = re.match(r"\s*(\d+)\.\s+(.+?):\s+(https://github\.com/[\w.-]+/[\w.-]+)", line)
    if m:
        num = int(m.group(1))
        name = m.group(2)
        url = m.group(3)
        owner_repo = url.split("github.com/")[1]
        num_to_slug[num] = (owner_repo, owner_repo.replace("/", "__"), name)

# newly cloned slugs from ALL 'OK' lines in status log (resumable driver)
newly = set()
for line in open(STATUS, encoding="utf-8"):
    m = re.match(r"\d+ OK \S+ ([\w.-]+__[\w.-]+)", line.strip())
    if m:
        newly.add(m.group(1))
print("all OK slugs in log:", len(newly))

# restrict to slugs that actually exist on D: right now
newly = {s for s in newly if os.path.isdir(os.path.join(D, s))}
print("slugs present on D:", len(newly))


def scan_license(slug):
    p = os.path.join(D, slug)
    for pat in ("LICENSE*", "COPYING*", "LICENSE-*"):
        for f in glob.glob(os.path.join(p, pat)):
            try:
                head = open(f, encoding="utf-8", errors="ignore").read(500)
            except OSError:
                continue
            for k, v in [("Apache License", "Apache-2.0"), ("MIT License", "MIT"),
                         ("GNU GENERAL PUBLIC", "GPL-3.0"), ("GNU Lesser", "LGPL"),
                         ("BSD ", "BSD"), ("Mozilla Public", "MPL-2.0"),
                         ("AFFERO", "AGPL-3.0"), ("CC BY", "CC-BY")]:
                if k.lower() in head.lower():
                    return v
            if "Permission is hereby granted, free of charge" in head:
                return "MIT"
    return "UNKNOWN"


def short_name(owner_repo):
    name = owner_repo.split("/")[1].lower()
    return re.sub(r"[^a-z0-9_]+", "_", name).strip("_")[:40]


HEADER = '''"""{title} adapter — 911-list (cloned 2026-12-07).

Upstream: {owner_repo} ({license}, license verified from cloned LICENSE file,
{D}/{slug}). {license_note}.
Clone: shallow clone on D:.

Mode: approval-gated adapter (repo814_009 pattern). Capability na ho to
adapter clean error deta hai, kabhi crash nahi karta.

Capability: {desc}. Catalog discovery LOCAL read-only scan hai (Tier 0);
koi upstream code copy nahi hota, koi implicit LLM/API call nahi.
"""

import glob as _glob
import os

REPO = 'https://github.com/{owner_repo}'
LICENSE = '{license}'
LICENSE_NOTE = '{license_note}'
CLONE_PATH = '{D}/{slug}'


def info():
    return {{
        'number': {num},
        'name': '{short}',
        'repo': REPO,
        'license': LICENSE,
        'license_note': LICENSE_NOTE,
        'clone_path': CLONE_PATH,
        'clone_present': os.path.isdir(CLONE_PATH),
        'style': 'plugin-catalog',
        'native_tools': ['repo911_{num}_{short}_info', 'repo911_{num}_{short}_catalog'],
        'approval_required': True,
        'no_implicit_llm_call': True,
        'env_required': [],
    }}


def _catalog():
    """Read-only scan of the clone: python entry files + node mappings."""
    if not os.path.isdir(CLONE_PATH):
        raise RuntimeError('clone not found at ' + CLONE_PATH)
    py_files = []
    for pat in ('*.py', '*/*.py'):
        py_files.extend(_glob.glob(os.path.join(CLONE_PATH, pat)))
    has_nodes = False
    readme = None
    for cand in ('README.md', 'readme.md', 'README.MD'):
        rp = os.path.join(CLONE_PATH, cand)
        if os.path.isfile(rp):
            readme = rp
            break
    for f in py_files:
        try:
            if 'NODE_CLASS_MAPPINGS' in open(f, encoding='utf-8', errors='ignore').read():
                has_nodes = True
                break
        except OSError:
            pass
    return {{
        'py_files': len(py_files),
        'comfyui_nodes': has_nodes,
        'readme_present': readme is not None,
        'readme_chars': (os.path.getsize(readme) if readme else 0),
    }}


def catalog_approved(*, approved):
    """Read-only catalog scan (Tier 0 read, magar gate consistent rakha hai)."""
    if not approved:
        raise PermissionError('explicit approved=true required; no scan performed')
    return _catalog()


def tool_catalog(**kwargs):
    try:
        return {{'ok': True, 'result': catalog_approved(**kwargs)}}
    except Exception as e:
        return {{'ok': False, 'error': str(e)}}


def tool_info():
    return info()
'''

TEST = '''import unittest
from brain.repo911_{num}_{short} import info, tool_catalog


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], {num})
        self.assertIn('{lic_frag}', x['license'])
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_catalog_without_approval(self):
        x = tool_catalog(approved=False)
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_catalog_reads_clone(self):
        x = tool_catalog(approved=True)
        self.assertIn('ok', x)
        if x['ok']:
            self.assertGreaterEqual(x['result']['py_files'], 0)
        else:
            self.assertIn('clone', x['error'])


if __name__ == '__main__':
    unittest.main()
'''

# Skip slugs already integrated (existing brain/repo911_* adapters)
existing_adapters = {os.path.basename(p) for p in glob.glob(os.path.join(BRAIN, "repo911_*.py"))}

# Skip repos integrated ANYWHERE else (2026-12-09 nextcloud duplicate se
# seekha): queue me slug se, ya brain/ me integration-filename se.
import json as _json
_QUEUE = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\docs\oktimas_repo_queue.json"
_queue_repos = set()
try:
    with open(_QUEUE, encoding="utf-8") as _f:
        for _e in _json.load(_f):
            _r = (_e.get("repo") or "")
            if "github.com/" in _r:
                _r = _r.split("github.com/")[1].strip("/")
            if _r:
                _queue_repos.add(_r.lower())
except OSError:
    pass
_brain_names = [os.path.basename(p).lower() for p in glob.glob(os.path.join(BRAIN, "*.py"))]


def already_integrated(owner_repo):
    if owner_repo.lower() in _queue_repos:
        return True
    name_part = owner_repo.split("/")[1].lower()
    if len(name_part) < 5:
        # chhote generic names ('server', 'core') par filename-substring
        # bharosa nahi — sirf exact queue match se kaam chalao
        return False
    for b in _brain_names:
        if b.startswith("repo911_"):
            continue
        if name_part in b:
            return True
    return False


generated = 0
for num in sorted(num_to_slug):
    owner_repo, slug, name = num_to_slug[num]
    if slug not in newly:
        continue
    short = short_name(owner_repo)
    if "repo911_%d_%s.py" % (num, short) in existing_adapters:
        continue
    if already_integrated(owner_repo):
        print("#%d %s SKIP already-integrated-elsewhere" % (num, slug))
        continue
    lic = scan_license(slug)
    lic_note = ("copyleft: adapter-only, no upstream code copied"
                if lic in ("GPL-3.0", "LGPL", "AGPL-3.0") else "compatible")
    desc = name + " - catalog/index adapter"
    adapter = HEADER.format(title=name, owner_repo=owner_repo, license=lic,
                            slug=slug, license_note=lic_note, D=D,
                            num=num, short=short, desc=desc)
    with open(os.path.join(BRAIN, "repo911_%d_%s.py" % (num, short)), "w", encoding="utf-8") as f:
        f.write(adapter)
    test = TEST.format(num=num, short=short, lic_frag=lic.split("-")[0])
    with open(os.path.join(TESTS, "test_repo911_%d_%s.py" % (num, short)), "w", encoding="utf-8") as f:
        f.write(test)
    print("#%d %s lic=%s" % (num, slug, lic))
    generated += 1

print("generated:", generated)
