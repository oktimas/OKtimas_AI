---
name: vibeship-spacecraft-systems
description: "Spacecraft engineering"
keywords: [aerospace, engineering, space, spacecraft, spacecraft-systems]
category: Space & Aerospace
source: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)#/space/spacecraft-systems
imported: 2026-10-31T23:18:43
allowed-tools: [skills, capabilities]
---

# space/spacecraft-systems

**Category:** Space & Aerospace

## Decision tree
- Use this skill when the user mentions: aerospace, engineering, space, spacecraft, spacecraft-systems
- Steps:
1. Review the skill brief: Spacecraft engineering
2. Check OKTIMAS tool coverage (`skills search` + `capabilities`) and reuse existing tools before building anything new.
3. Plan the smallest working version — one file, one tool, one command.
4. Build it and add a test in tests/ that proves it works.
5. Report what changed and how to undo it.

## Trigger lines
- Spacecraft engineering

## Quality gates
1. A test in tests/ passes that exercises the built feature.
2. No existing OKTIMAS tool was duplicated.
3. Source attribution kept: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)

## Safety
- Read-only by default; writes only inside the OKTIMAS project.
- Never run network calls without Hassan's approval.
