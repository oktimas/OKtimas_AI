"""Roadmap doc for multi-feature integration wave.

Tracks: crew (CrewAI), gc (AutoGen pattern — archived upstream),
flow (LangGraph), mem (mem0), feature (decision helper).
"""

WAVE_8 = {
    "wave": 8,
    "title": "Multi-feature framework integration",
    "status": "complete",
    "layers": {
        "crew": {"pattern": "role-based crews (CrewAI)", "tests": 6},
        "gc": {"pattern": "group chat (AutoGen pattern)", "tests": 5},
        "flow": {"pattern": "state graph (LangGraph)", "tests": 6},
        "mem": {"pattern": "persistent memory (mem0)", "tests": 5},
        "repo": {"pattern": "framework decision helper", "tests": 6},
    },
    "wiring": "master_brain routes: crew|gc|flow|mem|repo",
    "total_tests": 28,
}

if __name__ == "__main__":
    import json
    print(json.dumps(WAVE_8, indent=2, ensure_ascii=False))
