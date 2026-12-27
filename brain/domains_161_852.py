"""Domain + op vocabulary for user batch #161-#852 (wave 1: #161-#210).

Hassan's third list starts with infrastructure engineering: sandboxed execution,
container image builds, business-rule engines and workflow orchestration.  Those
are new capability families for OKTIMAS, so they get their own domains and ops.

This module is the single auditable registry for that vocabulary:

    DOMAIN_OPS  domain -> ordered op list (drives brain.empire_repos.ops_of)
    OP_IMPL     op -> "impl_module:function" (resolved lazily by empire_repos)
    OP_PARAMS   op -> accepted kwargs (registry + op auditor)

`brain/empire_repos.py` merges these in with `setdefault`, so an op that already
exists (dag, retry_policy, schedule_plan, workflow_plan, ...) is reused, never
redefined.  That is how duplication is avoided instead of duplicated.

Wave layout (user order, never renumbered):
  wave 1  #161-#210  sandbox-runtime | container-build | rule-engine |
                     workflow-orchestration | cicd-pipeline

No upstream source is copied.  Every op below is a house implementation of the
upstream's documented contract (paper / public API / config schema), stdlib only,
offline and deterministic.
"""
from __future__ import annotations

from typing import Dict, List

# =========================================================================== #
# wave 1 — sandbox / build / rules / orchestration / CI
# =========================================================================== #
DOMAIN_OPS: Dict[str, List[str]] = {
    "sandbox-runtime": ["sandbox_plan", "isolation_check", "exec_plan",
                        "mount_policy", "egress_policy"],
    "container-build": ["container_image_plan", "layer_audit", "repro_build_plan",
                        "image_size_budget"],
    "rule-engine": ["rule_match", "decision_table", "cel_expr", "policy_matrix"],
    "workflow-orchestration": ["durable_exec_plan", "saga_plan",
                               "signal_wait_plan", "orchestration_check"],
    "cicd-pipeline": ["pipeline_plan", "runner_matrix", "gate_policy"],
}

OP_IMPL: Dict[str, str] = {
    # sandbox-runtime (SWE-ReX, llm-sandbox, container-use, Cloudflare agents)
    "sandbox_plan": "batch161_impl:sandbox_plan",
    "isolation_check": "batch161_impl:isolation_check",
    "exec_plan": "batch161_impl:exec_plan",
    "mount_policy": "batch161_impl:mount_policy",
    "egress_policy": "batch161_impl:egress_policy",
    # container-build (dagger, earthly, nixpacks, pack, railpack, ko, jib,
    # distroless, kaniko).  NOTE: the plain name `image_plan` already belongs to
    # media_impl (pixel/image processing), so this one is namespaced.
    "container_image_plan": "batch161_impl:image_plan",
    "layer_audit": "batch161_impl:layer_audit",
    "repro_build_plan": "batch161_impl:repro_build_plan",
    "image_size_budget": "batch161_impl:image_size_budget",
    # rule-engine (drools, gorules zen, json-rules-engine, easy-rules,
    # business-rules, CEL, json-logic, durable rules).  NOTE: `rule_eval` already
    # belongs to secops_impl (detection-log rules), so this one is namespaced.
    "rule_match": "batch161_impl:rule_eval",
    "decision_table": "batch161_impl:decision_table",
    "cel_expr": "batch161_impl:cel_expr",
    "policy_matrix": "batch161_impl:policy_matrix",
    # workflow-orchestration (camunda, flowable, jBPM, Activiti, conductor,
    # cadence, hatchet, restate, DBOS, inngest, trigger.dev, dolphinscheduler,
    # maestro, activepieces, sim, coze, pipedream)
    "durable_exec_plan": "batch161_impl:durable_exec_plan",
    "saga_plan": "batch161_impl:saga_plan",
    "signal_wait_plan": "batch161_impl:signal_wait_plan",
    "orchestration_check": "batch161_impl:orchestration_check",
    # cicd-pipeline (stackstorm, rundeck, semaphore, awx, jenkins, concourse,
    # harness/drone, tekton, buildkite)
    "pipeline_plan": "batch161_impl:pipeline_plan",
    "runner_matrix": "batch161_impl:runner_matrix",
    "gate_policy": "batch161_impl:gate_policy",
}

OP_PARAMS: Dict[str, List[str]] = {
    "sandbox_plan": ["workload", "needs", "limits"],
    "isolation_check": ["config"],
    "exec_plan": ["steps", "shell", "timeout_seconds"],
    "mount_policy": ["mounts", "writable"],
    "egress_policy": ["allow", "deny", "mode"],
    "container_image_plan": ["runtime", "base", "size_budget_mb", "needs"],
    "layer_audit": ["layers"],
    "repro_build_plan": ["inputs", "toolchain", "lockfile"],
    "image_size_budget": ["layers", "budget_mb"],
    "rule_match": ["rules", "facts", "max_iterations"],
    "decision_table": ["rules", "inputs"],
    "cel_expr": ["expr", "facts"],
    "policy_matrix": ["rules", "dimensions"],
    "durable_exec_plan": ["steps", "workflow_id"],
    "saga_plan": ["steps"],
    "signal_wait_plan": ["waits", "workflow_id"],
    "orchestration_check": ["steps", "edges"],
    "pipeline_plan": ["stages", "triggers", "runner"],
    "runner_matrix": ["targets", "os_list", "runtime_list"],
    "gate_policy": ["checks", "thresholds", "mode"],
}

__all__ = ["DOMAIN_OPS", "OP_IMPL", "OP_PARAMS"]
