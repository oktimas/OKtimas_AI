---
name: vibeship-smart-contract-auditor
description: "Security auditing"
keywords: [auditing, blockchain, security, smart-contract-auditor, web3]
category: Blockchain & Web3
source: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)#/blockchain/smart-contract-auditor
imported: 2026-10-31T23:18:41
allowed-tools: [skills, capabilities]
---

# blockchain/smart-contract-auditor

**Category:** Blockchain & Web3

## Decision tree
- Use this skill when the user mentions: auditing, blockchain, security, smart-contract-auditor, web3
- Steps:
1. Review the skill brief: Security auditing
2. Check OKTIMAS tool coverage (`skills search` + `capabilities`) and reuse existing tools before building anything new.
3. Plan the smallest working version — one file, one tool, one command.
4. Build it and add a test in tests/ that proves it works.
5. Report what changed and how to undo it.

## Trigger lines
- Security auditing

## Quality gates
1. A test in tests/ passes that exercises the built feature.
2. No existing OKTIMAS tool was duplicated.
3. Source attribution kept: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)

## Safety
- Read-only by default; writes only inside the OKTIMAS project.
- Never run network calls without Hassan's approval.
