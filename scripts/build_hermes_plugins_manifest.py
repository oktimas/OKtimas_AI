# -*- coding: utf-8 -*-
"""Build the Hermes plugins manifest for brain/hermes_plugins_integration.py.

Loads every vendored plugin under ``integrations/hermes-plugins/plugins`` with
a stub host context (no LLM, no side effects), collects the exact registered
tool names/schemas/handlers metadata, reads each plugin.yaml and writes:

    integrations/hermes-plugins/manifest.json

Run after updating the vendored plugins:
    python -X utf8 scripts/build_hermes_plugins_manifest.py
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INTEGRATION_DIR = ROOT / "integrations" / "hermes-plugins"
PLUGINS_DIR = INTEGRATION_DIR / "plugins"
MANIFEST_PATH = INTEGRATION_DIR / "manifest.json"
SKILL_CATEGORIES = {
    "delegation-brief": "autonomous-ai-agents",
    "work-ledger": "autonomous-ai-agents",
    "safe-cleanup": "devops",
    "plan-before-building": "software-development",
    "review-feedback": "software-development",
    "verify-before-done": "software-development",
}


class _StubLLM:
    def complete(self, **kwargs):  # pragma: no cover - build only needs import
        raise RuntimeError("manifest build stub LLM")


class _StubCtx:
    def __init__(self):
        self.llm = _StubLLM()
        self.tools = []

    def register_tool(self, name=None, toolset=None, schema=None, handler=None, **kwargs):
        schema = schema or {}
        params = schema.get("parameters") or {}
        props = params.get("properties") or {}
        self.tools.append({
            "name": name or schema.get("name") or "",
            "toolset": toolset or "",
            "description": str(schema.get("description") or ""),
            "params": sorted(props.keys()),
            "required": list(params.get("required") or []),
        })


def parse_plugin_yaml(path: Path) -> dict:
    """Tiny parser for the flat plugin.yaml files (name/version/description/lists)."""
    out: dict = {"provides_tools": []}
    current_list = None
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw.startswith("  - ") or raw.startswith("- "):
            if current_list is not None:
                out.setdefault(current_list, []).append(raw.split("- ", 1)[1].strip())
            continue
        if ":" in raw and not raw.startswith(" "):
            key, value = raw.split(":", 1)
            key, value = key.strip(), value.strip()
            if not value:
                current_list = key
                out.setdefault(key, [])
            else:
                current_list = None
                out[key] = value
    return out


def main() -> int:
    if not PLUGINS_DIR.is_dir():
        print("plugins dir missing:", PLUGINS_DIR)
        return 2
    os.environ.setdefault("HERMES_HOME", str(ROOT / "data" / "_hermes_manifest_build"))
    plugins = []
    tools = {}
    failures = []
    for directory in sorted(p for p in PLUGINS_DIR.iterdir() if p.is_dir()):
        init = directory / "__init__.py"
        if not init.is_file():
            continue
        meta = parse_plugin_yaml(directory / "plugin.yaml") if (directory / "plugin.yaml").is_file() else {}
        plugins.append({
            "dir": directory.name,
            "name": meta.get("name", directory.name),
            "version": meta.get("version", ""),
            "description": meta.get("description", ""),
            "provides_tools": list(meta.get("provides_tools") or []),
        })
        try:
            sys.path.insert(0, str(PLUGINS_DIR))
            spec = importlib.util.spec_from_file_location(
                "hermes_manifest_" + directory.name.replace("-", "_"), str(init))
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            ctx = _StubCtx()
            mod.register(ctx)
            for tool in ctx.tools:
                if not tool["name"]:
                    continue
                if tool["name"] in tools:
                    failures.append("duplicate tool %s (%s)" % (tool["name"], directory.name))
                    continue
                tools[tool["name"]] = {
                    "plugin": directory.name,
                    "toolset": tool["toolset"],
                    "description": tool["description"],
                    "params": tool["params"],
                    "required": tool["required"],
                    "gated": True,
                }
        except Exception as exc:  # noqa: BLE001 - report honestly
            failures.append("%s: %s: %s" % (directory.name, type(exc).__name__, exc))
        finally:
            try:
                sys.path.remove(str(PLUGINS_DIR))
            except ValueError:
                pass

    skills = []
    for name, category in sorted(SKILL_CATEGORIES.items()):
        skill_md = ROOT / "skills" / name / "SKILL.md"
        skills.append({
            "name": name,
            "category": category,
            "installed": skill_md.is_file(),
            "path": str(skill_md.relative_to(ROOT)).replace("\\", "/"),
        })

    manifest = {
        "upstream": "https://github.com/42-evey/hermes-plugins",
        "license": "MIT",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "plugin_count": len(plugins),
        "tool_count": len(tools),
        "plugins": plugins,
        "tools": dict(sorted(tools.items())),
        "skills": skills,
        "build_failures": failures,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=1, ensure_ascii=False),
                             encoding="utf-8")
    print("plugins=%d tools=%d skills=%d failures=%d -> %s" % (
        len(plugins), len(tools), len(skills), len(failures), MANIFEST_PATH))
    for failure in failures:
        print("  !", failure)
    return 0 if not failures and tools else 1


if __name__ == "__main__":
    raise SystemExit(main())
