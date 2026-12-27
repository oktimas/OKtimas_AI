---
name: vibeship-sentiment-analysis-trading
description: "Market sentiment"
keywords: [market, quant, sentiment, sentiment-analysis-trading, trading]
category: Trading & Quant
source: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)#/trading/sentiment-analysis-trading
imported: 2026-10-31T23:18:43
allowed-tools: [skills, capabilities]
---

# trading/sentiment-analysis-trading

**Category:** Trading & Quant

## Decision tree
- Use this skill when the user mentions: market, quant, sentiment, sentiment-analysis-trading, trading
- Steps:
1. Review the skill brief: Market sentiment
2. Check OKTIMAS tool coverage (`skills search` + `capabilities`) and reuse existing tools before building anything new.
3. Plan the smallest working version — one file, one tool, one command.
4. Build it and add a test in tests/ that proves it works.
5. Report what changed and how to undo it.

## Trigger lines
- Market sentiment

## Quality gates
1. A test in tests/ passes that exercises the built feature.
2. No existing OKTIMAS tool was duplicated.
3. Source attribution kept: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)

## Safety
- Read-only by default; writes only inside the OKTIMAS project.
- Never run network calls without Hassan's approval.
