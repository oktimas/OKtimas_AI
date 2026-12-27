"""OKTIMAS Model Hub — one native, tested surface for 20 model/agent repos.

Public API:
    from brain.model_hub import dispatch, status, selftest
    dispatch("status")
    dispatch("render", slug="qwen3", messages=[...])
"""
from __future__ import annotations

from . import catalog, families, runtime, templates, toolcalls
from .hub import dispatch, recommend, selftest, status
from .spec import (FamilySpec, LicenseBlockedError, LicenseInfo, ModelHubError,
                   TemplateRenderError, UnknownFamilyError, Variant)

__all__ = [
    "catalog", "families", "runtime", "templates", "toolcalls",
    "FamilySpec", "LicenseInfo", "Variant", "ModelHubError",
    "UnknownFamilyError", "TemplateRenderError", "LicenseBlockedError",
    "dispatch", "status", "selftest", "recommend",
]
