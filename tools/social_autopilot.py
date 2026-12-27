"""
OKTIMAS Social Media Autopilot Engine
Autonomous content generation, campaign planning, and distribution queues for LinkedIn, Twitter/X, and professional media.
Zero API cost - operates via autonomous draft queues and automated headless dispatching.
"""

import json
import os
import time

SOCIAL_QUEUE_FILE = os.path.join("brain", "social_queue.json")

def _load_queue():
    if os.path.exists(SOCIAL_QUEUE_FILE):
        try:
            with open(SOCIAL_QUEUE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []

def _save_queue(queue):
    os.makedirs(os.path.dirname(SOCIAL_QUEUE_FILE), exist_ok=True)
    with open(SOCIAL_QUEUE_FILE, "w", encoding="utf-8") as f:
        json.dump(queue, f, indent=2)

def schedule_post(platform: str, content: str, scheduled_time: str = "immediate") -> dict:
    """Schedule or stage an autonomous social media post."""
    platform = (platform or "linkedin").lower().strip()
    if not content:
        return {"status": "error", "message": "Content cannot be empty."}

    post_item = {
        "id": f"post_{int(time.time()*1000)}",
        "platform": platform,
        "content": content,
        "scheduled_time": scheduled_time,
        "status": "queued",
        "created_at": time.strftime("%Y-%m-%d %H:%M:%S")
    }

    queue = _load_queue()
    queue.append(post_item)
    _save_queue(queue)

    return {
        "status": "success",
        "message": f"Post successfully staged for {platform.capitalize()}",
        "post": post_item
    }

def get_scheduled_posts(platform: str = "all") -> dict:
    """Retrieve queued and staged social posts."""
    queue = _load_queue()
    if platform and platform != "all":
        queue = [p for p in queue if p.get("platform") == platform.lower()]
    return {
        "status": "success",
        "count": len(queue),
        "posts": queue
    }

def run_social_autopilot(action="schedule", platform="linkedin", content="", scheduled_time="immediate"):
    """Entrypoint for tool registry."""
    if action == "list":
        return get_scheduled_posts(platform=platform)
    return schedule_post(platform=platform, content=content, scheduled_time=scheduled_time)
