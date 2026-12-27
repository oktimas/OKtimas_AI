"""ast-grep adapter — repo #384 of Hassan's 684-list (2026-12-07).

Upstream: ast-grep/ast-grep (MIT, license verified 2026-12-07 from cloned
LICENSE file, D:/OKTIMAS_REPOS/ast-grep__ast-grep).
Clone: full clone on D:. Mode: approval-gated adapter (repo814_009 pattern).

ast-grep = tree-sitter-based structural code search/rewrite CLI (sg).
Python binding 'ast-grep-py' import naam 'ast_grep_py' hai; CLI bhi ho
sakti hai. Search LOCAL read-only hai (Tier 0); CLI execution par
approval gate (Tier 2).
"""
import importlib.util
import shutil

REPO = 'https://github.com/ast-grep/ast-grep'
PACKAGE_VERSION = 'latest compatible (see requirements.lock.txt)'
LICENSE = 'MIT'
CLONE_PATH = 'D:/OKTIMAS_REPOS/ast-grep__ast-grep'


def info():
    return {
        'number': 384, 'name': 'ast-grep', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('ast_grep_py') is not None,
        'binary_on_path': shutil.which('ast-grep') is not None or shutil.which('sg') is not None,
        'native_tools': ['repo684_384_ast_grep_info', 'repo684_384_ast_grep_search'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': [],
    }


def _ag():
    if importlib.util.find_spec('ast_grep_py') is None:
        raise RuntimeError('ast_grep_py package not installed; clone at ' + CLONE_PATH)
    import ast_grep_py
    return ast_grep_py


def search_approved(*, approved, pattern, source):
    """Structural search: pattern match against a source snippet.

    Local read-only computation, magar approval gate consistent rakha hai
    (Tier 2): bina approved=true ke koi search nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no search performed')
    if not pattern or source is None:
        raise ValueError('pattern and source required')
    ag = _ag()
    root = ag.parse(source)
    matches = root.find(pattern)
    return {
        'matched': matches is not None,
        'pattern': pattern,
        'source_chars': len(source),
    }


def tool_search(**kwargs):
    try:
        return {'ok': True, 'result': search_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()
