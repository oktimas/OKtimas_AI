---
name: vibeship-godot-development
description: "Godot 4, GDScript, best practices"
keywords: [development, game, game-dev, gdscript, godot, godot-development, practices]
category: Game Development
source: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)#/game-dev/godot-development
imported: 2026-10-31T23:18:41
allowed-tools: [skills, capabilities]
---

# game-dev/godot-development

**Category:** Game Development

## Decision tree
- Use this skill when the user mentions: development, game, game-dev, gdscript, godot, godot-development
- Steps:
1. Review the skill brief: Godot 4, GDScript, best practices
2. Check OKTIMAS tool coverage (`skills search` + `capabilities`) and reuse existing tools before building anything new.
3. Plan the smallest working version — one file, one tool, one command.
4. Build it and add a test in tests/ that proves it works.
5. Report what changed and how to undo it.

## Trigger lines
- Godot 4, GDScript, best practices

## Quality gates
1. A test in tests/ passes that exercises the built feature.
2. No existing OKTIMAS tool was duplicated.
3. Source attribution kept: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)

## Safety
- Read-only by default; writes only inside the OKTIMAS project.
- Never run network calls without Hassan's approval.
