"""Mobile Kit — flutter/react-native/expo/android-jetpack.

Wave batch auto-generated kit (house-pattern adapters). Offline-safe.
Credits: patterns inspired by upstream repos (respective OSS licenses).
"""
from __future__ import annotations

RECIPES = {'flutter': {'install': 'flutter create myapp', 'run': 'flutter run', 'best': ['widget composition', 'provider/riverpod state', 'const widgets']}, 'react-native': {'install': 'npx create-expo-app myapp', 'run': 'npx expo start', 'best': ['Expo for speed', 'FlatList for lists', 'Hermes engine']}, 'expo': {'install': 'npx create-expo-app myapp', 'run': 'npx expo start --tunnel', 'best': ['EAS build for stores', 'expo-router for nav']}, 'android-compose': {'install': 'Android Studio + Compose template', 'run': 'gradle run', 'best': ['state hoisting', 'Compose UI best-practice samples']}}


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
