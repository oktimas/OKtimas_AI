---
name: vibeship-web3-community
description: "Crypto/Web3 community building"
keywords: [building, community, crypto, web3, web3-community]
category: Community Building
source: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)#/community/web3-community
imported: 2026-10-31T23:18:42
allowed-tools: [skills, capabilities]
---

# community/web3-community

**Category:** Community Building

## Decision tree
- Use this skill when the user mentions: building, community, crypto, web3, web3-community
- Steps:
1. Review the skill brief: Crypto/Web3 community building
2. Check OKTIMAS tool coverage (`skills search` + `capabilities`) and reuse existing tools before building anything new.
3. Plan the smallest working version — one file, one tool, one command.
4. Build it and add a test in tests/ that proves it works.
5. Report what changed and how to undo it.

## Trigger lines
- Crypto/Web3 community building

## Quality gates
1. A test in tests/ passes that exercises the built feature.
2. No existing OKTIMAS tool was duplicated.
3. Source attribution kept: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)

## Safety
- Read-only by default; writes only inside the OKTIMAS project.
- Never run network calls without Hassan's approval.
