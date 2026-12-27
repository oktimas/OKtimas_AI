# DEAD CODE — MANUAL REVIEW PROPOSAL

48 `review_manual` orphans reviewed. Approval needed before quarantine (Tier 2).

## KEEP (do not quarantine)

- `brain.benchmarks_engine`
- `brain.capability_mode`
- `brain.edu_catalog`
- `brain.finrobot_bridge`
- `brain.legacy`
- `brain.master_system_prompt`
- `brain.verified_answer_engine`
- `tools.mcp_github_server`
- `tools.mcp_google_drive_server`
- `tools.mcp_notion_server`

## PROPOSED QUARANTINE (approval needed)

- `tools.add_batch3_gaps`
- `tools.add_missing_registry`
- `tools.aesthetic_predictor_bridge`
- `tools.ant_design_bridge`
- `tools.awesome_ai_agents_bridge`
- `tools.axe_core_bridge`
- `tools.capability_merge`
- `tools.chatt_bridge`
- `tools.clip_bridge`
- `tools.code_connect_bridge`
- `tools.figma_context_mcp_bridge`
- `tools.figma_plugin_bridge`
- `tools.genesis_blackbox_bridge`
- `tools.heal_bold_entries`
- `tools.imagereward_bridge`
- `tools.license_pack`
- `tools.lighthouse_bridge`
- `tools.localai_bridge`
- `tools.material_ui_bridge`
- `tools.memory_mcp_bridge`
- `tools.openvoice_bridge`
- `tools.penpot_bridge`
- `tools.peter_yang_bridge`
- `tools.phase1_fix_limitts`
- `tools.phase1_license_pack`
- `tools.phase1_snapshot`
- `tools.pickscore_bridge`
- `tools.plugin_samples_bridge`
- `tools.plugin_typings_bridge`
- `tools.radix_primitives_bridge`
- `tools.reconspider_bridge`
- `tools.rembg_bridge`
- `tools.repair_registry_region`
- `tools.rest_api_spec_bridge`
- `tools.shadcn_ui_bridge`
- `tools.storybook_bridge`
- `tools.style_dictionary_bridge`
- `tools.supervision_bridge`

Total proposed quarantine: 38 modules. Rollback via `python scripts/quarantine_dead_modules.py --rollback`.

## Notes
- `brain.verified_answer_engine` is statically imported somewhere -> KEEP.
- MCP servers (github/drive/notion) kept: likely used by tooling.
- Benchmarks engine, capability_mode, edu_catalog, finrobot_bridge, legacy, master_system_prompt kept: core/mission-related.
- All *_bridge.py stubs + add_*/heal_*/phase1_*/repair_* one-off scripts proposed for quarantine.
