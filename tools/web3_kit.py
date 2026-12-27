"""Web3 Kit — solidity/foundry/openzeppelin patterns.

Wave batch auto-generated kit (house-pattern adapters). Offline-safe.
Credits: patterns inspired by upstream repos (respective OSS licenses).
"""
from __future__ import annotations

RECIPES = {'foundry': {'install': 'curl install script / foundryup', 'run': 'forge test', 'best': ['fuzz tests', 'invariant tests', 'gas snapshots']}, 'solidity': {'install': 'solc via foundry', 'run': 'forge build', 'best': ['checks-effects-interactions', 'reentrancy guards', 'events']}, 'openzeppelin': {'install': 'forge install OpenZeppelin/openzeppelin-contracts', 'run': 'import in contracts', 'best': ['use audited contracts', 'Ownable/AccessControl']}}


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
