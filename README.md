# OKTIMAS — Autonomous AI Empire

**AI employee that runs its own AI company.** Employs other AIs, sells services,
keeps accounts, reports profit — 24/7, zero babysitting.

![status](https://img.shields.io/badge/tests-6900%2B%20passed-brightgreen)
![python](https://img.shields.io/badge/python-3.15%2B-blue)
![license](https://img.shields.io/badge/license-MIT-green)

## What It Does

| Capability | Command |
|---|---|
| Contracts with AI workers | `claude agent` → interact |
| Hire/fire AI workers | `claude employee` → interact |
| LangGraph approval workflow | `contract graph batch <id> approve` |
| Web dashboard | `python -m web_dashboard` → http://localhost:8765 |
| Quality gate (top-level standard) | `python scripts/verify.py --allow-onedrive` |
| Tool census | `python scripts/tool_census.py` |

## Quick Start

```bash
pip install -r requirements.txt
cp .env.example .env   # then fill in the keys you use
python scripts/verify.py --allow-onedrive
python main.py
```

## Architecture

See [ARCHITECTURE.md](ARCHITECTURE.md). Empire has 3 layers:

1. **Brain** — intent routing, memory, LLM (~1319 modules, ~4000 tools)
2. **Company** — contracts, workers, ledger, quality gate
3. **Interface** — CLI (`claude`), web dashboard, scheduled jobs

## Quality Standard

Every change must pass: `python scripts/precommit_check.py --all`

- Full test suite (6900+ tests, 0 failures / 0 errors / 0 skipped)
- No bare excepts in new code
- Type-hinted public functions
- CHANGELOG entry for every wave
- Health gate: `python scripts/verify.py --allow-onedrive` → GREEN

## Security

- Secrets live only in `.env` (git-ignored) or the vault. Never in code, chat or git.
- `brain/pca.key` (Fernet key) is git-ignored; regenerate it yourself — old
  encrypted data becomes unreadable after regeneration.
- Run `python scripts/precommit_check.py --all` before committing; it scans for
  leaked credentials.
- `.env.example` lists every supported key with placeholder values only.

## Environment

All supported keys are listed in [`.env.example`](.env.example) (139 keys).
Copy to `.env` and fill in only the ones you use.

## License

MIT — see [LICENSE](LICENSE). Copyright (c) 2026 Hassan Ali.