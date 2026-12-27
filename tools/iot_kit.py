"""IoT Kit — tasmota/esphome/home-assistant patterns.

Wave batch auto-generated kit (house-pattern adapters). Offline-safe.
Credits: patterns inspired by upstream repos (respective OSS licenses).
"""
from __future__ import annotations

RECIPES = {'esphome': {'install': 'pip install esphome', 'run': 'esphome run device.yaml', 'best': ['yaml devices', 'OTA updates', 'wifi fallback ap']}, 'tasmota': {'install': 'flash via web', 'run': 'web UI', 'best': ['rules engine', 'templates per device', 'MQTT']}, 'home-assistant': {'install': 'HA OS', 'run': 'dashboard', 'best': ['automations yaml', 'zigbee2mqtt', 'backup snapshots']}}


def list_items():
    return sorted(RECIPES)


def recipe(name: str) -> str:
    r = RECIPES.get(name.lower())
    if not r:
        return "❌ Unknown. Have: " + ", ".join(list_items())
    out = ["⚡ " + name.upper()]
    for k, v in r.items():
        out.append("%s: %s" % (k, v))
    return "\n".join(out)


if __name__ == "__main__":
    import sys
    print(recipe(sys.argv[1]) if len(sys.argv) > 1
          else "Items: " + ", ".join(list_items()))
