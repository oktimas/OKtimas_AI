# -*- coding: utf-8 -*-
"""
OKTIMAS Tool Registry
Categorizes and exposes tools with permission checks.
"""
from typing import Dict, Any, List

TOOLS: Dict[str, Dict[str, Any]] = {
    # --- Information Retrieval ---
    "web_search": {
        "purpose": "Search the web for current information",
        "input_schema": {"query": "string"},
        "permission": "read-only",
        "rate_limit": "10/min"
    },
    "url_fetch": {
        "purpose": "Fetch content from specific URL",
        "input_schema": {"url": "string"},
        "permission": "read-only",
        "rate_limit": "5/min"
    },
    
    # --- Code & File Ops ---
    "fs_read": {
        "purpose": "Read file content from disk",
        "input_schema": {"path": "string"},
        "permission": "read-only"
    },
    "fs_write": {
        "purpose": "Write content to file",
        "input_schema": {"path": "string", "content": "string"},
        "permission": "write"
    },
    "code_exec": {
        "purpose": "Execute Python code in sandbox",
        "input_schema": {"code": "string"},
        "permission": "high-risk",
        "sandbox": True
    },
    
    # --- Communication ---
    "email_draft": {
        "purpose": "Draft email for review",
        "input_schema": {"subject": "string", "body": "string"},
        "permission": "write"
    },
    "slack_post": {
        "purpose": "Post message to Slack",
        "input_schema": {"channel": "string", "text": "string"},
        "permission": "write"
    },
    
    # --- Verification & Utilities ---
    "calc": {
        "purpose": "Mathematical calculator",
        "input_schema": {"expression": "string"},
        "permission": "read-only"
    },
    "citation_check": {
        "purpose": "Verify factual claims",
        "input_schema": {"claims": "list"},
        "permission": "read-only"
    },

    # --- Algorithmic Trading ---
    "lean_trading": {
        "purpose": "QuantConnect Lean algorithmic trading engine",
        "input_schema": {
            "operation": {
                "enum": ["list_algorithms", "list_asset_classes", "backtest", "optimize"],
                "type": "string"
            },
            "algorithm_id": {"type": "string"},
            "start_date": {"type": "string"},
            "end_date": {"type": "string"},
            "parameters": {"type": "object", "properties": {}},
            "project_path": {"type": "string"}
        },
        "permission": "medium",
        "rate_limit": "2/min"
    },

    # --- Hummingbot Trading ---
    "hummingbot_trading": {
        "purpose": "Hummingbot crypto bot framework integration",
        "input_schema": {
            "operation": {
                "enum": ["list_strategies", "market_data", "export_trades"],
                "type": "string"
            },
            "exchange": {"type": "string"},
            "pair": {"type": "string"},
            "start_time": {"type": "string"},
            "end_time": {"type": "string"}
        },
        "permission": "medium",
        "rate_limit": "3/min"
    },

    # --- Backtrader Backtesting ---
    "backtrader_trading": {
        "purpose": "Backtrader Python backtesting engine",
        "input_schema": {
            "operation": {
                "enum": ["list_strategies", "run_backtest"],
                "type": "string"
            },
            "strategy_id": {"type": "string"},
            "start_date": {"type": "string"},
            "end_date": {"type": "string"},
            "initial_cash": {"type": "number"}
        },
        "permission": "medium",
        "rate_limit": "3/min"
    },

    # --- backtesting.py Backtesting ---
    "backtesting_trading": {
        "purpose": "backtesting.py Python backtesting library",
        "input_schema": {
            "operation": {
                "enum": ["list_strategies", "run_backtest"],
                "type": "string"
            },
            "strategy_id": {"type": "string"},
            "symbol": {"type": "string"},
            "start_date": {"type": "string"},
            "end_date": {"type": "string"},
            "initial_capital": {"type": "number"}
        },
        "permission": "medium",
        "rate_limit": "3/min"
    },

    # --- jesse Trading ---
    "jesse_trading": {
        "purpose": "jesse Modern trading framework",
        "input_schema": {
            "operation": {
                "enum": ["list_strategies", "execute_trade"],
                "type": "string"
            },
            "strategy_id": {"type": "string"},
            "symbol": {"type": "string"},
            "side": {"enum": ["buy", "sell"], "type": "string"},
            "amount": {"type": "number"}
        },
        "permission": "medium",
        "rate_limit": "3/min"
    },

    # --- vectorbt Backtesting ---
    "vectorbt_trading": {
        "purpose": "vectorbt Vectorized backtesting library",
        "input_schema": {
            "operation": {
                "enum": ["list_strategies", "run_backtest"],
                "type": "string"
            },
            "strategy_id": {"type": "string"},
            "prices": {"type": "array"},
            "parameters": {"type": "object", "properties": {}}
        },
        "permission": "medium",
        "rate_limit": "3/min"
    },

    # --- machine-learning-for-trading ---
    "ml4t_trading": {
        "purpose": "machine-learning-for-trading ML models",
        "input_schema": {
            "operation": {
                "enum": ["list_models", "generate_signals"],
                "type": "string"
            },
            "model_id": {"type": "string"},
            "features": {"type": "object"}
        },
        "permission": "medium",
        "rate_limit": "3/min"
    },

    # --- pysystemtrade Systematic Trading ---
    "pysystemtrade_trading": {
        "purpose": "pysystemtrade Systematic trading strategies",
        "input_schema": {
            "operation": {
                "enum": ["list_strategies", "calculate_position_size"],
                "type": "string"
            },
            "strategy_id": {"type": "string"},
            "account_balance": {"type": "number"},
            "volatility": {"type": "number"},
            "parameters": {"type": "object", "properties": {}}
        },
        "permission": "medium",
        "rate_limit": "3/min"
    },

    # --- quantstats Performance Analytics ---
    "quantstats_analytics": {
        "purpose": "quantstats Performance analysis and metrics",
        "input_schema": {
            "operation": {
                "enum": ["list_metrics", "analyze_performance"],
                "type": "string"
            },
            "returns": {"type": "array"},
            "benchmark": {"type": "string"}
        },
        "permission": "medium",
        "rate_limit": "3/min"
    },

    # --- OpenAI Evals ---
    "openai_evals": {
        "purpose": "OpenAI Evals (MIT code; optional upstream evals package): check/version offline or run local oaieval; dummy default; network explicit",
        "input_schema": {
            "op": {"enum": ["check", "version", "run"], "type": "string"},
            "eval_name": {"type": "string"},
            "completion_fn": {"type": "string"},
            "registry_path": {"type": "string"},
            "record_path": {"type": "string"},
            "max_samples": {"type": "integer"},
            "extra_eval_params": {"type": "string"},
            "completion_args": {"type": "string"},
            "dry_run": {"type": "boolean"},
            "allow_network": {"type": "boolean"},
            "timeout": {"type": "integer"}
        },
        "permission": "high-risk",
        "network": "disabled by default; explicit allow_network for non-dummy completion",
        "provenance": "https://github.com/openai/evals; MIT code; dataset licenses separate"
    },

    # --- Frontend Libraries ---
    "react": {
        "purpose": "React (facebook/react) frontend library",
        "input_schema": {},
        "permission": "read-only"
    },
    "nextjs": {
        "purpose": "Next.js (vercel/next.js) React framework",
        "input_schema": {},
        "permission": "read-only"
    },

    # --- Learning Resources ---
    "odin_project": {
        "purpose": "The Odin Project curriculum access",
        "input_schema": {"path": "string"},
        "permission": "read-only"
    },
    "web_dev_beginners": {
        "purpose": "Microsoft Web Dev for Beginners lessons",
        "input_schema": {"lesson": "string"},
        "permission": "read-only"
    },
    "free_programming_books": {
        "purpose": "EbookFoundation free-programming-books list",
        "input_schema": {"language": "string"},
        "permission": "read-only"
    },
    "project_based_learning": {
        "purpose": "practical-tutorials project-based-learning resources",
        "input_schema": {"category": "string"},
        "permission": "read-only"
    },
    "system_design_primer": {
        "purpose": "System Design Primer topics",
        "input_schema": {"topic": "string"},
        "permission": "read-only"
    },
    "public_apis": {
        "purpose": "public-apis directory list",
        "input_schema": {"category": "string"},
        "permission": "read-only"
    },
    "coding_interview_university": {
        "purpose": "Coding Interview University study plan",
        "input_schema": {"section": "string"},
        "permission": "read-only"
    },
    "prisma": {
        "purpose": "Prisma ORM client generation",
        "input_schema": {"schema_path": "string"},
        "permission": "medium"
    },

    # --- Security Resources ---
    "owasp_top10": {
        "purpose": "OWASP Top 10 security reference",
        "input_schema": {"year": "string"},
        "permission": "read-only"
    },
    "owasp_cheatsheet": {
        "purpose": "OWASP Cheat Sheet Series",
        "input_schema": {"topic": "string"},
        "permission": "read-only"
    },
    "owasp_wstg": {
        "purpose": "OWASP Web Security Testing Guide",
        "input_schema": {"section": "string"},
        "permission": "read-only"
    },
    "owasp_asvs": {
        "purpose": "OWASP ASVS requirements",
        "input_schema": {"level": "string"},
        "permission": "read-only"
    },
    "juice_shop": {
        "purpose": "OWASP Juice Shop vulnerable app info",
        "input_schema": {},
        "permission": "read-only"
    },
    "dvwa": {
        "purpose": "DVWA vulnerable web app info",
        "input_schema": {},
        "permission": "read-only"
    },
    "payloads_all_things": {
        "purpose": "PayloadsAllTheThings security payloads",
        "input_schema": {"category": "string"},
        "permission": "read-only"
    },
    "awesome_pentest": {
        "purpose": "awesome-pentest resources list",
        "input_schema": {"category": "string"},
        "permission": "read-only"
    },
    "awesome_security": {
        "purpose": "awesome-security resources list",
        "input_schema": {"category": "string"},
        "permission": "read-only"
    },
    "book_of_secret_knowledge": {
        "purpose": "Book of Secret Knowledge collections",
        "input_schema": {"category": "string"},
        "permission": "read-only"
    },
    "zap": {
        "purpose": "OWASP ZAP scanner info",
        "input_schema": {},
        "permission": "read-only"
    },
    "nuclei": {
        "purpose": "Nuclei vulnerability scanner",
        "input_schema": {"target": "string", "template": "string"},
        "permission": "medium"
    },
    "nmap": {
        "purpose": "Nmap network scanner",
        "input_schema": {"target": "string", "options": "string"},
        "permission": "medium"
    },
    "wazuh": {
        "purpose": "Wazuh SIEM/XDR info",
        "input_schema": {},
        "permission": "read-only"
    },
    "atomic_red_team": {
        "purpose": "Atomic Red Team techniques",
        "input_schema": {"technique_id": "string"},
        "permission": "read-only"
    },
    "bug_bounty_reference": {
        "purpose": "Bug Bounty Reference resources",
        "input_schema": {"category": "string"},
        "permission": "read-only"
    }
}

def get_tool(tool_name: str) -> Dict[str, Any]:
    """Returns tool config if exists."""
    return TOOLS.get(tool_name, {"status": "not_found"})

def list_tools() -> List[str]:
    """Returns all registered tool names."""
    return list(TOOLS.keys())
