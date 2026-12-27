"""OKTIMAS Model Hub — core data model.

One honest record per upstream model family / agent framework. Everything the
hub renders, parses, routes or reports is derived from these immutable specs.
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any


class ModelHubError(Exception):
    """Base error for the model hub."""


class UnknownFamilyError(ModelHubError):
    """Requested family slug is not in the catalog."""


class LicenseBlockedError(ModelHubError):
    """The requested action is not allowed by the recorded license policy."""


class TemplateRenderError(ModelHubError):
    """An official chat template could not be rendered."""


@dataclass(frozen=True)
class LicenseInfo:
    spdx: str
    source: str
    weights: str = ""
    commercial_ok: bool = True
    attribution_required: bool = True
    code_copy_allowed: bool = True
    notes: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class Variant:
    name: str
    hf_id: str = ""
    params: str = ""
    context: int = 0
    capabilities: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class FamilySpec:
    slug: str
    name: str
    repo: str
    license: LicenseInfo
    kind: str                      # llm | code | vlm | format | agent
    integration: str               # native-format | native-runtime | native-pattern | optional-package
    template: str = ""             # template file stem in templates/
    tool_dialect: str = ""         # parser key in toolcalls.py
    variants: tuple[Variant, ...] = ()
    capabilities: tuple[str, ...] = ()
    runtimes: tuple[str, ...] = ()
    context_default: int = 0
    notes: str = ""
    upstream_commit: str = ""
    verified_on: str = "2026-12-04"

    def __post_init__(self) -> None:
        if not self.slug or not self.slug.replace("_", "").isalnum():
            raise ValueError("slug must be a simple identifier")
        if not self.repo.startswith("https://github.com/"):
            raise ValueError("repo must be a GitHub URL")
        if self.kind not in ("llm", "code", "vlm", "format", "agent"):
            raise ValueError("invalid kind: %s" % self.kind)
        if self.integration not in (
            "native-format", "native-runtime", "native-pattern", "optional-package"
        ):
            raise ValueError("invalid integration: %s" % self.integration)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["license"] = self.license.to_dict()
        data["variants"] = [v.to_dict() for v in self.variants]
        data["capabilities"] = list(self.capabilities)
        data["runtimes"] = list(self.runtimes)
        return data

    def variant(self, name: str) -> Variant | None:
        needle = (name or "").strip().lower()
        for v in self.variants:
            if v.name.lower() == needle or (v.hf_id and v.hf_id.lower() == needle):
                return v
        return None

    def supports(self, capability: str) -> bool:
        return capability.strip().lower() in {c.lower() for c in self.capabilities}
