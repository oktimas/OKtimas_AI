---
name: vibeship-course-creation
description: "Create and structure online courses"
keywords: [course-creation, courses, education, learning, online, structure]
category: Education & Learning
source: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)#/education/course-creation
imported: 2026-10-31T23:18:42
allowed-tools: [skills, capabilities]
---

# education/course-creation

**Category:** Education & Learning

## Decision tree
- Use this skill when the user mentions: course-creation, courses, education, learning, online, structure
- Steps:
1. Review the skill brief: Create and structure online courses
2. Check OKTIMAS tool coverage (`skills search` + `capabilities`) and reuse existing tools before building anything new.
3. Plan the smallest working version — one file, one tool, one command.
4. Build it and add a test in tests/ that proves it works.
5. Report what changed and how to undo it.

## Trigger lines
- Create and structure online courses

## Quality gates
1. A test in tests/ passes that exercises the built feature.
2. No existing OKTIMAS tool was duplicated.
3. Source attribution kept: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)

## Safety
- Read-only by default; writes only inside the OKTIMAS project.
- Never run network calls without Hassan's approval.
