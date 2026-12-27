"""Domain + op vocabulary for batch #161-#852 — wave 3 (#261-#310).

Wave 3 is the *integration surface* of Hassan's third list: the MCP ecosystem
(servers, gateways, proxies, registries) and the API-contract toolchain
(OpenAPI, AsyncAPI, GraphQL, code generators).

New domains:

    mcp-host        inspector, registry, MetaMCP, Docker MCP Gateway, mcp-proxy,
                    Supergateway, mcp-agent, mcp-use, FastAPI-MCP, Smithery
    mcp-server      genai-toolbox, github, playwright, context7, serena,
                    chrome-devtools, notion, stripe, supabase, figma, terraform,
                    kubernetes, grafana, sentry, atlassian, exa, tavily, apify,
                    browserbase, ros
    api-spec        swagger-ui, scalar, fern, kiota, oapi-codegen, ogen,
                    openapi-typescript, orval, openapi-python-client, asyncapi,
                    graphql-js, apollo, yoga

All merged with `setdefault`; `api-contract` / `api-spec` already exist from the
221-860 batch, so this wave only ADDS the ops that were genuinely missing.
"""
from __future__ import annotations

from typing import Dict, List

DOMAIN_OPS: Dict[str, List[str]] = {
    "mcp-host": ["mcp_config", "mcp_route", "mcp_capability_check", "mcp_gateway_plan"],
    "mcp-server": ["mcp_tool_surface", "mcp_risk_review", "mcp_args_plan"],
    "api-codegen": ["spec_parse", "codegen_plan_adv", "breaking_change_check",
                    "spec_diff"],
}

OP_IMPL: Dict[str, str] = {
    # mcp-host
    "mcp_config": "batch261_impl:mcp_config",
    "mcp_route": "batch261_impl:mcp_route",
    "mcp_capability_check": "batch261_impl:mcp_capability_check",
    "mcp_gateway_plan": "batch261_impl:mcp_gateway_plan",
    # mcp-server
    "mcp_tool_surface": "batch261_impl:mcp_tool_surface",
    "mcp_risk_review": "batch261_impl:mcp_risk_review",
    "mcp_args_plan": "batch261_impl:mcp_args_plan",
    # api-codegen
    "spec_parse": "batch261_impl:spec_parse",
    "codegen_plan_adv": "batch261_impl:codegen_plan_adv",
    "breaking_change_check": "batch261_impl:breaking_change_check",
    "spec_diff": "batch261_impl:spec_diff",
}

OP_PARAMS: Dict[str, List[str]] = {
    "mcp_config": ["servers", "transport", "auth"],
    "mcp_route": ["servers", "request"],
    "mcp_capability_check": ["server", "requires"],
    "mcp_gateway_plan": ["servers", "mode"],
    "mcp_tool_surface": ["tools"],
    "mcp_risk_review": ["tools", "server"],
    "mcp_args_plan": ["schema", "values"],
    "spec_parse": ["document", "kind"],
    "codegen_plan_adv": ["document", "languages", "generators"],
    "breaking_change_check": ["old_spec", "new_spec"],
    "spec_diff": ["old_spec", "new_spec"],
}

__all__ = ["DOMAIN_OPS", "OP_IMPL", "OP_PARAMS"]
