---
name: vibeship-ground-station-ops
description: "Ground operations"
keywords: [aerospace, ground, ground-station-ops, operations, space]
category: Space & Aerospace
source: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)#/space/ground-station-ops
imported: 2026-10-31T23:18:43
allowed-tools: [skills, capabilities]
---

# space/ground-station-ops

**Category:** Space & Aerospace

## Decision tree
- Use this skill when the user mentions: aerospace, ground, ground-station-ops, operations, space
- Steps:
1. Review the skill brief: Ground operations
2. Check OKTIMAS tool coverage (`skills search` + `capabilities`) and reuse existing tools before building anything new.
3. Plan the smallest working version — one file, one tool, one command.
4. Build it and add a test in tests/ that proves it works.
5. Report what changed and how to undo it.

## Trigger lines
- Ground operations

## Quality gates
1. A test in tests/ passes that exercises the built feature.
2. No existing OKTIMAS tool was duplicated.
3. Source attribution kept: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)

## Safety
- Read-only by default; writes only inside the OKTIMAS project.
- Never run network calls without Hassan's approval.
