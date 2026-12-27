---
name: vibeship-education-platforms
description: "Platform selection and setup"
keywords: [education, education-platforms, learning, platform, selection, setup]
category: Education & Learning
source: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)#/education/education-platforms
imported: 2026-10-31T23:18:42
allowed-tools: [skills, capabilities]
---

# education/education-platforms

**Category:** Education & Learning

## Decision tree
- Use this skill when the user mentions: education, education-platforms, learning, platform, selection, setup
- Steps:
1. Review the skill brief: Platform selection and setup
2. Check OKTIMAS tool coverage (`skills search` + `capabilities`) and reuse existing tools before building anything new.
3. Plan the smallest working version — one file, one tool, one command.
4. Build it and add a test in tests/ that proves it works.
5. Report what changed and how to undo it.

## Trigger lines
- Platform selection and setup

## Quality gates
1. A test in tests/ passes that exercises the built feature.
2. No existing OKTIMAS tool was duplicated.
3. Source attribution kept: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)

## Safety
- Read-only by default; writes only inside the OKTIMAS project.
- Never run network calls without Hassan's approval.
