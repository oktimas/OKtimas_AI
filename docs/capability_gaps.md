# Capability Gaps — Proactive Triggers + Plugin Store + Deploy Planner

**Module:** `brain/capability_gaps.py` · **Tool:** `gaps` · **Route:** `gaps ...`
**Tests:** `tests/test_capability_gaps.py` (9/9 OK)

## Kya kami thi
Purane blueprint priorities mein ye teen cheezein missing thin:
- **Proactive triggers** — event-driven automation (sirf manual commands nahi)
- **Plugin store** — external servers/plugins ka local discovery
- **Deploy pipeline** — plan + rollback (pehle sirf code tha, pipeline nahi)

## Kya bana
| Component | Detail |
|---|---|
| ProactiveEngine | 5 event types (file_change, timer, user_command, llm_result, test_fail), rules with condition, fire with dry-run/execute |
| PluginStore | 4 kinds (tool/skill/server/adapter), local manifests, enable/disable, discovery |
| DeployPlanner | 4 targets (local/docker/github_actions/cloud_stub), 6-step plan with explicit rollback |

Sab **dry-run by default** — `confirm=yes` ke bina koi action execute nahi.

## Commands
```
gaps check | stats | triggers | trigger add|list|fire
gaps plugins | plugin add|get|enable|disable
gaps deploy plan|targets|dry-run | audit [n]
```

## Limitations
- Trigger execution abhi sirf "plan" hai — real side-effects ke liye specific
  tool adapters chahiye (live_adapters se jodein).
- Plugin store local manifests hai — npm/PyPI install nahi karta.
- Deploy planner sirf plan hai; live deploy ke liye approval + credentials chahiye.
