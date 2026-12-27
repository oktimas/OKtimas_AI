---
name: vibeship-disaster-recovery
description: "DR planning"
keywords: [architecture, disaster-recovery, enterprise, planning]
category: Enterprise Architecture
source: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)#/enterprise/disaster-recovery
imported: 2026-10-31T23:18:43
allowed-tools: [skills, capabilities]
---

# enterprise/disaster-recovery

**Category:** Enterprise Architecture

## Decision tree
- Use this skill when the user mentions: architecture, disaster-recovery, enterprise, planning
- Steps:
1. Review the skill brief: DR planning
2. Check OKTIMAS tool coverage (`skills search` + `capabilities`) and reuse existing tools before building anything new.
3. Plan the smallest working version — one file, one tool, one command.
4. Build it and add a test in tests/ that proves it works.
5. Report what changed and how to undo it.

## Trigger lines
- DR planning

## Quality gates
1. A test in tests/ passes that exercises the built feature.
2. No existing OKTIMAS tool was duplicated.
3. Source attribution kept: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)

## Safety
- Read-only by default; writes only inside the OKTIMAS project.
- Never run network calls without Hassan's approval.
