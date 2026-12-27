# Startup budget — where the 50s actually goes (measured 2026-12-06)

The health gate measures `from brain.tool_registry import TOOLS` and warns when it
exceeds the 45 s soft target (hard ceiling 120 s).  Three consecutive runs printed
**53.7 s**, **50.5 s** and (after the depth phase) **8.9 s** — so the number is
dominated by machine load, but the *structure* of the cost is stable and worth fixing.

## Measurement

`python -X importtime -c "from brain.tool_registry import TOOLS"` (this run: 50.4 s
cumulative, 2612 modules imported, `scripts/startup_profile.py` for the breakdown):

| Stage | Cost | Note |
|---|---|---|
| `import brain` | 0.06 s | package `__init__` is lazy — good |
| `import brain.tool_registry` | **7.3 s self / 50.4 s cumulative** | imports 2612 modules to build the tool table |
| import all 1017 empire modules explicitly | 2.3 s | my batch is cheap (2 ms/module, no heavy deps) |

## The cost is third-party libraries pulled in by other waves

Slowest single modules in the same profile:

| Module | self | cumulative | pulled in by |
|---|---|---|---|
| `prophet.models` | 1.78 s | 1.78 s | a forecasting integration |
| `humanlayer.core.models` | 0.87 s | **8.01 s** | the humanlayer integration |
| `logfire._internal` | 0.81 s | 1.65 s | an observability integration |
| `pandas.*` (several) | ~0.4 s each | many | dataframe postprocessing |
| `google.auth` / `google.oauth2` | 1.05 s | — | a Google API client |
| `kafka.protocol.*` | 0.48 s | — | a streaming integration |
| `mpl_toolkits.mplot3d` | 0.46 s | — | a plotting integration |
| `brain.pytorch_forecasting_integration` | 0.41 s | — | one of the heavier integrations |

So: **the startup price is paying for `import pandas`/`prophet`/`google-auth`/
`kafka`/`matplotlib` at agent boot**, not for the number of integrations as such.

## Proposal (not done — it touches files other waves own)

Making those imports lazy would cut real seconds without losing a tool:

1. In each integration module that needs a heavy library, move `import pandas` (etc.)
   from module scope into the function that uses it, or wrap it in the existing
   `brain.safe_import` helper so the module still loads when the library is absent.
2. Keep the registry contract unchanged (`0 unavailable` must stay true).
3. Re-measure with `scripts/verify.py --allow-onedrive` after each wave of edits.

A safe, incremental order (by measured win): humanlayer → prophet → google-auth →
kafka → matplotlib → the pandas-heavy modules.

I did **not** apply this: those files belong to other sessions that are actively
committing to them, and a wrong edit there would break the registry for everyone.
The measurement, the ranking and the verification command are all recorded here so
the change can be made deliberately.

## What this batch contributes

My 450 seeded modules import only the standard library, `brain.empire_repos` and
`brain.repo_bridge`; the profile shows the whole empire set costs ~2.3 s, and the
registry already builds empire tool entries lazily (`empire_repos.tools()` never
imports a module).  The 212 duplicate bridges this batch removed also removed 212
modules from the import graph.

## Fix applied (2026-12-06) - heavy optional imports are now lazy

Four bridge modules imported their package at module scope, so every agent boot paid
for it. They now probe on first use through `brain/lazy_optional.OptionalModule`
(new, tiny helper):

| Module | Package | Before | After |
|---|---|---|---|
| brain/humanlayer_integration.py | humanlayer | imported at boot | probed on first call |
| brain/humanlayer_2_integration.py | humanlayer | imported at boot | probed on first call |
| brain/matplotlib_integration.py | matplotlib | imported at boot | probed on first call |
| brain/logfire_integration.py | logfire | imported at boot | probed on first call |

The contract is unchanged: `is_*_available()` still answers truthfully (it probes and
caches), `get_info()["available"]` stays truthful, and the health gate still reports
**0 unavailable**.

### Measured effect

| Metric | Before | After |
|---|---|---|
| `import brain.tool_registry` (importtime) | **56.9s**, 2612 modules | **18.4-18.9s**, 2518 modules |
| Health-gate startup line | 50.5s (warning printed) | 13.6-24.2s (no warning) |

The HumanLayer SDK alone accounted for ~12s cumulative because it drags pandas,
numpy, pyarrow, cryptography and opentelemetry with it; deferring it removed all of
those from the boot path.

### Still available (same pattern, not yet applied)

`kafka` (~3s), `prophet` (~1.8s), `pyarrow` (~1.6s), `cryptography` (~1.4s),
`pandas` (~1.3s), `kubernetes` (~0.9s) are still imported at module scope by their
bridge modules (`apache_kafka_integration`, `prophet_integration`,
`prophet_2_integration`, `pandas_integration`, `pandas_2_integration`,
`pyarrow_integration`, `safety_vault`). Applying `OptionalModule` to each is the same
mechanical change; `scripts/importtime_report.py` re-measures after every edit.
