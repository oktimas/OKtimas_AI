"""
OKTIMAS 24/7 BACKGROUND AUTO-LEARNER v100
======================================================================
Duniya ka sab se powerful autonomous learning engine:
  - Scans GitHub trending AI projects, research updates, and tools
  - Zero-credit usage: Uses free-tier LLM chains (Groq / Cerebras / Free models)
  - Automatically indexes insights into Vector Vault
  - Runs in background threads without blocking user requests.
"""
import time
import threading
from datetime import datetime

_LEARNER_THREAD = None
_RUNNING = False


def _learn_cycle():
    from brain.vector_vault import store_memory
    from tools.github_pro import search_repositories

    topics = [
        "autonomous AI agents framework",
        "LLM reasoning chain of thought",
        "AI web scraper browser automation",
        "quantitative algorithmic trading python",
        "agentic workflow orchestration DAG"
    ]

    for topic in topics:
        try:
            repos_res = search_repositories(topic, sort="stars", limit=3)
            if repos_res and not repos_res.startswith("❌"):
                store_memory(
                    topic=f"Auto-Research: {topic}",
                    content=repos_res[:1500],
                    category="auto_learning",
                    metadata={"source": "github_auto_scan", "timestamp": datetime.now().isoformat()}
                )
        except Exception:
            pass
        time.sleep(2)


def start_auto_learner(interval_seconds=3600):
    """Background auto-learning thread start karta hai."""
    global _LEARNER_THREAD, _RUNNING
    if _RUNNING:
        return "⚠️ Auto-Learner pehle se active hai."

    _RUNNING = True

    def loop():
        while _RUNNING:
            _learn_cycle()
            for _ in range(int(interval_seconds)):
                if not _RUNNING:
                    break
                time.sleep(1)

    _LEARNER_THREAD = threading.Thread(target=loop, daemon=True)
    _LEARNER_THREAD.start()
    return "🚀 [OKTIMAS 24/7 AUTO-LEARNER]: Background learning loop started!"


def stop_auto_learner():
    global _RUNNING
    _RUNNING = False
    return "🛑 [OKTIMAS AUTO-LEARNER]: Background learning stopped."


def auto_learner_status():
    global _RUNNING
    status_str = "ACTIVE (Running in Background)" if _RUNNING else "IDLE (Stopped)"
    return f"🔄 **Auto-Learner Status:** {status_str}"
