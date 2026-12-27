# -*- coding: utf-8 -*-
"""CAD690 round-3 integration generator (2026-12-07).

4 cloned media-server repos from the CAD/CNC 690-list:
  janeczku/calibre-web      (GPL-3.0)  — e-book library server
  kareadita/kavita          (GPL-3.0)  — manga/comic/e-book server
  gotson/komga              (MIT)      — comic/manga server
  advplyr/audiobookshelf    (GPL-3.0)  — audiobook/podcast server

Style: cli/app (locate + approval-gated prepare, no direct spawn) —
mirrors repo690_89_salabim / memrepo cli body. GPL copy-left -> adapter
only, NO upstream source vendored. MIT (komga) same adapter-only pattern.

Writes brain/repo690_<num>_<name>.py + tests + payload JSON.
"""
import json
import os
import re

ROOT = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI"
BRAIN = os.path.join(ROOT, "brain")
TESTS = os.path.join(ROOT, "tests")

SPECS = [
    # (num, key, owner/name, license, desc, marker_files)
    (1836, "janeczku__calibre-web", "janeczku/calibre-web", "GPL-3.0",
     "e-book library management web server (Calibre Web); "
     "OPDS feed, metadata, book download",
     ["README.md", "calibre-web.py"]),
    (1837, "kareadita__kavita", "Kareadita/Kavita", "GPL-3.0",
     "manga/comic/book server with reader web UI",
     ["README.md", "Kavita.sln"]),
    (1838, "gotson__komga", "gotson/komga", "MIT",
     "comic/manga media server (Kotlin/Java web app), OPDS + RPC API",
     ["README.md", "komga", "docker-compose.yml"]),
    (1839, "advplyr__audiobookshelf", "advplyr/audiobookshelf", "GPL-3.0",
     "self-hosted audiobook & podcast server",
     ["README.md", "package.json"]),
]

HEADER = '''"""repo690_#{num} {short} adapter — CAD/CNC 690-list ({date}).

Upstream: {owner_repo} ({license}, license auto-classified {date} from
cloned LICENSE, D:/OKTIMAS_REPOS/{slug}).
{note}

Mode: cli/app (locate + approval-gated prepare, no direct spawn) —
repo690_89_salabim pattern. Adapter sirf locate/prepare karta hai; real
run host integration ka kaam hai, Tier 2 approval ke baad.

Capability: {desc}.
"""
'''

BODY = '''import os

REPO = 'https://github.com/{owner_repo}'
LICENSE = '{license}'
LICENSE_SOURCE = 'cloned LICENSE file (auto-classified {date})'
CLONE_PATH = 'D:/OKTIMAS_REPOS/{slug}'
MARKER_FILES = {marker_files}


def info():
    return {{
        'name': '{short}',
        'repo': REPO,
        'license': LICENSE,
        'license_source': LICENSE_SOURCE,
        'clone_path': CLONE_PATH,
        'clone_present': os.path.isdir(CLONE_PATH),
        'native_tools': ['repo690_{num}_{short}_info', 'repo690_{num}_{short}_run'],
        'approval_required': True,
        'no_implicit_llm_call': True,
        'env_required': ['server install/run on host'],
    }}


def locate():
    """Locate server artifacts in clone (read-only, koi launch nahi)."""
    hits = [rel for rel in MARKER_FILES
            if os.path.isfile(os.path.join(CLONE_PATH, rel.replace('/', os.sep)))]
    return {{'found': bool(hits), 'marker_files': hits, 'clone_path': CLONE_PATH}}


def run_approved(*, approved, action='info', params=None):
    """Prepare a server action. Approval gate (Tier 2)."""
    if not approved:
        raise PermissionError('explicit approved=true required; no run performed')
    if action == 'info':
        return {{'action': 'info', 'located': locate()}}
    if not isinstance(params, dict):
        raise ValueError('params dict required for non-info actions')
    loc = locate()
    if not loc['found']:
        raise RuntimeError('server artifacts missing; clone at ' + CLONE_PATH)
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

TEST = '''import unittest
from brain.repo690_{num}_{short} import info, tool_run


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['name'], '{short}')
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


def main():
    made = []
    for (num, slug, owner_repo, lic, desc, markers) in SPECS:
        short = slug.split("__", 1)[1].replace("-", "_")
        mod = "repo690_%d_%s" % (num, short)
        note = ("%s: adapter-only, no upstream code copied" % lic) \
            if lic.startswith(("GPL", "AGPL", "LGPL", "CC-")) else \
            ("%s compatible, adapter-only (no vendored upstream code)" % lic)
        fmt = dict(num=num, short=short, slug=slug, owner_repo=owner_repo,
                   license=lic, desc=desc, note=note, date="2026-12-07",
                   marker_files=json.dumps(markers))
        with open(os.path.join(BRAIN, mod + ".py"), "w", encoding="utf-8") as f:
            f.write(HEADER.format(**fmt) + BODY.format(**fmt))
        with open(os.path.join(TESTS, "test_%s.py" % mod), "w", encoding="utf-8") as f:
            f.write(TEST.format(**fmt))
        made.append((num, mod, lic))
        print("made %s [%s]" % (mod, lic))
    with open(os.path.join(ROOT, "scripts", "cad690_batch3_payload.json"), "w",
              encoding="utf-8") as f:
        json.dump({"made": [{"num": n, "mod": m, "license": l} for (n, m, l) in made]},
                  f, ensure_ascii=False, indent=1)
    print("payload written; made=%d" % len(made))


if __name__ == "__main__":
    main()
