# -*- coding: utf-8 -*-
"""Probe wave-2 real libraries for offline deterministic capabilities."""
import sys


def p(name, fn):
    try:
        print("OK  ", name, "->", str(fn())[:170])
    except Exception as exc:
        print("FAIL", name, "->", type(exc).__name__, str(exc)[:170])


def cas():
    import claude_agent_sdk as sdk
    from claude_agent_sdk import ClaudeAgentOptions
    o = ClaudeAgentOptions(allowed_tools=["Read", "Grep"], system_prompt="be brief", max_turns=3)
    names = [a for a in dir(sdk) if not a.startswith("_")][:18]
    return (o.allowed_tools, o.max_turns, names)
p("claude_agent_sdk", cas)


def csdk_tool():
    from claude_agent_sdk import tool

    @tool("add_numbers", "Add two ints", {"a": float, "b": float})
    async def add(args):
        return {"content": [{"type": "text", "text": str(args["a"] + args["b"])}]}

    return (add.name, add.description, add.input_schema)
p("claude_sdk_tool", csdk_tool)


def mcpt():
    from mcp.types import Tool, TextContent, CallToolResult
    t = Tool(name="search", description="search docs", inputSchema={"type": "object", "properties": {"q": {"type": "string"}}, "required": ["q"]})
    r = CallToolResult(content=[TextContent(type="text", text="hello")])
    return (t.name, t.inputSchema.get("required"), r.isError, [c.type for c in r.content])
p("mcp_types", mcpt)


def mcp_fast():
    from mcp.server.fastmcp import FastMCP
    m = FastMCP("oktimas")

    @m.tool()
    def add(a: int, b: int) -> int:
        """Add two ints."""
        return a + b

    tools = m._tool_manager.list_tools()
    return ([t.name for t in tools], [t.parameters for t in tools][0].get("properties"))
p("mcp_fastmcp", mcp_fast)


def ll():
    from llama_index.core import Document
    from llama_index.core.node_parser import SentenceSplitter
    d = Document(text="Alpha beta gamma. Delta epsilon zeta. Eta theta iota.", id_="d1")
    sp = SentenceSplitter(chunk_size=20, chunk_overlap=0)
    nodes = sp.get_nodes_from_documents([d])
    return ([n.get_content() for n in nodes], nodes[0].node_id[:8] if nodes else "")
p("llama_index", ll)


def lit():
    import litellm
    tc = litellm.token_counter(model="gpt-4o-mini", text="hello world")
    cost = litellm.completion_cost(model="gpt-4o-mini", prompt_tokens=1000, completion_tokens=500)
    info = litellm.get_model_info("gpt-4o-mini")
    return (tc, round(cost, 6), info.get("max_input_tokens"))
p("litellm", lit)


def sk():
    import asyncio
    from semantic_kernel import Kernel
    from semantic_kernel.functions import KernelArguments, KernelFunctionFromPrompt
    f = KernelFunctionFromPrompt(function_name="hello", prompt_template="Say {{$input}} to {{$who}}")
    res = asyncio.run(f.invoke(Kernel(), KernelArguments(input="hi", who="Hassan")))
    return (str(res)[:120], getattr(res, "value", None))
p("semantic_kernel", sk)


def an():
    from anthropic.types import Message, TextBlock, Usage
    m = Message(id="msg_1", content=[TextBlock(text="hi", type="text")], model="claude-3-5-haiku-latest",
                role="assistant", stop_reason="end_turn", stop_sequence=None, type="message",
                usage=Usage(input_tokens=10, output_tokens=2))
    return (m.content[0].text, m.usage.input_tokens, len(m.model_dump_json()))
p("anthropic_types", an)
