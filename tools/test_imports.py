"""Import smoke check for brain/*_integration.py modules.

Runs only when executed directly, so unittest discovery never triggers it.
"""
import importlib
import os
import sys

slugs = ['mcp_typescript_sdk', 'opentelemetry', 'vercel_ai_sdk', 'anthropic_sdk',
         'claude_code', 'gemini_cli', 'goose', 'firecracker', 'gvisor',
         'wasmtime', 'llama_cpp', 'semgrep', 'gitleaks', 'trivy']


def main() -> int:
    failed = 0
    for slug in slugs:
        mod_path = os.path.join('brain', f'{slug}_integration.py')
        has_file = os.path.exists(mod_path)
        print(f"{slug:25s} file={has_file}", end=" -> ")

        if not has_file:
            print("NO FILE")
            continue

        sys.modules.pop(f'brain.{slug}_integration', None)
        try:
            mod = importlib.import_module(f'brain.{slug}_integration')
            info_fn = getattr(mod, 'get_info', None) or getattr(
                mod, f'{slug}_get_info', None)
            info = info_fn() if callable(info_fn) else {}
            print(f"OK get_info={info.get('name', '?')}")
        except Exception as e:
            failed += 1
            print(f"FAILED: {e}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
