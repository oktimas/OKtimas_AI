---
name: vibeship-multi-agent-orchestration
description: "Coordinate multiple AI agents"
keywords: [agents, ai-agents, automation, coordinate, multi-agent-orchestration, multiple]
category: AI Agents & Automation
source: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)#/ai-agents/multi-agent-orchestration
imported: 2026-10-31T23:18:40
allowed-tools: [skills, capabilities]
---

# ai-agents/multi-agent-orchestration

**Category:** AI Agents & Automation

## Decision tree
- Use this skill when the user mentions: agents, ai-agents, automation, coordinate, multi-agent-orchestration, multiple
- Steps:
1. Review the skill brief: Coordinate multiple AI agents
2. Check OKTIMAS tool coverage (`skills search` + `capabilities`) and reuse existing tools before building anything new.
3. Plan the smallest working version — one file, one tool, one command.
4. Build it and add a test in tests/ that proves it works.
5. Report what changed and how to undo it.

## Trigger lines
- Coordinate multiple AI agents

## Quality gates
1. A test in tests/ passes that exercises the built feature.
2. No existing OKTIMAS tool was duplicated.
3. Source attribution kept: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)

## Safety
- Read-only by default; writes only inside the OKTIMAS project.
- Never run network calls without Hassan's approval.
