"""XGrammar adapter — repo #9 of Hassan's 814-list (2026-12-06).

Upstream: mlc-ai/xgrammar @ e9413e1acf88f24c28e11cc9f31862b8411ae19f (Apache-2.0,
license verified 2026-12-06 from cloned LICENSE file, D:/OKTIMAS_REPOS/xgrammar).
Clone: full clone on D: (disk-safe; C: par jagah nahi).

Mode: approval-gated adapter (repo140_yagmail / repo814_001 pattern). No upstream
code copied — sirf installed `xgrammar` package hota hai; package na ho to adapter
clean error deta hai, kabhi crash nahi karta.

XGrammar = JSON-schema se grammar compilation (constrained decoding ke liye).
Grammar compile LOCAL operation hai — koi LLM/API call nahi. High-throughput
generation (compile_for_generate) approval-gated hai (Tier 2).
"""
import importlib.util

REPO = 'https://github.com/mlc-ai/xgrammar'
PACKAGE_VERSION = '0.1.x (pinned upstream @e9413e1)'
LICENSE = 'Apache-2.0'
UPSTREAM_COMMIT = 'e9413e1acf88f24c28e11cc9f31862b8411ae19f'
CLONE_PATH = 'D:/OKTIMAS_REPOS/xgrammar'


def info():
    return {
        'number': 9,
        'name': 'xgrammar',
        'repo': REPO,
        'package_version': PACKAGE_VERSION,
        'license': LICENSE,
        'upstream_commit': UPSTREAM_COMMIT,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('xgrammar') is not None,
        'native_tools': ['repo814_009_xgrammar_info', 'repo814_009_xgrammar_compile'],
        'approval_required': True,
        'no_implicit_llm_call': True,
        'env_required': [],
    }


def _xgr():
    """Lazy import xgrammar; package missing par RuntimeError."""
    if importlib.util.find_spec('xgrammar') is None:
        raise RuntimeError('xgrammar package not installed; clone at ' + CLONE_PATH)
    import xgrammar as xgr
    return xgr


def compile_grammar_approved(*, approved, json_schema):
    """Compile a JSON schema to a constrained-decoding grammar.

    Local-only operation, magar approval gate consistent rakha hai (Tier 2):
    bina approved=true ke koi compile nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no compile performed')
    if not json_schema:
        raise ValueError('json_schema required')
    xgr = _xgr()
    compiled = xgr.Grammar.from_json_schema(json_schema)
    compiled_compiled = xgr.CompiledGrammar(compiled)
    return {'compiled': True, 'schema_chars': len(json_schema)}


def tool_compile(**kwargs):
    try:
        return {'ok': True, 'result': compile_grammar_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()
