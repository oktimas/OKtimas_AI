"""Curated spec table for batch #161-#852 — wave 3 (#261-#310).

MCP ecosystem + API-contract toolchain.  Same rules as the earlier waves: keyed
by the user's number, resolved against the list, licence from the audit file.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    # ---- mcp discovery / hosting --------------------------------------- #
    261: ("LLM Agents Papers", "agent-workflow",
          "Curated index of LLM-agent research papers grouped by capability, "
          "used for tracing which technique a design came from.",
          ["spec_plan"]),
    262: ("Awesome LLM Agents", "agent-workflow",
          "Curated list of LLM-agent frameworks and tools with short "
          "descriptions, used as a discovery catalogue.",
          ["spec_plan"]),
    265: ("MCP Inspector", "mcp-host",
          "Interactive inspector that connects to an MCP server, lists its "
          "tools/resources/prompts and lets you call them by hand.",
          ["mcp_config", "mcp_tool_surface"]),
    266: ("MCP Registry", "mcp-host",
          "Central registry of public MCP servers with metadata for discovery "
          "and versioned names.",
          ["mcp_config", "mcp_capability_check"]),
    267: ("MetaMCP", "mcp-host",
          "Aggregates many MCP servers behind one endpoint with tool "
          "namespacing, auth and per-namespace routing.",
          ["mcp_gateway_plan", "mcp_route"]),
    268: ("Docker MCP Gateway", "mcp-host",
          "Runs MCP servers as containers behind a gateway so each server is "
          "isolated and centrally configured.",
          ["mcp_gateway_plan", "mcp_config"]),
    269: ("mcp-proxy", "mcp-host",
          "Bridges stdio MCP servers to HTTP/SSE transports so remote clients "
          "can reach them.",
          ["mcp_config", "mcp_capability_check"]),
    270: ("Supergateway", "mcp-host",
          "Exposes stdio MCP servers over SSE/streamable HTTP with one command.",
          ["mcp_config", "mcp_gateway_plan"]),
    271: ("mcp-agent", "mcp-host",
          "Framework for building agents on MCP with composable workflows and "
          "durable execution patterns.",
          ["mcp_route", "mcp_capability_check"]),
    272: ("mcp-use", "mcp-host",
          "Client library that connects an LLM to any MCP server and exposes "
          "its tools as callable functions.",
          ["mcp_config", "mcp_args_plan"]),
    273: ("FastAPI-MCP", "mcp-host",
          "Turns FastAPI endpoints into MCP tools automatically, reusing the "
          "existing OpenAPI schema.",
          ["mcp_tool_surface", "spec_parse"]),
    274: ("Smithery CLI", "mcp-host",
          "CLI to install, run and publish MCP servers from the Smithery "
          "registry.",
          ["mcp_config", "mcp_capability_check"]),
    # ---- mcp servers (vertical integrations) ---------------------------- #
    275: ("MCP Toolbox for Databases", "mcp-server",
          "Google's MCP server exposing database tools (query, schema, "
          "inspect) with connection configuration.",
          ["mcp_tool_surface", "mcp_risk_review"]),
    276: ("GitHub MCP Server", "mcp-server",
          "Official GitHub MCP server: repositories, issues, pull requests and "
          "code search as tools.",
          ["mcp_tool_surface", "mcp_args_plan"]),
    277: ("Playwright MCP", "mcp-server",
          "Browser automation as MCP tools through Playwright's accessibility "
          "tree rather than screenshots.",
          ["mcp_tool_surface", "mcp_risk_review"]),
    278: ("Context7", "mcp-server",
          "Serves up-to-date library documentation to an agent so it stops "
          "inventing APIs.",
          ["mcp_tool_surface", "mcp_args_plan"]),
    279: ("Serena", "mcp-server",
          "Semantic code retrieval and editing toolkit exposed as MCP tools "
          "over language servers.",
          ["mcp_tool_surface", "mcp_risk_review"]),
    280: ("Chrome DevTools MCP", "mcp-server",
          "Drives a real Chrome through DevTools Protocol: inspect, profile and "
          "script a page.",
          ["mcp_tool_surface", "mcp_risk_review"]),
    281: ("Notion MCP Server", "mcp-server",
          "Reads and writes Notion pages/databases as MCP tools.",
          ["mcp_tool_surface", "mcp_args_plan"]),
    282: ("Stripe Agent Toolkit", "mcp-server",
          "Payments API as agent tools with guardrails around money movement.",
          ["mcp_tool_surface", "mcp_risk_review"]),
    283: ("Supabase MCP", "mcp-server",
          "Supabase project management and SQL access as MCP tools.",
          ["mcp_tool_surface", "mcp_risk_review"]),
    284: ("Figma Context MCP", "mcp-server",
          "Serves Figma design context (frames, styles, layout) to an agent.",
          ["mcp_tool_surface", "mcp_args_plan"]),
    285: ("Terraform MCP Server", "mcp-server",
          "Exposes Terraform registry/provider documentation and module "
          "inspection as MCP tools.",
          ["mcp_tool_surface", "mcp_risk_review"]),
    286: ("Kubernetes MCP Server", "mcp-server",
          "Cluster inspection and pod operations as MCP tools over Kubernetes "
          "APIs.",
          ["mcp_tool_surface", "mcp_risk_review"]),
    287: ("Grafana MCP", "mcp-server",
          "Dashboards, datasources and alert rules exposed as MCP tools.",
          ["mcp_tool_surface", "mcp_args_plan"]),
    288: ("Sentry MCP", "mcp-server",
          "Issues, events and traces exposed as MCP tools for debugging.",
          ["mcp_tool_surface", "mcp_args_plan"]),
    289: ("MCP Atlassian", "mcp-server",
          "Jira issues and Confluence pages as MCP tools.",
          ["mcp_tool_surface", "mcp_risk_review"]),
    290: ("Exa MCP Server", "mcp-server",
          "Neural web search exposed as an MCP tool.",
          ["mcp_tool_surface", "mcp_args_plan"]),
    291: ("Tavily MCP", "mcp-server",
          "Research-oriented web search and extraction as MCP tools.",
          ["mcp_tool_surface", "mcp_args_plan"]),
    292: ("Apify MCP Server", "mcp-server",
          "Runs Apify actors (scrapers, automations) as MCP tools.",
          ["mcp_tool_surface", "mcp_risk_review"]),
    293: ("Browserbase MCP", "mcp-server",
          "Cloud headless browsers as MCP tools with session control.",
          ["mcp_tool_surface", "mcp_risk_review"]),
    294: ("ROS MCP Server", "mcp-server",
          "Robot Operating System topics/services exposed as MCP tools.",
          ["mcp_tool_surface", "mcp_args_plan"]),
    # ---- API specs + codegen -------------------------------------------- #
    298: ("Scalar", "api-codegen",
          "Modern API reference UI generated from OpenAPI/AsyncAPI documents.",
          ["spec_parse"]),
    299: ("Fern", "api-codegen",
          "Definition-first SDK generator that produces typed clients and "
          "docs from a spec.",
          ["codegen_plan_adv", "breaking_change_check"]),
    300: ("Kiota", "api-codegen",
          "Microsoft's OpenAPI client generator producing fluent clients in "
          "many languages.",
          ["codegen_plan_adv"]),
    301: ("oapi-codegen", "api-codegen",
          "Go generator producing server interfaces, clients and models from "
          "OpenAPI.",
          ["codegen_plan_adv", "spec_parse"]),
    302: ("ogen", "api-codegen",
          "Go OpenAPI generator with strong typing and zero-reflection "
          "encoding/decoding.",
          ["codegen_plan_adv"]),
    303: ("openapi-typescript", "api-codegen",
          "Generates TypeScript types from OpenAPI with no runtime code.",
          ["codegen_plan_adv"]),
    304: ("Orval", "api-codegen",
          "TypeScript client generator emitting typed hooks and clients from "
          "OpenAPI.",
          ["codegen_plan_adv"]),
    305: ("openapi-python-client", "api-codegen",
          "Generates a typed Python client from an OpenAPI document.",
          ["codegen_plan_adv", "spec_parse"]),
    306: ("AsyncAPI Spec", "api-codegen",
          "Specification for event-driven APIs (channels, messages, schemas).",
          ["spec_parse", "breaking_change_check"]),
    307: ("AsyncAPI Generator", "api-codegen",
          "Templates that generate docs and code from AsyncAPI documents.",
          ["codegen_plan_adv"]),
    308: ("GraphQL.js", "api-codegen",
          "Reference JavaScript GraphQL implementation: schema, execution and "
          "validation.",
          ["spec_parse", "spec_diff"]),
    309: ("Apollo Server", "api-codegen",
          "GraphQL server with schema-first design, resolvers and caching.",
          ["spec_parse", "breaking_change_check"]),
    310: ("GraphQL Yoga", "api-codegen",
          "Lightweight GraphQL server with subscriptions and file uploads.",
          ["spec_parse", "spec_diff"]),
}

DONE_WAVES: Tuple[int, ...] = (1, 2, 3)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {
    1: (161, 210),
    2: (211, 260),
    3: (261, 310),
}


def wave_rows(wave: int) -> List[int]:
    lo, hi = WAVE_RANGES.get(wave, (0, -1))
    return [n for n in sorted(BATCH_SPECS) if lo <= n <= hi]


def covered_numbers() -> List[int]:
    return sorted(BATCH_SPECS)


def curated_slugs() -> List[str]:
    from brain import user_batch_161_852 as ub
    by_num = ub.by_num()
    return [by_num[n]["slug"] for n in sorted(BATCH_SPECS) if n in by_num]


__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows",
           "covered_numbers", "curated_slugs"]
