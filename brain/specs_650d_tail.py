"""Curated specs — 650d list, the final 24 verified-existing gaps.

650d is Hassan's ninth list (650 rows). GitHub verification found 450 exist;
426 of those were already integrated by earlier waves, leaving these 24.
Keys are the EXACT numbers from the 650d list (never renumbered).
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    95: ("Live Share", "editor-ide", "Microsoft's real-time collaborative editing service for VS Code.", []),
    97: ("vscode-neovim", "editor-ide", "Embeds Neovim inside VS Code for real Vim keybindings.", []),
    119: ("mason.nvim", "editor-ide", "Neovim plugin that installs LSP servers and tools.", []),
    120: ("mason-lspconfig", "editor-ide", "Bridges mason.nvim with nvim-lspconfig defaults.", []),
    133: ("mini.nvim", "editor-ide", "Collection of small, independent Neovim Lua plugins.", []),
    146: ("Doom Emacs", "editor-ide", "Emacs configuration framework with Evil keybindings.", []),
    190: ("flutter_workmanager", "mobile-framework", "Background task execution for Flutter apps.", []),
    194: ("flutter_secure_storage", "mobile-framework", "Keychain/Keystore backed secure storage for Flutter.", []),
    206: ("react-native-vision-camera", "mobile-framework", "Camera library for React Native with frame processors.", []),
    207: ("react-native-mmkv", "mobile-framework", "Fast key-value storage for React Native via MMKV.", []),
    208: ("Nitro Modules", "mobile-framework", "Framework for writing fast native modules in React Native.", []),
    212: ("NativeWind", "mobile-framework", "Tailwind CSS for React Native.", []),
    217: ("react-native-chart-kit", "mobile-framework", "Chart components for React Native.", []),
    262: ("obsidian-git", "notes", "Git backup and version control inside Obsidian.", []),
    266: ("Notion Enhancer", "notes", "Desktop tweaks and themes for the Notion app.", []),
    352: ("BlenderKit", "3d-cad", "Marketplace add-on for Blender assets and materials.", []),
    380: ("Godot Asset Library", "game-engine", "Official add-on asset library for the Godot engine.", []),
    381: ("Awesome Godot", "game-engine", "Curated list of Godot games, add-ons and resources.", []),
    390: ("Babylon.js Samples", "web-3d", "Sample scenes demonstrating the Babylon.js 3D engine.", []),
    414: ("python-matter-server", "iot-home", "Matter protocol server used by Home Assistant.", []),
    509: ("nginx-prometheus-exporter", "monitoring", "Exports nginx metrics for Prometheus.", []),
    528: ("loki-canary", "observability", "Canary that verifies Loki log-delivery correctness.", []),
    573: ("ATT&CK Workbench Frontend", "security-ops", "UI for editing a local MITRE ATT&CK knowledge base.", []),
    616: ("Toha", "docs-tooling", "Hugo theme for personal sites and documentation.", []),
}

DONE_WAVES: Tuple[int, ...] = (20,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {20: (1, 650)}


def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]


def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)


__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows", "covered_numbers"]
