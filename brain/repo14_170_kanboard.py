# -*- coding: utf-8 -*-
"""Kanboard JSON-RPC client — Batch 14, repo #170 (kanboard/kanboard).

Upstream: https://github.com/kanboard/kanboard · License: MIT (verified
2026-12-07) · No upstream code copied: clean-room client over the documented
JSON-RPC API (https://docs.kanboard.org/v1/api/, fetched 2026-12-07).

Auth (two documented modes, both HTTP Basic on /jsonrpc.php):
  * application API : username="jsonrpc", password=<token from Settings > API>
  * user API        : username=<user>, password=<password or personal token>

Procedure names + required params below are taken from the official docs
task_procedures page checked on 2026-12-07.
"""
from brain.repo_client_engine import (build_request, call_approved,
                                      service_plan, service_tools)

REPO = "https://github.com/kanboard/kanboard"
LICENSE = "MIT"
CLONE_PATH = "D:/OKTIMAS_REPOS/kanboard__kanboard"

SERVICE = {
    "name": "kanboard",
    "upstream": REPO,
    "license": LICENSE,
    "docs": "https://docs.kanboard.org/v1/api/task_procedures/",
    "auth": "basic",
    "rpc": "jsonrpc2",
    "base_url": "http://localhost:8080",
    "endpoints": {
        "createTask": {"method": "POST", "path": "/jsonrpc.php", "write": True,
                       "params": ["title", "project_id"]},
        "getTask": {"method": "POST", "path": "/jsonrpc.php",
                    "params": ["task_id"]},
        "getAllTasks": {"method": "POST", "path": "/jsonrpc.php",
                        "params": ["project_id", "status_id"]},
        "getOverdueTasks": {"method": "POST", "path": "/jsonrpc.php"},
        "getOverdueTasksByProject": {"method": "POST", "path": "/jsonrpc.php",
                                     "params": ["project_id"]},
        "searchTasks": {"method": "POST", "path": "/jsonrpc.php",
                        "params": ["project_id", "query"]},
        "updateTask": {"method": "POST", "path": "/jsonrpc.php", "write": True,
                       "params": ["id"]},
        "closeTask": {"method": "POST", "path": "/jsonrpc.php", "write": True,
                      "params": ["task_id"]},
        "openTask": {"method": "POST", "path": "/jsonrpc.php", "write": True,
                     "params": ["task_id"]},
        "removeTask": {"method": "POST", "path": "/jsonrpc.php", "write": True,
                       "params": ["task_id"]},
        "moveTaskPosition": {"method": "POST", "path": "/jsonrpc.php",
                             "write": True,
                             "params": ["project_id", "task_id", "column_id",
                                        "position", "swimlane_id"]},
    },
}


def info():
    return {"number": 170, "name": "Kanboard", "repo": REPO, "license": LICENSE,
            "clone_path": CLONE_PATH, "auth": "basic (jsonrpc:token)",
            "base_url": SERVICE["base_url"], "docs": SERVICE["docs"],
            "protocol": "JSON-RPC 2.0 over POST /jsonrpc.php",
            "approval_required": True, "no_implicit_network": True,
            "upstream_code_copied": False,
            "endpoint_source": "docs.kanboard.org task_procedures (2026-12-07)"}


def plan():
    return service_plan(SERVICE)


def request_plan(action, **kwargs):
    return build_request(SERVICE, action, **kwargs)


def call(action, *, approved=False, **kwargs):
    return call_approved(SERVICE, action, approved=approved, **kwargs)


TOOLS = service_tools("kanboard", SERVICE, info=info)
