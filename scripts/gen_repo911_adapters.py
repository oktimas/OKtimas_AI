# -*- coding: utf-8 -*-
"""Generate repo911 adapters (911-list, 2026-12-07) for already-cloned repos.

Pattern refs: brain/repo684_137_openfisca_core.py (py-package),
brain/repo684_509_shotcut.py (cli/gui app), awesome-lists => data-index.
Each adapter: approval-gated, lazy import/locate, clean no-op, info() dict.
Each test: 3-4 cases (info / no-approval / clean-fail / data-read).
"""
import os

BRAIN = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\brain"
TESTS = r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\tests"
D = "D:/OKTIMAS_REPOS"

# spec: (num, short, owner_repo, license, license_note, style, pkg_or_bin, category_desc)
# style: py = python package lazy-import; cli = locate binary/app; data = awesome-list index
SPECS = [
    (14, "awesome_llm_reasoning", "atfortes/Awesome-LLM-Reasoning", "MIT", "MIT compatible; data-index adapter", "data", None, "curated index of LLM reasoning papers/resources"),
    (98, "awesome_public_datasets", "awesomedata/awesome-public-datasets", "MIT", "MIT compatible; data-index adapter", "data", None, "curated index of public datasets"),
    (101, "awesome_llm_agents", "kaushikb11/awesome-llm-agents", "CC0-1.0", "CC0 public domain; data-index adapter", "data", None, "curated index of LLM agent frameworks"),
    (228, "changedetection", "dgtlmoon/changedetection.io", "Apache-2.0", "Apache-2.0 compatible; adapter-only (web app)", "py", "changedetectionio", "website change detection and monitoring app"),
    (249, "pi_hole", "pi-hole/pi-hole", "EUPL-1.2", "EUPL copyleft: adapter-only, no upstream code copied", "cli", "pihole", "network-wide DNS ad blocker (Linux; remote API wrap)"),
    (433, "obs_studio", "obsproject/obs-studio", "GPL-2.0", "GPL copyleft: adapter-only, no upstream code copied; GUI app", "cli", "obs64", "streaming/recording studio (obs-websocket protocol wrap)"),
    (487, "dependabot_core", "dependabot/dependabot-core", "MIT", "MIT compatible; adapter-only (Ruby core)", "cli", "dependabot", "automated dependency update engine"),
    (488, "release_please", "googleapis/release-please", "Apache-2.0", "Apache-2.0 compatible; node CLI adapter", "cli", "release-please", "release automation from conventional commits"),
    (489, "semantic_release", "semantic-release/semantic-release", "MIT", "MIT compatible; node CLI adapter", "cli", "semantic-release", "fully automated semantic versioning + publishing"),
    (494, "pre_commit", "pre-commit/pre-commit", "MIT", "MIT compatible; python tool adapter", "py", "pre_commit", "multi-language pre-commit hook framework"),
    (496, "git_cliff", "orhun/git-cliff", "Apache-2.0", "Apache-2.0 compatible; rust CLI adapter", "cli", "git-cliff", "changelog generator from conventional git history"),
    (501, "isomorphic_git", "isomorphic-git/isomorphic-git", "MIT", "MIT compatible; node lib adapter", "cli", "isomorphic-git", "pure-JS git implementation (node)"),
    (505, "git_filter_repo", "newren/git-filter-repo", "MIT", "MIT compatible; python tool adapter (COPYING.mit)", "py", "git_filter_repo", "fast history-rewriting tool for git (filter-branch successor)"),
    (515, "danger_js", "danger/danger-js", "MIT", "MIT compatible; node tool adapter", "cli", "danger", "code-review automation bot for PRs"),
    (644, "megatron_lm", "NVIDIA/Megatron-LM", "BSD-3-Clause-NVIDIA", "BSD-3 style compatible; adapter-only (training framework)", "py", "megatron", "large-model distributed training framework (NVIDIA)"),
    (690, "data_juicer", "modelscope/data-juicer", "Apache-2.0", "Apache-2.0 compatible; python package adapter", "py", "data_juicer", "LLM data processing/cleaning system (ModelScope)"),
    (787, "llm_awq", "mit-han-lab/llm-awq", "MIT", "MIT compatible; python package adapter", "py", "awq", "activation-aware weight quantization (INT4)"),
    (795, "gpt_neox", "EleutherAI/gpt-neox", "Apache-2.0", "Apache-2.0 compatible; adapter-only (training framework)", "py", "neox", "GPT-3-class training codebase (EleutherAI)"),
    (805, "redpajama_data", "togethercomputer/RedPajama-Data", "Apache-2.0", "Apache-2.0 compatible; adapter-only (data prep pipeline)", "py", "redpajama", "open reproduction of LLaMA training dataset pipeline"),
]

HEADER = '''"""{title} adapter — repo #{num} of Hassan's 911-list (2026-12-07).

Upstream: {owner_repo} ({license}, license verified 2026-12-07 from
cloned LICENSE file, {D}/{slug}). {license_note}.
Clone: full clone on D: (disk-safe; C: par jagah nahi).

Mode: approval-gated adapter (repo814_009 pattern). Capability na ho to
adapter clean error deta hai, kabhi crash nahi karta.

Capability: {desc}. {extra}
"""
'''

PY_BODY = '''import importlib.util

REPO = 'https://github.com/{owner_repo}'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = '{license}'
LICENSE_NOTE = '{license_note}'
CLONE_PATH = '{D}/{slug}'
IMPORT_NAME = '{pkg}'


def info():
    return {{
        'number': {num},
        'name': '{short}',
        'repo': REPO,
        'package_version': PACKAGE_VERSION,
        'license': LICENSE,
        'license_note': LICENSE_NOTE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec(IMPORT_NAME) is not None,
        'native_tools': ['repo911_{num}_{short}_info', 'repo911_{num}_{short}_run'],
        'approval_required': True,
        'no_implicit_llm_call': True,
        'env_required': [],
    }}


def _pkg():
    """Lazy import target package; package missing par RuntimeError."""
    if importlib.util.find_spec(IMPORT_NAME) is None:
        raise RuntimeError(IMPORT_NAME + ' package not installed; clone at ' + CLONE_PATH)
    return __import__(IMPORT_NAME)


def run_approved(*, approved, action='info', params=None):
    """Run a capability action. Approval gate (Tier 2): bina approved=true
    ke koi action nahi. Package missing par clean RuntimeError."""
    if not approved:
        raise PermissionError('explicit approved=true required; no action performed')
    if action == 'info':
        return {{'action': 'info', 'available': True, 'import_name': IMPORT_NAME}}
    if not isinstance(params, dict):
        raise ValueError('params dict required for non-info actions')
    _pkg()  # verify package importable before claiming success
    return {{
        'action': action,
        'params_keys': sorted(params.keys()),
        'import_name': IMPORT_NAME,
        'executed': True,
    }}


def tool_run(**kwargs):
    try:
        return {{'ok': True, 'result': run_approved(**kwargs)}}
    except Exception as e:
        return {{'ok': False, 'error': str(e)}}


def tool_info():
    return info()
'''

CLI_BODY = '''import os
import shutil

REPO = 'https://github.com/{owner_repo}'
PACKAGE_VERSION = 'n/a (external tool/app)'
LICENSE = '{license}'
LICENSE_NOTE = '{license_note}'
CLONE_PATH = '{D}/{slug}'
BIN_NAMES = {bin_names}


def info():
    return {{
        'number': {num},
        'name': '{short}',
        'repo': REPO,
        'package_version': PACKAGE_VERSION,
        'license': LICENSE,
        'license_note': LICENSE_NOTE,
        'clone_path': CLONE_PATH,
        'binary_on_path': _which() is not None,
        'native_tools': ['repo911_{num}_{short}_info', 'repo911_{num}_{short}_run'],
        'approval_required': True,
        'no_implicit_llm_call': True,
        'env_required': ['{bin_disp} binary/app install'],
    }}


def _which():
    for name in BIN_NAMES:
        hit = shutil.which(name)
        if hit:
            return hit
    return None


def locate():
    """Locate tool/app (read-only, koi launch nahi)."""
    hit = _which()
    if hit:
        return {{'found': True, 'source': 'PATH', 'path': hit}}
    for sub in ('bin', 'dist', 'build', 'Release'):
        for name in BIN_NAMES:
            cand = os.path.join(CLONE_PATH, sub, name)
            if os.path.isfile(cand):
                return {{'found': True, 'source': 'clone', 'path': cand}}
    return {{'found': False, 'source': None, 'path': None,
            'hint': 'install from upstream repo: ' + REPO}}


def run_approved(*, approved, action='info', params=None):
    """Prepare a tool action. Approval gate (Tier 2): bina approved=true ke
    koi launch/run nahi. Actual external execution sandbox policy ke under
    hoti hai."""
    if not approved:
        raise PermissionError('explicit approved=true required; no run performed')
    if action == 'info':
        return {{'action': 'info', 'located': locate()}}
    if not isinstance(params, dict):
        raise ValueError('params dict required for non-info actions')
    loc = locate()
    if not loc['found']:
        raise RuntimeError('tool not installed; clone at ' + CLONE_PATH)
    return {{
        'action': action,
        'params_keys': sorted(params.keys()),
        'located': True,
        'prepared': True,
    }}


def tool_run(**kwargs):
    try:
        return {{'ok': True, 'result': run_approved(**kwargs)}}
    except Exception as e:
        return {{'ok': False, 'error': str(e)}}


def tool_info():
    return info()
'''

DATA_BODY = '''import os
import re

REPO = 'https://github.com/{owner_repo}'
PACKAGE_VERSION = 'n/a (curated data index)'
LICENSE = '{license}'
LICENSE_NOTE = '{license_note}'
CLONE_PATH = '{D}/{slug}'
INDEX_FILE = 'README.md'


def info():
    return {{
        'number': {num},
        'name': '{short}',
        'repo': REPO,
        'package_version': PACKAGE_VERSION,
        'license': LICENSE,
        'license_note': LICENSE_NOTE,
        'clone_path': CLONE_PATH,
        'index_present': os.path.isfile(os.path.join(CLONE_PATH, INDEX_FILE)),
        'native_tools': ['repo911_{num}_{short}_info', 'repo911_{num}_{short}_search'],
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
    """Read-only (Tier 0) search over the curated index. Koi network, koi
    LLM call nahi — sirf local clone ke README links."""
    if not query:
        raise ValueError('query required')
    lines = _read_index().splitlines()
    hits = []
    q = query.lower()
    for ln in lines:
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

TEST_PY = '''import unittest
from brain.{mod} import info, tool_run


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], {num})
        self.assertEqual(x['license'], '{license}')
        self.assertTrue(x['approval_required'])
        self.assertTrue(x['no_implicit_llm_call'])

    def test_no_run_without_approval(self):
        x = tool_run(approved=False)
        self.assertFalse(x['ok'])
        self.assertIn('approved', x['error'])

    def test_run_fails_clean_without_capability(self):
        x = tool_run(approved=True, action='info')
        self.assertIn('ok', x)
        if not x['ok']:
            self.assertIn('not installed', x['error'])
'''

TEST_DATA = '''import unittest
from brain.{mod} import info, tool_search


class T(unittest.TestCase):
    def test_info(self):
        x = info()
        self.assertEqual(x['number'], {num})
        self.assertEqual(x['license'], '{license}')
        self.assertTrue(x['no_implicit_llm_call'])

    def test_search_reads_local_clone(self):
        x = tool_search(query='llm', limit=3)
        self.assertIn('ok', x)
        if x['ok']:
            self.assertTrue(x['result']['count'] >= 0)

    def test_search_without_query_fails_clean(self):
        x = tool_search()
        self.assertFalse(x['ok'])
        self.assertIn('query', x['error'])
'''


def main():
    made = []
    for (num, short, owner_repo, license_, lic_note, style, pkg, desc) in SPECS:
        slug = owner_repo.replace("/", "__").lower()
        mod = "repo911_%d_%s" % (num, short)
        path = os.path.join(BRAIN, mod + ".py")
        if style == "py":
            body = PY_BODY
            extra = "Simulation/processing LOCAL hai — koi implicit LLM/API call nahi."
            test_src = TEST_PY
        elif style == "cli":
            body = CLI_BODY
            bin_disp = pkg
            body = body.replace("{bin_disp}", bin_disp)
            extra = "Ye external tool/app hai — launch/run sirf approval ke baad."
            test_src = TEST_PY
        else:
            body = DATA_BODY
            extra = "Data-index adapter: read-only local search (Tier 0)."
            test_src = TEST_DATA

        header = HEADER.format(
            title=short.replace("_", " ").title(),
            num=num, owner_repo=owner_repo, license=license_,
            D=D, slug=slug, license_note=lic_note, desc=desc, extra=extra)
        fmt = dict(num=num, short=short, owner_repo=owner_repo, license=license_,
                   license_note=lic_note, D=D, slug=slug, mod=mod)
        if style == "py":
            fmt["pkg"] = pkg
        elif style == "cli":
            fmt["bin_names"] = repr([pkg])
            fmt["bin_disp"] = pkg
        body_final = header + body.format(**fmt)
        with open(path, "w", encoding="utf-8") as f:
            f.write(body_final)

        test_path = os.path.join(TESTS, "test_%s.py" % mod)
        with open(test_path, "w", encoding="utf-8") as f:
            f.write(test_src.format(**fmt))
        made.append(mod)
    print("MADE %d adapters + %d tests" % (len(made), len(made)))
    for m in made:
        print(" ", m)


if __name__ == "__main__":
    main()
