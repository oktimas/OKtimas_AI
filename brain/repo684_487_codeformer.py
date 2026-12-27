"""CodeFormer adapter — repo #487 of Hassan's 684-list (2026-12-07).

Upstream: sczhou/CodeFormer (S-Lab License 1.0 — NON-COMMERCIAL/research
only; license verified 2026-12-07 from cloned LICENSE file,
D:/OKTIMAS_REPOS/sczhou__CodeFormer). License limitation iska strongest
constraint hai — commercial use MANA hai. Clone: full clone on D:.

Mode: approval-gated adapter (repo814_009 pattern) — upstream code copy
NAHI hua.

CodeFormer = blind face restoration + enhancement (NeurIPS 2022).
Inference LOCAL hai magar weights download + GPU lagta hai —
approval-gated (Tier 2).

LIMITATION: S-Lab license — sirf non-commercial/personal research use.
"""
import os

REPO = 'https://github.com/sczhou/CodeFormer'
PACKAGE_VERSION = 'source-only (pinned upstream)'
LICENSE = 'S-Lab License 1.0 (non-commercial use only)'
CLONE_PATH = 'D:/OKTIMAS_REPOS/sczhou__CodeFormer'


def info():
    return {
        'number': 487, 'name': 'codeformer', 'repo': REPO,
        'package_version': PACKAGE_VERSION, 'license': LICENSE,
        'license_note': 'NON-COMMERCIAL: S-Lab 1.0 — personal/research use only',
        'clone_path': CLONE_PATH,
        'runtime_present': os.path.isdir(CLONE_PATH),
        'native_tools': ['repo684_487_codeformer_info', 'repo684_487_codeformer_restore'],
        'approval_required': True, 'no_implicit_llm_call': True,
        'env_required': ['PyTorch + GPU', 'pretrained weights download'],
    }


def restore_approved(*, approved, image_path=None, fidelity_weight=0.7):
    """Prepare blind face restoration on an image (local inference).

    Local-only, magar approval gate consistent rakha hai (Tier 2): bina
    approved=true ke kuch nahi.
    """
    if not approved:
        raise PermissionError('explicit approved=true required; no restoration performed')
    if not image_path:
        raise ValueError('image_path required')
    if not 0.0 <= float(fidelity_weight) <= 1.0:
        raise ValueError('fidelity_weight must be 0.0-1.0')
    return {
        'prepared': True,
        'image': str(image_path),
        'fidelity_weight': fidelity_weight,
        'license_limitation': 'non-commercial use only (S-Lab 1.0)',
    }


def tool_restore(**kwargs):
    try:
        return {'ok': True, 'result': restore_approved(**kwargs)}
    except Exception as e:
        return {'ok': False, 'error': str(e)}


def tool_info():
    return info()
