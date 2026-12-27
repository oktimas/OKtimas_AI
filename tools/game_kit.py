"""Game Kit — godot/bevy/phaser patterns.

Wave batch auto-generated kit (house-pattern adapters). Offline-safe.
Credits: patterns inspired by upstream repos (respective OSS licenses).
"""
from __future__ import annotations

RECIPES = {'godot': {'install': 'godot editor', 'run': 'editor', 'best': ['scenes as components', 'signals for events', 'GDScript typed']}, 'bevy': {'install': 'cargo add bevy', 'run': 'cargo run', 'best': ['ECS all the way', 'system ordering', 'plugin per feature']}, 'phaser': {'install': 'npm i phaser', 'run': 'vite dev', 'best': ['scenes', 'arcade physics', 'texture atlas']}}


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
