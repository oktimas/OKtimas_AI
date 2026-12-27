"""Curated spec table for Hassan's third list — waves added one at a time.

This module is the authority for *what each requested repo is* and *which domain
it belongs to*.  It never invents a repo: every row is keyed by the user's
number and resolved against `brain/user_batch_161_852.rows()`, so the list itself
stays untouched.

Row shape (a tuple):
    (name, domain, summary, extra_ops)

`domain` must exist in `brain/domains_161_852.DOMAIN_OPS` (or in the anchor
programme's DOMAIN_OPS, which empire_repos already holds).  `extra_ops` are the
repo-specific capabilities put in front of the domain's generic ops.

Licence truth is NOT stored here: it comes from
`brain/data/empire_batch_161_852_audit.json`, which recorded the GitHub API
verdict per repo.  A repo with no licence stays `unverified` — never guessed.

Wave 1 = #161-#210 (sandbox / container build / rules / workflows / CI).
"""
from __future__ import annotations

from typing import Dict, List, Tuple

# num -> (name, domain, summary, extra_ops)
BATCH_SPECS: Dict[int, Tuple[str, str, str, List[str]]] = {
    # ---- sandbox-runtime ------------------------------------------------ #
    161: ("SWE-ReX", "sandbox-runtime",
          "Remote execution runtime for software-engineering agents: runs commands "
          "in a container or remote machine and streams structured output back.",
          ["sandbox_plan", "exec_plan"]),
    162: ("LLM Sandbox", "sandbox-runtime",
          "Multi-language sandbox for LLM-generated code with per-language session "
          "state and library installation inside the sandbox.",
          ["sandbox_plan", "isolation_check"]),
    163: ("Cloudflare Agents", "sandbox-runtime",
          "Durable, stateful agent runtime on edge workers with scheduling and "
          "persistent state per agent instance.",
          ["durable_exec_plan", "orchestration_check"]),
    164: ("Container Use", "sandbox-runtime",
          "Gives each coding agent its own isolated container environment with "
          "git-backed checkpoints and merge-back.",
          ["sandbox_plan", "mount_policy", "egress_policy"]),
    # ---- container-build ------------------------------------------------ #
    165: ("Dagger", "container-build",
          "Programmable container pipelines: build, test and ship in portable "
          "functions that run the same locally and in CI.",
          ["container_image_plan", "layer_audit"]),
    166: ("Earthly", "container-build",
          "Containerised build system with a Dockerfile-like syntax and "
          "content-addressed caching across targets.",
          ["repro_build_plan", "layer_audit"]),
    167: ("Nixpacks", "container-build",
          "Turns any app directory into an OCI image by detecting the language and "
          "generating a minimal build plan.",
          ["container_image_plan", "image_size_budget"]),
    168: ("Cloud Native Buildpacks Pack", "container-build",
          "Buildpacks CLI that turns source into a runnable image without a "
          "Dockerfile, with reproducible layer metadata.",
          ["repro_build_plan", "container_image_plan"]),
    169: ("Railpack", "container-build",
          "Next-generation buildpack that resolves a build plan from source "
          "detection and emits a minimal image.",
          ["container_image_plan", "layer_audit"]),
    170: ("Ko", "container-build",
          "Builds Go container images without a Docker daemon, producing "
          "reproducible, distroless-style images.",
          ["container_image_plan", "repro_build_plan"]),
    171: ("Jib", "container-build",
          "Builds Java container images from Maven/Gradle with reproducible, "
          "layer-split output and no Docker daemon.",
          ["container_image_plan", "image_size_budget"]),
    172: ("Distroless", "container-build",
          "Minimal container base images that contain only the runtime and its "
          "dependencies — no shell, no package manager.",
          ["container_image_plan", "image_size_budget"]),
    173: ("Kaniko", "container-build",
          "Builds container images from a Dockerfile inside a container without a "
          "privileged daemon.",
          ["layer_audit", "repro_build_plan"]),
    # ---- rule-engine ---------------------------------------------------- #
    174: ("Drools", "rule-engine",
          "Business rule management system: forward/backward chaining over a "
          "working memory with decision tables and DRL rules.",
          ["rule_match", "decision_table"]),
    175: ("GoRules Zen Engine", "rule-engine",
          "JSON decision engine: decision tables, expression nodes and graphs "
          "evaluated deterministically over a fact object.",
          ["decision_table", "rule_match"]),
    176: ("json-rules-engine", "rule-engine",
          "Lightweight JSON rule engine with nested boolean conditions and events "
          "emitted when rules pass.",
          ["rule_match", "policy_matrix"]),
    177: ("Easy Rules", "rule-engine",
          "Small Java rule engine: named rules with conditions and actions, plus "
          "rule-group activation policies.",
          ["rule_match", "policy_matrix"]),
    178: ("business-rules", "rule-engine",
          "Python business-rules engine: variables, actions and conditions "
          "evaluated over a context until a fixpoint.",
          ["rule_match", "decision_table"]),
    179: ("CEL Spec", "rule-engine",
          "Common Expression Language specification: a non-Turing-complete, "
          "side-effect-free expression language for policy checks.",
          ["cel_expr", "policy_matrix"]),
    180: ("cel-go", "rule-engine",
          "Go implementation of CEL with compile-time type checking and bounded "
          "evaluation cost.",
          ["cel_expr"]),
    181: ("cel-rust", "rule-engine",
          "Rust implementation of CEL for embedding policy expressions in "
          "high-performance services.",
          ["cel_expr"]),
    182: ("JsonLogic", "rule-engine",
          "JSON-based logic DSL: rules are data, evaluated with a tiny "
          "side-effect-free interpreter.",
          ["rule_match", "cel_expr"]),
    183: ("Durable Rules", "rule-engine",
          "Rules engine with durable, event-driven facts and a rete-style "
          "matching algorithm across many rule sets.",
          ["rule_match", "policy_matrix"]),
    # ---- workflow-orchestration ----------------------------------------- #
    184: ("Camunda", "workflow-orchestration",
          "BPMN workflow engine for long-running business processes with human "
          "tasks, timers and compensation.",
          ["durable_exec_plan", "saga_plan", "signal_wait_plan"]),
    185: ("Flowable", "workflow-orchestration",
          "BPMN/CMMN/DMN engine for business process automation with async jobs "
          "and event-driven execution.",
          ["durable_exec_plan", "orchestration_check"]),
    186: ("jBPM", "workflow-orchestration",
          "Business process management suite covering BPMN modelling, rules and "
          "process execution.",
          ["durable_exec_plan", "saga_plan"]),
    187: ("Activiti", "workflow-orchestration",
          "Lightweight BPMN process engine for embedding workflows in Java "
          "applications.",
          ["durable_exec_plan", "orchestration_check"]),
    188: ("Conductor OSS", "workflow-orchestration",
          "Distributed workflow engine: JSON-defined workflows whose tasks run on "
          "independent workers with retries and timeouts.",
          ["durable_exec_plan", "orchestration_check"]),
    189: ("Cadence", "workflow-orchestration",
          "Durable execution platform: workflow code is replayed from an event "
          "history, with activities for side effects.",
          ["durable_exec_plan", "signal_wait_plan"]),
    190: ("Hatchet", "workflow-orchestration",
          "Task queue and workflow engine built on Postgres with durable "
          "execution, retries and concurrency limits.",
          ["durable_exec_plan", "orchestration_check"]),
    191: ("Restate", "workflow-orchestration",
          "Durable execution layer that turns ordinary async functions into "
          "resumable, stateful services with exactly-once side effects.",
          ["durable_exec_plan", "saga_plan"]),
    192: ("DBOS Transact Python", "workflow-orchestration",
          "Durable workflows and steps on top of Postgres, with automatic "
          "checkpointing and deterministic replay.",
          ["durable_exec_plan", "saga_plan"]),
    193: ("Inngest", "workflow-orchestration",
          "Event-driven durable functions: steps are memoised so a retry resumes "
          "instead of repeating side effects.",
          ["durable_exec_plan", "signal_wait_plan"]),
    194: ("Trigger.dev", "workflow-orchestration",
          "Background-job and workflow platform with durable runs, waits and "
          "real-time run observability.",
          ["durable_exec_plan", "signal_wait_plan"]),
    195: ("Apache DolphinScheduler", "workflow-orchestration",
          "Visual DAG scheduler for data pipelines with task dependencies, "
          "retries and worker groups.",
          ["orchestration_check", "pipeline_plan"]),
    196: ("Netflix Maestro", "workflow-orchestration",
          "General-purpose workflow orchestrator for data pipelines with "
          "elastic, event-driven execution.",
          ["orchestration_check", "durable_exec_plan"]),
    197: ("Activepieces", "workflow-orchestration",
          "Open-source automation builder: trigger/action flows with a large "
          "connector catalogue.",
          ["orchestration_check", "signal_wait_plan"]),
    198: ("Sim Studio", "workflow-orchestration",
          "Visual agent-workflow builder with blocks, tools and a runtime for "
          "running the composed flow.",
          ["orchestration_check", "pipeline_plan"]),
    199: ("Coze Studio", "workflow-orchestration",
          "Visual agent and workflow development platform with plugins, "
          "knowledge and multi-step flows.",
          ["orchestration_check", "durable_exec_plan"]),
    200: ("Coze Loop", "workflow-orchestration",
          "Prompt/agent development and evaluation loop: trace, evaluate and "
          "iterate on agents.",
          ["gate_policy", "orchestration_check"]),
    # ---- cicd-pipeline --------------------------------------------------- #
    201: ("Pipedream", "cicd-pipeline",
          "Developer workflow platform: event sources trigger code steps that run "
          "with managed auth and durable state.",
          ["pipeline_plan", "gate_policy"]),
    202: ("StackStorm", "cicd-pipeline",
          "Event-driven automation (IFTTT for ops): sensors, triggers, rules and "
          "actions with a workflow engine.",
          ["pipeline_plan", "rule_match"]),
    203: ("Rundeck", "cicd-pipeline",
          "Runbook automation: jobs with options, node filters and scheduled "
          "execution across servers.",
          ["pipeline_plan", "runner_matrix"]),
    204: ("Semaphore UI", "cicd-pipeline",
          "Lightweight CI/CD UI that runs Ansible/Terraform/shell task templates "
          "with a run history.",
          ["pipeline_plan", "gate_policy"]),
    205: ("AWX", "cicd-pipeline",
          "Ansible automation controller: inventories, job templates, "
          "credentials and scheduled playbook runs.",
          ["pipeline_plan", "runner_matrix"]),
    206: ("Jenkins", "cicd-pipeline",
          "Extensible automation server: declarative pipelines, agents and a "
          "huge plugin ecosystem.",
          ["pipeline_plan", "runner_matrix", "gate_policy"]),
    207: ("Concourse", "cicd-pipeline",
          "Pipeline-as-code CI where every job runs in a container and resources "
          "version inputs and outputs.",
          ["pipeline_plan", "runner_matrix"]),
    208: ("Harness (Drone)", "cicd-pipeline",
          "Container-native CI with pipeline-as-code YAML and ephemeral runners.",
          ["pipeline_plan", "runner_matrix"]),
    209: ("Tekton Pipelines", "cicd-pipeline",
          "Kubernetes-native CI/CD building blocks: Tasks and Pipelines as CRDs "
          "with reproducible, cacheable steps.",
          ["pipeline_plan", "orchestration_check"]),
    210: ("Buildkite Agent", "cicd-pipeline",
          "Self-hosted build agent that pulls jobs from Buildkite and runs them "
          "on your own infrastructure.",
          ["pipeline_plan", "runner_matrix"]),
}

# waves completed so far — the manifest seeder only writes these
DONE_WAVES: Tuple[int, ...] = (1,)
WAVE_RANGES: Dict[int, Tuple[int, int]] = {
    1: (161, 210),
    2: (211, 260),
    3: (261, 310),
    4: (311, 360),
    5: (361, 410),
    6: (411, 460),
    7: (461, 510),
    8: (511, 560),
    9: (561, 610),
    10: (611, 660),
    11: (661, 710),
    12: (711, 760),
    13: (761, 810),
    14: (811, 852),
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


def status() -> Dict[str, object]:
    return {
        "ok": True,
        "curated": len(BATCH_SPECS),
        "waves_done": list(DONE_WAVES),
        "wave_ranges": {k: list(v) for k, v in sorted(WAVE_RANGES.items())},
        "domains": sorted({row[1] for row in BATCH_SPECS.values()}),
    }


__all__ = ["BATCH_SPECS", "DONE_WAVES", "WAVE_RANGES", "wave_rows",
           "covered_numbers", "curated_slugs", "status"]
