---
name: vibeship-stakeholder-comms
description: "Stakeholder updates"
keywords: [communications, stakeholder, stakeholder-comms, updates]
category: Communications
source: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)#/communications/stakeholder-comms
imported: 2026-10-31T23:18:43
allowed-tools: [skills, capabilities]
---

# communications/stakeholder-comms

**Category:** Communications

## Decision tree
- Use this skill when the user mentions: communications, stakeholder, stakeholder-comms, updates
- Steps:
1. Review the skill brief: Stakeholder updates
2. Check OKTIMAS tool coverage (`skills search` + `capabilities`) and reuse existing tools before building anything new.
3. Plan the smallest working version — one file, one tool, one command.
4. Build it and add a test in tests/ that proves it works.
5. Report what changed and how to undo it.

## Trigger lines
- Stakeholder updates

## Quality gates
1. A test in tests/ passes that exercises the built feature.
2. No existing OKTIMAS tool was duplicated.
3. Source attribution kept: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)

## Safety
- Read-only by default; writes only inside the OKTIMAS project.
- Never run network calls without Hassan's approval.
