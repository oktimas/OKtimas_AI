# DEAD CODE TRIAGE

Input: `510` unreachable modules from the audit.

| bucket | count | meaning |
|---|---|---|
| CLI tools | 252 | has `__main__` — keep, do not quarantine |
| package members | 122 | submodule of an unreachable package — review parent only |
| orphans | 135 | top-level, no `__main__`, not statically reachable — real review list |
| missing file | 1 | listed but no .py on disk |

## Orphan review list (top-level, no `__main__`)

### brain (13)

- `brain.agent_loop`
- `brain.apex_persona`
- `brain.benchmarks_engine`
- `brain.capability_mode`
- `brain.edu_catalog`
- `brain.filemind`
- `brain.finrobot_bridge`
- `brain.finrobot_pkg`
- `brain.legacy`
- `brain.master_system_prompt`
- `brain.smart_intent`
- `brain.verified_answer_engine`
- `brain.vllm_int`

### tools (122)

- `tools._check_cad_state`
- `tools._check_exit`
- `tools._fix_pydantic`
- `tools._heal_verify`
- `tools._inspect_fails`
- `tools._runall`
- `tools.add88`
- `tools.add_batch2_gaps`
- `tools.add_batch3_gaps`
- `tools.add_mcp_servers_entry`
- `tools.add_missing_helpers`
- `tools.add_missing_registry`
- `tools.add_wave_study`
- `tools.aesthetic_predictor_bridge`
- `tools.ant_design_bridge`
- `tools.audit_60_repos`
- `tools.audit_batch2`
- `tools.audit_batch3`
- `tools.audit_batch4`
- `tools.audit_phase1_registry`
- `tools.audit_phase1_step1`
- `tools.audit_recheck`
- `tools.awesome_ai_agents_bridge`
- `tools.axe_core_bridge`
- `tools.backfill_registry_partial`
- `tools.canonicalize_cognition`
- `tools.capability_merge`
- `tools.catalog`
- `tools.chatt_bridge`
- `tools.check_batch3`
- `tools.check_batch4`
- `tools.check_gaps2`
- `tools.check_keys`
- `tools.check_registry`
- `tools.check_state`
- `tools.client_manager`
- `tools.clip_bridge`
- `tools.code_connect_bridge`
- `tools.dedupe_registry`
- `tools.diag_awesome_llm`
- `tools.diag_sig`
- `tools.domain_hunter`
- `tools.figma_context_mcp_bridge`
- `tools.figma_plugin_bridge`
- `tools.fill_owners_api`
- `tools.find_test_import_gaps`
- `tools.find_undefined`
- `tools.fix_awesome_llm`
- `tools.fix_dispatch_partial`
- `tools.fix_empty_else`
- `tools.fix_three_contract`
- `tools.fix_vllm_null`
- `tools.genesis_blackbox_bridge`
- `tools.heal_bold_entries`
- `tools.imagereward_bridge`
- `tools.install_yaml_compat`
- `tools.introspect_missing`
- `tools.license_pack`
- `tools.license_pack_v1`
- `tools.lighthouse_bridge`
- `tools.localai_bridge`
- `tools.locate_stray`
- `tools.map_dicts`
- `tools.material_ui_bridge`
- `tools.mcp_github_server`
- `tools.mcp_google_drive_server`
- `tools.mcp_notion_server`
- `tools.memory_mcp_bridge`
- `tools.move_entries_precise`
- `tools.move_stray_entries`
- `tools.move_stray_lines`
- `tools.openvoice_bridge`
- `tools.patch_phoenix_client_only`
- `tools.patch_ragas_vertexai`
- `tools.penpot_bridge`
- `tools.peter_yang_bridge`
- `tools.phase1_compliance`
- `tools.phase1_consolidate`
- `tools.phase1_fix_flags`
- `tools.phase1_fix_flags3`
- `tools.phase1_fix_flags4`
- `tools.phase1_fix_limitts`
- `tools.phase1_freeze`
- `tools.phase1_freeze_v1`
- `tools.phase1_license_pack`
- `tools.phase1_normalize_registry`
- `tools.phase1_snapshot`
- `tools.phase1_step2_consolidate`
- `tools.pickscore_bridge`
- `tools.plugin_samples_bridge`
- `tools.plugin_typings_bridge`
- `tools.qoder_scan_corrupt`
- `tools.radix_primitives_bridge`
- `tools.reconspider_bridge`
- `tools.registry`
- `tools.registry_freeze_v1`
- `tools.rembg_bridge`
- `tools.remove_dupes`
- `tools.repair_all_broken`
- `tools.repair_registry_region`
- `tools.rest_api_spec_bridge`
- `tools.shadcn_ui_bridge`
- `tools.status_check`
- `tools.storybook_bridge`
- `tools.style_dictionary_bridge`
- `tools.supervision_bridge`
- `tools.tmp_run_casbin_test`
- `tools.upgrade_defers`
- `tools.verify222`
- `tools.verify_study`
- `tools.verify_w10`
- `tools.wave10_add`
- `tools.wave10_ecom`
- `tools.wave10_topup`
- `tools.wave9T_cad`
- `tools.wave9T_legal`
- `tools.wave_add_user_repos`
- `tools.wave_close_final`
- `tools.wave_nov27_sec`
- `tools.wave_nov27_stacks`
- `tools.wave_nov27_verify`
- `tools.wrap_partial`

