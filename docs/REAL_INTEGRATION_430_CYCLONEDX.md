# Real Integration #430 — CycloneDX

**Date:** 2026-12-19 · **Status:** ✅ official lib binding, tests green
**Package:** `cyclonedx-python-lib==11.14.0` (Apache-2.0)
**Repo:** https://github.com/CycloneDX/cyclonedx-python-lib

## Files
| File | Role |
|---|---|
| `brain/cyclonedx_integration.py` | SBOM build + validate (4 functions) |
| `brain/tool_registry.py` | `cyclonedx_status`, `cyclonedx_schema_versions`, `cyclonedx_build_sbom`, `cyclonedx_validate` |
| `tests/test_cyclonedx_real.py` | 6 offline tests |

## Capabilities
- `cyclonedx_build_sbom(components, name, version, schema_version, fmt)` — JSON/XML SBOM (official `Bom`/`Component`/`make_outputter`).
- `cyclonedx_validate(sbom_text, fmt, schema_version)` — official schema validators (`JsonValidator`/`XmlValidator`).
- `cyclonedx_schema_versions()` — supported SchemaVersion list.

## Verification
```
python -m unittest discover -s tests -p "test_cyclonedx_real.py" -v
-> Ran 6 tests ... OK
```
Build → validate roundtrip JSON + XML; invalid SBOM rejected; empty guard.

## Limits
- Component dicts: `name`, `version`, `type` (library/application/...). PURL/hashes
  abhi pass-through nahi.
