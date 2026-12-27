---
name: vibeship-documentation-that-slaps
description: "Engaging documentation"
keywords: [creative, documentation, documentation-that-slaps, engaging]
category: Creative & Fun
source: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)#/creative/documentation-that-slaps
imported: 2026-10-31T23:18:41
allowed-tools: [skills, capabilities]
---

# creative/documentation-that-slaps

**Category:** Creative & Fun

## Decision tree
- Use this skill when the user mentions: creative, documentation, documentation-that-slaps, engaging
- Steps:
1. Review the skill brief: Engaging documentation
2. Check OKTIMAS tool coverage (`skills search` + `capabilities`) and reuse existing tools before building anything new.
3. Plan the smallest working version — one file, one tool, one command.
4. Build it and add a test in tests/ that proves it works.
5. Report what changed and how to undo it.

## Trigger lines
- Engaging documentation

## Quality gates
1. A test in tests/ passes that exercises the built feature.
2. No existing OKTIMAS tool was duplicated.
3. Source attribution kept: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)

## Safety
- Read-only by default; writes only inside the OKTIMAS project.
- Never run network calls without Hassan's approval.
