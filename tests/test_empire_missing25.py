"""Regression test for the 25 empire bridge modules added 2026-12-17.

These fill the module contract for manifest rows whose imports were missing,
which made scripts/verify.py report an PARTIAL empire gate.
"""
import importlib
import unittest

MODULES = [
    "brain.empire_microsoftdocs_live_share_integration",
    "brain.empire_asvetliakov_vscode_neovim_integration",
    "brain.empire_williamboman_mason_nvim_integration",
    "brain.empire_williamboman_mason_lspconfig_nvim_integration",
    "brain.empire_echasnovski_mini_nvim_integration",
    "brain.empire_doomemacs_doomemacs_integration",
    "brain.empire_vrtdev_flutter_workmanager_integration",
    "brain.empire_mogol_flutter_secure_storage_integration",
    "brain.empire_mrousavy_react_native_vision_camera_integration",
    "brain.empire_mrousavy_react_native_mmkv_integration",
    "brain.empire_mrousavy_nitro_integration",
    "brain.empire_marklawlor_nativewind_integration",
    "brain.empire_indiespirit_react_native_chart_kit_integration",
    "brain.empire_denolehov_obsidian_git_integration",
    "brain.empire_notion_enhancer_desktop_integration",
    "brain.empire_blenderkit_blenderkit_integration",
    "brain.empire_godotengine_asset_library_integration",
    "brain.empire_godotengine_awesome_godot_integration",
    "brain.empire_babylonjs_samples_integration",
    "brain.empire_home_assistant_libs_python_matter_server_integration",
    "brain.empire_nginxinc_nginx_prometheus_exporter_integration",
    "brain.empire_grafana_loki_canary_integration",
    "brain.empire_center_for_threat_informed_defense_attack_workbench_frontend_integration",
    "brain.empire_hugo_toha_toha_integration",
    "brain.empire_wwebjs_whatsapp_web_js_integration",
]


class Missing25BridgeTests(unittest.TestCase):
    def test_count(self):
        self.assertEqual(len(MODULES), 25)
        self.assertEqual(len(set(MODULES)), 25)

    def test_all_modules_import_with_discovery_payload(self):
        for name in MODULES:
            module = importlib.import_module(name)
            info = module.INFO
            self.assertTrue(info["slug"], name)
            self.assertTrue(info["url"].startswith("https://github.com/"), name)
            self.assertTrue(info["ops"], name)
            prefix = name.split(".")[-1][:-len("_integration")]
            if prefix.startswith("empire_"):
                prefix = prefix[len("empire_"):]
            self.assertTrue(getattr(module, "is_" + prefix + "_available")(), name)

    def test_run_entry_points(self):
        for name in MODULES:
            module = importlib.import_module(name)
            prefix = name.split(".")[-1][:-len("_integration")]
            if prefix.startswith("empire_"):
                prefix = prefix[len("empire_"):]
            runner = getattr(module, prefix + "_run")
            result = runner("demo")
            self.assertIsInstance(result, dict, name)
            self.assertTrue(result, name)


if __name__ == "__main__":
    unittest.main()
