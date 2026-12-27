# -*- coding: utf-8 -*-
"""Probe: which offline deterministic capability works in each installed framework."""
import asyncio
import sys


def p(name, fn):
    try:
        print("OK  ", name, "->", str(fn())[:160])
    except Exception as exc:
        print("FAIL", name, "->", type(exc).__name__, str(exc)[:160])


# ---- langchain ----
def lc():
    from langchain_core.prompts import PromptTemplate
    from langchain_core.runnables import RunnableLambda, RunnableParallel
    t = PromptTemplate.from_template("Hi {name}, {n} times")
    out = t.invoke({"name": "Hassan", "n": 3})
    chain = RunnableLambda(lambda x: x * 2) | RunnableLambda(lambda x: x + 1)
    return (getattr(out, "text", str(out))[:40], chain.invoke(5),
            RunnableParallel(a=RunnableLambda(lambda x: x + 1),
                             b=RunnableLambda(lambda x: x * 10)).invoke(2))
p("langchain", lc)


# ---- langgraph ----
def lg():
    from typing import Annotated, TypedDict
    import operator
    from langgraph.graph import StateGraph, START, END

    class S(TypedDict, total=False):
        x: int
        trace: Annotated[list, operator.add]

    g = StateGraph(S)
    g.add_node("inc", lambda s: {"x": s["x"] + 1, "trace": ["inc"]})
    g.add_node("dbl", lambda s: {"x": s["x"] * 2, "trace": ["dbl"]})
    g.add_edge(START, "inc")
    g.add_edge("inc", "dbl")
    g.add_edge("dbl", END)
    app = g.compile()
    return app.invoke({"x": 1, "trace": []})
p("langgraph", lg)


# ---- langgraph checkpointer ----
def lg2():
    from typing import Annotated, TypedDict
    import operator
    from langgraph.graph import StateGraph, START, END
    from langgraph.checkpoint.memory import InMemorySaver

    class S(TypedDict, total=False):
        x: int
        trace: Annotated[list, operator.add]

    g = StateGraph(S)
    g.add_node("inc", lambda s: {"x": s["x"] + 1, "trace": ["inc"]})
    g.add_edge(START, "inc")
    g.add_edge("inc", END)
    app = g.compile(checkpointer=InMemorySaver())
    cfg = {"configurable": {"thread_id": "t1"}}
    r1 = app.invoke({"x": 1, "trace": []}, cfg)
    r2 = app.invoke({"x": r1["x"], "trace": []}, cfg)
    st = app.get_state(cfg)
    return (r1["x"], r2["x"], len(st.values.get("trace", [])))
p("langgraph-checkpoint", lg2)


# ---- autogen_agentchat conditions ----
def ag():
    from autogen_agentchat.conditions import MaxMessageTermination, TextMentionTermination
    from autogen_agentchat.messages import TextMessage
    t = MaxMessageTermination(2) | TextMentionTermination("TERMINATE")

    async def go():
        m1 = [TextMessage(content="hello", source="u")]
        m2 = m1 + [TextMessage(content="TERMINATE", source="a")]
        a = await t.terminated(m1)
        b = await t.terminated(m2)
        return (a, b, t.reset())
    return asyncio.run(go())
p("autogen-conditions", ag)


# ---- openai agents ----
def oa():
    from agents import Agent, function_tool

    @function_tool
    def add(a: int, b: int) -> int:
        """Add two numbers."""
        return a + b

    ag = Agent(name="tester", instructions="be brief", tools=[add])
    schema = add.params_json_schema if hasattr(add, "params_json_schema") else None
    return (ag.name, add.name, sorted((schema or {}).get("properties", {})), getattr(add, "description", "")[:30])
p("openai-agents", oa)


# ---- smolagents ----
def sm():
    from smolagents import Tool
    from smolagents.local_python_executor import LocalPythonExecutor

    class AddTool(Tool):
        name = "add"
        description = "add two ints"
        inputs = {"a": {"type": "integer", "description": "first"},
                  "b": {"type": "integer", "description": "second"}}
        output_type = "integer"

        def forward(self, a, b):
            return a + b

    t = AddTool()
    ex = LocalPythonExecutor(additional_authorized_imports=["math"])
    ex.send_tools({})
    res = ex("import math\ny = math.sqrt(16) + 2\ny")
    return (t(2, 3), res.output, getattr(res, "exit_code", None))
p("smolagents", sm)


# ---- pydantic_ai ----
def pa():
    from pydantic_ai import Agent
    from pydantic_ai.models.test import TestModel

    agent = Agent(TestModel(), instructions="answer briefly")
    r = agent.run_sync("what is 2+2?")
    return (r.output, r.usage.requests)
p("pydantic-ai", pa)


# ---- haystack ----
def hs():
    from haystack import Pipeline, Document, component
    from haystack.components.preprocessors import DocumentSplitter

    splitter = DocumentSplitter(split_by="word", split_length=2)
    pipe = Pipeline()
    pipe.add_component("splitter", splitter)
    out = pipe.run({"splitter": {"documents": [Document(content="one two three four five")]}})
    return [d.content for d in out["splitter"]["documents"]]
p("haystack", hs)
