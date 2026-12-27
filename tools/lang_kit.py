"""Languages Kit — cpython/go/rust/rustlings/cpp-core-guidelines.

Wave batch auto-generated kit (house-pattern adapters). Offline-safe.
Credits: patterns inspired by upstream repos (respective OSS licenses).
"""
from __future__ import annotations

RECIPES = {'cpython': {'install': 'source build: ./configure && make', 'run': 'python', 'best': ['read CPython source for internals', 'GIL notes for perf']}, 'go': {'install': 'official installer', 'run': 'go run main.go', 'best': ['goroutines+channels', 'error wrapping %w', 'go test -race']}, 'rust': {'install': 'rustup', 'run': 'cargo run', 'best': ['ownership first', 'Result<> over panics', 'clippy in CI']}, 'rustlings': {'install': 'cargo install rustlings', 'run': 'rustlings', 'best': ['do exercises in order — ownership→traits→lifetimes']}, 'cpp-guidelines': {'install': 'read-only reference', 'run': 'n/a', 'best': ['RAII', 'span/gsl', 'no raw new/delete']}}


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
