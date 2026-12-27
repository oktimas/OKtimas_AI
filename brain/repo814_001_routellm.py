"""RouteLLM adapter — repo #1 of Hassan's 814-list (2026-12-06).

Upstream: lm-sys/routellm @ 0b64fdafe049e596a3f5657c219329f24af24198 (Apache-2.0,
license verified 2026-12-06 from cloned LICENSE file, D:/OKTIMAS_REPOS/routellm).
Clone: full clone on D: (disk-safe; C: par jagah nahi).

Mode: approval-gated adapter (repo140_yagmail pattern). No upstream code copied —
sirf installed `routellm` package hota hai; package na ho to adapter no-op info
deta hai, kabhi crash nahi karta.

Routing = kharab model vs strong model ka faisla prompt difficulty par. Strong
model calls approval-gated hain (Tier 2): bina approved=true ke koi LLM call nahi.
"""
import importlib.util

REPO = 'https://github.com/lm-sys/routellm'
PACKAGE_VERSION = '0.2.0'
LICENSE = 'Apache-2.0'
UPSTREAM_COMMIT = '0b64fdafe049e596a3f5657c219329f24af24198'
CLONE_PATH = 'D:/OKTIMAS_REPOS/routellm'


def info():
    return {
        'number': 1,
        'name': 'routellm',
        'repo': REPO,
        'package_version': PACKAGE_VERSION,
        'license': LICENSE,
        'upstream_commit': UPSTREAM_COMMIT,
        'clone_path': CLONE_PATH,
        'package_available': importlib.util.find_spec('routellm') is not None,
        'native_tools': ['repo814_001_routellm_info', 'repo814_001_routellm_route'],
        'approval_required': True,
        'no_implicit_llm_call': True,
        'env_required': ['OPENAI_API_KEY (upstream router needs it at runtime only)'],
    }


def _controller():
    """Build a RouteLLM Controller lazily; package/config missing par error."""
    if importlib.util.find_spec('routellm') is None:
        raise RuntimeError('routellm package not installed; clone at ' + CLONE_PATH)
    from routellm.controller import Controller
    return Controller()


def route_approved(*, approved, prompt, strong_model, weak_model,
                   router='mf', threshold=0.1159):
    """Route one prompt to strong/weak model. Explicit approval required.

    No API call happens here for routing itself — routing decision local hai.
    Strong-model completion sirf approved=true par (Tier 2 gate).
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no routing performed')
    if not prompt:
        raise ValueError('prompt required')
    c = _controller()
    model = c.route(prompt=prompt, router=router, threshold=float(threshold))
    return {'routed_model': model, 'router': router, 'threshold': float(threshold),
            'strong_model': strong_model, 'weak_model': weak_model}


def tool_route(**kwargs):
    try:
        return {'ok': True, 'result': route_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()
