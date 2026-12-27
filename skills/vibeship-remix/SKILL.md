---
name: vibeship-remix
description: "Remix framework"
keywords: [framework, frameworks, remix]
category: Frameworks
source: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)#/frameworks/remix
imported: 2026-10-31T23:18:42
allowed-tools: [skills, capabilities]
---

# frameworks/remix

**Category:** Frameworks

## Decision tree
- Use this skill when the user mentions: framework, frameworks, remix
- Steps:
1. Review the skill brief: Remix framework
2. Check OKTIMAS tool coverage (`skills search` + `capabilities`) and reuse existing tools before building anything new.
3. Plan the smallest working version — one file, one tool, one command.
4. Build it and add a test in tests/ that proves it works.
5. Report what changed and how to undo it.

## Trigger lines
- Remix framework

## Quality gates
1. A test in tests/ passes that exercises the built feature.
2. No existing OKTIMAS tool was duplicated.
3. Source attribution kept: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)

## Safety
- Read-only by default; writes only inside the OKTIMAS project.
- Never run network calls without Hassan's approval.
