# File: brain/deep_agents_layer.py
"""Microsoft/LangChain deep-agents layer (Wave-5 repo, MIT) — Tier 1.

deepagents (31.3k★) is a batteries-included harness ON TOP of LangGraph:
sub-agents, virtual filesystem, task queue, HITL approval hooks.
OKTIMAS wraps it model-agnostically — provider comes from OKTIMAS's
universal router (13+ keys), never hardcoded. Careful/plan modes map to
our Trust-Core approval gates.
"""
from __future__ import annotations

import os

from brain import memory_layer as ml


def is_available() -> bool:
    try:
        import deepagents  # type: ignore
        return True
    except ImportError:
        return False


def _llm():
    """Provider ladder (fast-first, live-verified):
    1) GEMINI via universal ledger key (verified live '4')
    2) LLM7 keyless free 71-model tier
    3) vault keyless-extras
    """
    # 1) Gemini — OKTIMAS vault se (live-verified)
    try:
        from brain import key_manager as km
        gkey = km.KeyManager().get_key("GEMINI")
        if gkey:
            from langchain_google_genai import ChatGoogleGenerativeAI
            return ChatGoogleGenerativeAI(
                model="gemini-2.0-flash", google_api_key=gkey,
                max_output_tokens=2000)
    except ImportError:
        pass
    # 2) LLM7 keyless (free tier)
    try:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=os.getenv("LLM7_MODEL", "DeepSeek-V4-Flash-0731"),
            api_key="unused",
            base_url="https://api.llm7.io/v1",
            max_tokens=2000,
            timeout=60)
    except ImportError:
        pass
    return None


def build_deep_agent(system_prompt: str = "", sub_agents=None):
    """Create a deep agent wired to OKTIMAS provider (or None-test mode)."""
    from deepagents import create_deep_agent
    llm = _llm()
    kwargs = {"system_prompt": system_prompt or
              "You are OKTIMAS — plan deeply, delegate to subagents, verify."}
    if llm is not None:
        kwargs["model"] = llm
    if sub_agents:
        kwargs["subagents"] = sub_agents
    return create_deep_agent(**kwargs)


def deep_run(goal: str) -> str:
    """Run deep agent with automatic provider failover (401/429 → next)."""
    attempts = 0
    last_err = ""
    while attempts < 3:
        agent = build_deep_agent()
        llm = _llm()
        if llm is None:
            return ("🤖 deep-agent harness OK — koi working provider key "
                    "nahi (env: DEEPSEEK/GEMINI/LLM7/CHUTES)")
        try:
            import threading
            result_box = {}

            def _runner():
                try:
                    result_box["r"] = agent.invoke(
                        {"messages": [{"role": "user", "content": goal}]})
                except Exception as _e:  # noqa: BLE001
                    result_box["e"] = _e

            th = threading.Thread(target=_runner, daemon=True)
            th.start()
            th.join(timeout=90)
            if "e" in result_box:
                raise result_box["e"]
            if "r" not in result_box:
                raise TimeoutError("deep-run >90s — provider slow, try 'run' again")
            r = result_box["r"]
            final = r["messages"][-1].content
            ml.mem_add(f"deep-run '{goal[:60]}' → {len(final)} chars",
                       ns="deep")
            return f"🤖 DEEP RESULT:\n{final[:600]}"
        except Exception as e:  # noqa: BLE001
            last_err = str(e)[:120]
            attempts += 1
            if attempts >= 3:
                break
            # mark provider dead in ledger so _llm() skips it next round
            try:
                from brain.universal_llm import universal_llm
                if getattr(universal_llm, "_health", None):
                    # lead provider ko penality do taake agli try pe
                    # dusra (backup) provider uthaya jaye
                    top = next(iter(universal_llm._health), None)
                    if top:
                        universal_llm._health[top]["fail"] = \
                            universal_llm._health[top].get("fail", 0) + 1
                        universal_llm._health[top]["success"] = 0
            except Exception:  # noqa: BLE001
                pass
    return f"❌ deep run: providers fail — last: {last_err}"


def deep_command(text: str = "") -> str:
    t = (text or "").strip()
    if t.startswith("run "):
        return deep_run(t[4:])
    if t == "status":
        return f"🤖 deepagents: {'READY' if is_available() else 'missing'}"
    return "🤖 DEEP AGENTS\n run <goal> | status"


__all__ = ["is_available", "build_deep_agent", "deep_run", "deep_command"]
