---
name: vibeship-ros2-robotics
description: "ROS2 robotics"
keywords: [hardware, robotics, ros2, ros2-robotics]
category: Hardware & Robotics
source: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)#/hardware/ros2-robotics
imported: 2026-10-31T23:18:43
allowed-tools: [skills, capabilities]
---

# hardware/ros2-robotics

**Category:** Hardware & Robotics

## Decision tree
- Use this skill when the user mentions: hardware, robotics, ros2, ros2-robotics
- Steps:
1. Review the skill brief: ROS2 robotics
2. Check OKTIMAS tool coverage (`skills search` + `capabilities`) and reuse existing tools before building anything new.
3. Plan the smallest working version — one file, one tool, one command.
4. Build it and add a test in tests/ that proves it works.
5. Report what changed and how to undo it.

## Trigger lines
- ROS2 robotics

## Quality gates
1. A test in tests/ passes that exercises the built feature.
2. No existing OKTIMAS tool was duplicated.
3. Source attribution kept: https://github.com/vibeforge1111/vibeship-spawner-skills (Skills Directory)

## Safety
- Read-only by default; writes only inside the OKTIMAS project.
- Never run network calls without Hassan's approval.
