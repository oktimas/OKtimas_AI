---
name: vibeship-code-quality
description: "Code quality principles"
keywords: [code, code-quality, mind, principles, quality, thinking]
category: Mind & Thinking
source: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)#/mind/code-quality
imported: 2026-10-31T23:18:42
allowed-tools: [skills, capabilities]
---

# mind/code-quality

**Category:** Mind & Thinking

## Decision tree
- Use this skill when the user mentions: code, code-quality, mind, principles, quality, thinking
- Steps:
1. Review the skill brief: Code quality principles
2. Check OKTIMAS tool coverage (`skills search` + `capabilities`) and reuse existing tools before building anything new.
3. Plan the smallest working version — one file, one tool, one command.
4. Build it and add a test in tests/ that proves it works.
5. Report what changed and how to undo it.

## Trigger lines
- Code quality principles

## Quality gates
1. A test in tests/ passes that exercises the built feature.
2. No existing OKTIMAS tool was duplicated.
3. Source attribution kept: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)

## Safety
- Read-only by default; writes only inside the OKTIMAS project.
- Never run network calls without Hassan's approval.
