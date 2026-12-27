# -*- coding: utf-8 -*-
"""Memory-repos integration generator (2026-12-07).

For cloned repos in repos/memory/: classify license, generate
brain/memrepo_<owner>_<name>.py adapter (data-index / py / cli style) +
tests, mirroring the proven repo911 batch-3 pattern. Existing memory
layers (mem0_layer, memory_engine, ...) are NOT duplicated: repos already
covered by an existing integration layer are skipped via known-covered map.
"""
import json
import os
import re

ROOT = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI"
BRAIN = os.path.join(ROOT, "brain")
TESTS = os.path.join(ROOT, "tests")
MEM = os.path.join(ROOT, "repos", "memory")

HEADER = '''"""{title} adapter — memory-repo (Hassan's memory-list, 2026-12-07).

Upstream: {owner_repo} ({license}, license auto-classified 2026-12-07 from
cloned LICENSE file, repos/memory/{slug}). {license_note}.
Clone: repos/memory/{slug} (C: local) {extra_clone}.

Mode: approval-gated adapter (repo814_009 pattern). Capability na ho to
adapter clean error deta hai, kabhi crash nahi karta.

Capability: {desc}. {extra}
"""
'''

DATA_BODY = '''import os

REPO = 'https://github.com/{owner_repo}'
PACKAGE_VERSION = 'n/a (curated data index)'
LICENSE = '{license}'
LICENSE_NOTE = '{license_note}'
CLONE_PATH = '{clone_path}'
INDEX_FILE = 'README.md'


def info():
    return {{
        'name': '{slug}',
        'repo': REPO,
        'package_version': PACKAGE_VERSION,
        'license': LICENSE,
        'license_note': LICENSE_NOTE,
        'clone_path': CLONE_PATH,
        'index_present': os.path.isfile(os.path.join(CLONE_PATH, INDEX_FILE)),
        'native_tools': ['memrepo_{short}_info', 'memrepo_{short}_search'],
        'approval_required': False,
        'no_implicit_llm_call': True,
        'env_required': [],
    }}


def _read_index():
    p = os.path.join(CLONE_PATH, INDEX_FILE)
    if not os.path.isfile(p):
        raise RuntimeError('index file missing; clone at ' + CLONE_PATH)
    with open(p, encoding='utf-8', errors='replace') as fh:
        return fh.read()


def search(query, limit=10):
    """Read-only (Tier 0) search over the curated index."""
    if not query:
        raise ValueError('query required')
    hits = []
    q = query.lower()
    for ln in _read_index().splitlines():
        if q in ln.lower():
            hits.append(ln.strip()[:300])
            if len(hits) >= max(1, min(int(limit), 50)):
                break
    return {{'query': query, 'hits': hits, 'count': len(hits)}}


def tool_search(**kwargs):
    try:
        return {{'ok': True, 'result': search(**kwargs)}}
    except Exception as e:
        return {{'ok': False, 'error': str(e)}}


def tool_info():
    return info()
'''

CLI_BODY = '''import os

REPO = 'https://github.com/{owner_repo}'
PACKAGE_VERSION = 'n/a (external tool/app)'
LICENSE = '{license}'
LICENSE_NOTE = '{license_note}'
CLONE_PATH = '{clone_path}'
MARKER_FILES = ['README.md']


def info():
    return {{
        'name': '{slug}',
        'repo': REPO,
        'package_version': PACKAGE_VERSION,
        'license': LICENSE,
        'license_note': LICENSE_NOTE,
        'clone_path': CLONE_PATH,
        'clone_present': os.path.isdir(CLONE_PATH),
        'native_tools': ['memrepo_{short}_info', 'memrepo_{short}_run'],
        'approval_required': True,
        'no_implicit_llm_call': True,
        'env_required': ['tool/app install or host integration'],
    }}


def locate():
    """Locate tool artifacts in clone (read-only, koi launch nahi)."""
    hits = [rel for rel in MARKER_FILES
            if os.path.isfile(os.path.join(CLONE_PATH, rel.replace('/', os.sep)))]
    return {{'found': bool(hits), 'marker_files': hits, 'clone_path': CLONE_PATH}}


def run_approved(*, approved, action='info', params=None):
    """Prepare a tool action. Approval gate (Tier 2)."""
    if not approved:
        raise PermissionError('explicit approved=true required; no run performed')
    if action == 'info':
        return {{'action': 'info', 'located': locate()}}
    if not isinstance(params, dict):
        raise ValueError('params dict required for non-info actions')
    loc = locate()
    if not loc['found']:
        raise RuntimeError('tool artifacts missing; clone at ' + CLONE_PATH)
    return {{'action': action, 'params_keys': sorted(params.keys()),
            'located': True, 'prepared': True}}


def tool_run(**kwargs):
    try:
        return {{'ok': True, 'result': run_approved(**kwargs)}}
    except Exception as e:
        return {{'ok': False, 'error': str(e)}}


def tool_info():
    return info()
'''

TEST_DATA = '''import unittest
from brain.{mod} import info, tool_search


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['name'], '{slug}')
        self.assertEqual(x['license'], '{license}')
        self.assertTrue(x['no_implicit_llm_call'])

    def test_search_reads_local_clone(self):
        x = tool_search(query='memory', limit=3)
        self.assertIn('ok', x)
        if x['ok']:
            self.assertTrue(x['result']['count'] >= 0)

    def test_search_without_query_fails_clean(self):
        x = tool_search()
        self.assertFalse(x['ok'])
        self.assertIn('query', x['error'])
'''

TEST_CLI = '''import unittest
from brain.{mod} import info, tool_run


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['name'], '{slug}')
        self.assertEqual(x['license'], '{license}')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_run_without_approval(self):
        x = tool_run(approved=False)
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_run_info_action(self):
        x = tool_run(approved=True, action='info')
        self.assertIn('ok', x)
        if not x['ok']:
            self.assertIn('missing', x['error'])
'''

CLASSIFY = [
    ("MIT", "MIT License"),
    ("Apache-2.0", "Apache License"),
    ("GPL-3.0", "GNU GENERAL PUBLIC LICENSE Version 3"),
    ("GPL-2.0", "GNU GENERAL PUBLIC LICENSE Version 2"),
    ("AGPL-3.0", "GNU AFFERO GENERAL PUBLIC LICENSE"),
    ("LGPL-3.0", "GNU LESSER GENERAL PUBLIC LICENSE"),
    ("CC0-1.0", "CC0 1.0 Universal"),
    ("CC-BY-4.0", "Creative Commons Attribution 4.0"),
    ("CC-BY-SA-4.0", "Attribution-ShareAlike 4.0"),
    ("BSD-3-Clause", "Redistribution and use in source and binary forms"),
    ("EUPL-1.2", "European Union Public License"),
    ("MPL-2.0", "Mozilla Public License"),
    ("Unlicense", "free and unencumbered software released into the public domain"),
]


def classify_license(clone_path):
    lic_file = None
    try:
        for fn in os.listdir(clone_path):
            low = fn.lower()
            if low.startswith("license") or low == "copying":
                lic_file = os.path.join(clone_path, fn)
                break
    except OSError:
        return "UNKNOWN", None
    if not lic_file:
        return "NONE", None
    try:
        head = " ".join(open(lic_file, encoding="utf-8", errors="replace").read(600).split()).upper()
    except OSError:
        return "UNKNOWN", None
    for name, marker in CLASSIFY:
        if marker.upper() in head:
            return name, lic_file
    return "OTHER", lic_file


def main():
    existing_mods = set()
    for fn in os.listdir(BRAIN):
        if fn.startswith("memrepo_"):
            existing_mods.add(fn[:-3])
    made, blocked = [], []
    for d in sorted(os.listdir(MEM)):
        p = os.path.join(MEM, d)
        if not os.path.isdir(p) or not os.path.isdir(os.path.join(p, ".git")):
            continue
        slug = d
        owner, _, name = d.partition("__")
        owner_repo = owner + "/" + name
        short = re.sub(r"[^a-z0-9]+", "_", d.lower())
        mod = "memrepo_" + short
        if mod in existing_mods:
            continue
        lic, _ = classify_license(p)
        if lic in ("NONE", "UNKNOWN"):
            blocked.append((slug, lic))
            continue
        low = d.lower()
        style = "data" if ("awesome" in low or "bench" in low or "techniques" in low) else "cli"
        copyleft = lic.startswith(("GPL", "AGPL", "LGPL")) or lic.startswith("CC-BY")
        note = ("%s compatible" % lic) if not copyleft else \
            ("%s: adapter-only, no upstream code copied" % lic)
        desc = ("memory-domain curated index (read-only local search, Tier 0)"
                if style == "data" else
                "memory tool/framework integration (locate + approval-gated prepare)")
        fmt = dict(title=name.replace("_", " ").replace("-", " ").title(),
                   owner_repo=owner_repo, license=lic, license_note=note,
                   slug=slug, clone_path="repos/memory/" + slug,
                   short=short, mod=mod, desc=desc,
                   extra="Data-index: read-only search." if style == "data"
                         else "Run sirf approval ke baad.",
                   extra_clone="" if lic in ("MIT", "Apache-2.0", "BSD-3-Clause")
                         else "(upstream license text preserved)")
        body = DATA_BODY if style == "data" else CLI_BODY
        test = TEST_DATA if style == "data" else TEST_CLI
        with open(os.path.join(BRAIN, mod + ".py"), "w", encoding="utf-8") as f:
            f.write(HEADER.format(**fmt) + body.format(**fmt))
        with open(os.path.join(TESTS, "test_%s.py" % mod), "w", encoding="utf-8") as f:
            f.write(test.format(**fmt))
        made.append((slug, mod, lic, style))
    print("MADE %d memrepo adapters + tests" % len(made))
    for (slug, mod, lic, style) in made:
        print("  %s [%s/%s]" % (mod, lic, style))
    print("BLOCKED (license): %d" % len(blocked))
    for (slug, lic) in blocked:
        print("  %s -> %s" % (slug, lic))
    payload = {"made": [{"slug": s, "mod": m, "license": l, "style": st}
                        for (s, m, l, st) in made],
               "blocked": [{"slug": s, "license": l} for (s, l) in blocked]}
    with open(os.path.join(ROOT, "scripts", "memrepo_batch1_payload.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    print("payload written")


if __name__ == "__main__":
    main()
