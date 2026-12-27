"""AI-Builder Kit — gpt4all/jan/lobe-chat/anything-llm patterns.

Wave batch auto-generated kit (house-pattern adapters). Offline-safe.
Credits: patterns inspired by upstream repos (respective OSS licenses).
"""
from __future__ import annotations

RECIPES = {'gpt4all': {'install': 'desktop app', 'run': 'local models', 'best': ['GGUF models', 'N=3-4 threads on 8GB']}, 'jan': {'install': 'desktop app', 'run': 'local API server', 'best': ['openai-compatible local API', 'model hub']}, 'lobe-chat': {'install': 'docker or vercel', 'run': 'web', 'best': ['plugin marketplace', 'multi-model providers']}, 'anything-llm': {'install': 'docker', 'run': 'web', 'best': ['workspace docs RAG', 'embed + LLM decoupled']}}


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
