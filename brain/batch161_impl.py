"""Wave-1 implementations for batch #161-#852 (house code, stdlib only, offline).

Behind Hassan's third list #161-#210:

  sandbox-runtime   SWE-ReX, llm-sandbox, Cloudflare Agents, container-use
  container-build   Dagger, Earthly, Nixpacks, Buildpacks pack, Railpack, ko,
                    Jib, Distroless, Kaniko
  rule-engine       Drools, GoRules Zen, json-rules-engine, Easy Rules,
                    business-rules, CEL spec/cel-go, JsonLogic, Durable Rules
  workflow          Camunda, Flowable, jBPM, Activiti, Conductor, Cadence,
                    Hatchet, Restate, DBOS, Inngest, Trigger.dev, DolphinScheduler,
                    Netflix Maestro, Activepieces, Sim Studio, Coze, Pipedream
  cicd-pipeline     StackStorm, Rundeck, Semaphore, AWX, Jenkins, Concourse,
                    Harness/Drone, Tekton, Buildkite

Everything here is a *plan*, a *calculation* or an *audit* of data the caller
supplies.  Nothing executes a container, contacts a service, reads a credential
or writes to disk.  That keeps the whole layer deterministic and reversible:
each function returns data the agent can inspect before acting.
"""
from __future__ import annotations

import json
import math
import re
from typing import Any, Dict, List, Sequence, Tuple

from brain import repo_bridge as rb


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    if isinstance(value, str):
        text = value.strip()
        if text.startswith("["):
            try:
                parsed = json.loads(text)
                if isinstance(parsed, list):
                    return parsed
            except Exception:
                pass
        return [text] if text else []
    return [value]


def _num(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


def _int(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except Exception:
        return default


def _missing(what: str, example: Any) -> Dict[str, Any]:
    return {"ok": False, "error": what + " required", "example": example}


_SANDBOX_TIERS = {
    "process": {"isolation": 1, "startup_ms": 5, "gpu": False,
                "note": "same kernel/namespace as the agent"},
    "container": {"isolation": 3, "startup_ms": 250, "gpu": True,
                  "note": "shared kernel; namespaces + cgroups + seccomp"},
    "microvm": {"isolation": 5, "startup_ms": 900, "gpu": True,
                "note": "separate kernel (Kata, Firecracker, Sysbox)"},
    "wasm": {"isolation": 4, "startup_ms": 15, "gpu": False,
             "note": "capability sandbox, no syscalls"},
    "gvisor": {"isolation": 4, "startup_ms": 400, "gpu": False,
               "note": "user-space kernel, syscall interposition"},
    "remote": {"isolation": 5, "startup_ms": 1500, "gpu": True,
               "note": "separate host (SWE-ReX style remote runtime)"},
}


# =========================================================================== #
# sandbox-runtime
# =========================================================================== #
def sandbox_plan(workload: str = "", needs: Any = None, limits: Any = None) -> Dict[str, Any]:
    """Choose the weakest sandbox that still satisfies the workload.

    The rule is least privilege: pick the lowest-isolation runtime that satisfies
    every stated need.  A GPU need rules out wasm/gvisor; a hard multi-tenant
    boundary rules out a plain process.
    """
    text = rb.clean(workload, 400).lower()
    need_list = [rb.clean(n, 40).lower() for n in _as_list(needs) if rb.clean(n, 40)]
    if not text and not need_list:
        return _missing("workload or needs", {"workload": "run untrusted python tests",
                                              "needs": ["network", "gpu"]})
    wants = set(need_list)
    for word, flag in (("gpu", "gpu"), ("cuda", "gpu"), ("network", "network"),
                       ("docker", "docker"), ("kernel", "kernel"),
                       ("persistent", "persistent"), ("untrusted", "untrusted")):
        if word in text:
            wants.add(flag)

    untrusted = "untrusted" in wants or "untrusted" in text
    candidates = []
    for tier, spec in _SANDBOX_TIERS.items():
        # Hard floor: untrusted code never runs in the agent's own process.
        if untrusted and spec["isolation"] < 3:
            continue
        if "gpu" in wants and not spec["gpu"]:
            continue
        if "docker" in wants and tier == "wasm":
            continue
        if "kernel" in wants and tier in ("container", "process", "wasm"):
            continue
        score = spec["isolation"]
        candidates.append((score, spec["startup_ms"], tier, spec))
    if not candidates:
        return {"ok": False, "error": "no runtime satisfies the needs",
                "needs": sorted(wants), "available": sorted(_SANDBOX_TIERS)}
    score, startup, tier, spec = min(candidates, key=lambda row: (row[0], row[1]))

    limit_map = limits if isinstance(limits, dict) else {}
    cpu = _num(limit_map.get("cpu"), 2.0)
    mem_mb = _num(limit_map.get("memory_mb"), 2048.0)
    disk_mb = _num(limit_map.get("disk_mb"), 4096.0)
    wall_s = _num(limit_map.get("timeout_seconds"), 300.0)
    return {
        "ok": True,
        "workload": rb.clean(workload, 200) or "unspecified",
        "needs": sorted(wants),
        "tier": tier,
        "isolation_score": score,
        "startup_ms": startup,
        "note": spec["note"],
        "limits": {"cpu": cpu, "memory_mb": mem_mb, "disk_mb": disk_mb,
                   "timeout_seconds": wall_s},
        "hardening": ["read-only root filesystem", "drop all capabilities",
                      "no-new-privileges", "seccomp profile", "pids limit",
                      "egress allow-list"],
        "rule": "weakest sandbox that satisfies the needs; never the strongest by habit",
    }


def isolation_check(config: Any = None) -> Dict[str, Any]:
    """Audit a sandbox config for the escapes that actually get exploited."""
    cfg = config if isinstance(config, dict) else {}
    if not cfg:
        return _missing("config", {"runtime": "container", "privileged": False,
                                   "network": "none", "user": "1000:1000",
                                   "mounts": ["/work:rw"]})
    findings: List[Dict[str, Any]] = []

    def add(severity: str, code: str, detail: str) -> None:
        findings.append({"severity": severity, "code": code, "detail": detail})

    runtime = rb.clean(cfg.get("runtime") or cfg.get("tier") or "container", 40).lower()
    privileged = bool(cfg.get("privileged"))
    network = rb.clean(cfg.get("network") or "none", 40).lower()
    user = rb.clean(cfg.get("user") or "", 60)
    mounts = [m if isinstance(m, dict) else {"path": rb.clean(m, 200)} for m in _as_list(cfg.get("mounts"))]
    caps = [rb.clean(c, 40).lower() for c in _as_list(cfg.get("capabilities"))]
    seccomp = rb.clean(cfg.get("seccomp") or "", 40).lower()

    if privileged:
        add("critical", "privileged", "privileged=true grants all capabilities and device access")
    if runtime == "process":
        add("high", "host-runtime", "process tier shares the agent's kernel and filesystem")
    if network in ("host", "bridge", "any", "") and runtime != "wasm":
        add("medium", "open-network",
            "network=%s; use an egress allow-list for untrusted code" % (network or "unset"))
    if user in ("", "0", "0:0", "root"):
        add("high", "root-user", "run as a non-root uid:gid (user=%r)" % user)
    if "latest" in rb.clean(cfg.get("image") or "", 120).lower():
        add("medium", "floating-tag", "pin the image by digest, not :latest")
    for cap in caps:
        if cap in ("sys_admin", "cap_sys_admin", "net_admin", "cap_net_admin", "all"):
            add("critical", "dangerous-capability", "capability %s escapes the boundary" % cap)
    for mount in mounts:
        path = rb.clean(mount.get("path") or "", 300)
        mode = rb.clean(mount.get("mode") or ("rw" if mount.get("writable") else "ro"), 10).lower()
        if not path:
            continue
        if re.match(r"^[A-Za-z]:[\\/]?$", path) or path in ("/", "\\"):
            add("critical", "root-mount", "mounting the drive root exposes the whole host")
        if re.search(r"(/\.ssh|/\.aws|/\.config/gh|\\\.ssh|\\\.aws)", path, re.I):
            add("critical", "credential-mount", "credential path mounted into the sandbox: %s" % path)
        if mode == "rw" and path in ("/etc", "/usr", "/bin", "/lib"):
            add("critical", "system-write", "writable system path %s" % path)
    if seccomp not in ("default", "custom", "runtime/default"):
        add("low", "seccomp", "set seccomp=runtime/default (drops ~44 dangerous syscalls)")

    order = {"critical": 3, "high": 2, "medium": 1, "low": 0}
    worst = max((order[f["severity"]] for f in findings), default=0)
    verdict = ("unsafe" if worst >= 3 else "weak" if worst == 2
               else "acceptable" if worst == 1 else "strong")
    return {"ok": True, "runtime": runtime, "findings": findings,
            "critical": sum(1 for f in findings if f["severity"] == "critical"),
            "verdict": verdict,
            "next": [f["detail"] for f in findings if f["severity"] in ("critical", "high")][:8]}


def exec_plan(steps: Any = None, shell: str = "sh", timeout_seconds: float = 300.0) -> Dict[str, Any]:
    """Turn a step list into a bounded, auditable execution plan.

    Each step becomes an argv (never a shell string unless the caller asked for
    one), with a per-step timeout slice and a stop-on-error policy.
    """
    raw = [s if isinstance(s, dict) else {"cmd": s} for s in _as_list(steps)]
    if not raw:
        return _missing("steps", ["pytest -q", {"cmd": "python -m build", "timeout_seconds": 120}])
    sh = rb.clean(shell or "sh", 20) or "sh"
    total = max(1.0, _num(timeout_seconds, 300.0))
    planned: List[Dict[str, Any]] = []
    for index, step in enumerate(raw, 1):
        cmd = step.get("cmd") or step.get("command") or step.get("run") or ""
        if isinstance(cmd, (list, tuple)):
            argv = [rb.clean(c, 200) for c in cmd if rb.clean(c, 200)]
        else:
            text = rb.clean(cmd, 500)
            argv = [sh, "-c", text] if text else []
        if not argv:
            continue
        step_timeout = _num(step.get("timeout_seconds"), 0.0) or round(total / max(1, len(raw)), 1)
        planned.append({
            "index": index,
            "argv": argv,
            "timeout_seconds": min(step_timeout, total),
            "continue_on_error": bool(step.get("continue_on_error")),
            "cwd": rb.clean(step.get("cwd") or ".", 200),
        })
    if not planned:
        return {"ok": False, "error": "no runnable step in the list"}
    return {"ok": True, "shell": sh, "steps": planned,
            "total_timeout_seconds": total,
            "policy": "stop on first error unless continue_on_error is set",
            "audit": "argv is recorded verbatim; no shell expansion is implied"}


def mount_policy(mounts: Any = None, writable: Any = None) -> Dict[str, Any]:
    """Decide read-only vs read-write per mount, and refuse dangerous paths."""
    rows = [m if isinstance(m, dict) else {"path": rb.clean(m, 300)} for m in _as_list(mounts)]
    extra_writable = {rb.clean(w, 300) for w in _as_list(writable) if rb.clean(w, 300)}
    if not rows:
        return _missing("mounts", [{"path": "/work", "mode": "rw"}, {"path": "/data", "mode": "ro"}])
    out, refused = [], []
    for row in rows:
        path = rb.clean(row.get("path") or "", 300)
        if not path:
            continue
        if re.match(r"^[A-Za-z]:[\\/]?$", path) or path in ("/", "\\"):
            refused.append({"path": path, "reason": "drive root"})
            continue
        if re.search(r"(/\.ssh|/\.aws|/\.config/gh|\\\.ssh|\\\.aws)", path, re.I):
            refused.append({"path": path, "reason": "credential directory"})
            continue
        mode = rb.clean(row.get("mode") or "ro", 8).lower()
        if path in extra_writable:
            mode = "rw"
        out.append({"path": path, "mode": "rw" if mode == "rw" else "ro",
                    "source": "explicit" if mode == "rw" else "default"})
    rw = [row["path"] for row in out if row["mode"] == "rw"]
    return {"ok": True, "mounts": out, "read_only": len(out) - len(rw),
            "read_write": rw, "refused": refused,
            "rule": "read-only by default; a writable mount must be named explicitly"}


def egress_policy(allow: Any = None, deny: Any = None, mode: str = "allowlist") -> Dict[str, Any]:
    """Build an egress allow-list and flag the entries that defeat it."""
    allow_list = [rb.clean(a, 120).lower() for a in _as_list(allow) if rb.clean(a, 120)]
    deny_list = [rb.clean(d, 120).lower() for d in _as_list(deny) if rb.clean(d, 120)]
    policy_mode = rb.clean(mode or "allowlist", 20).lower()
    if not allow_list and policy_mode == "allowlist":
        return _missing("allow", ["pypi.org", "files.pythonhosted.org"])
    risky = []
    for host in allow_list:
        if host in ("*", "0.0.0.0/0", "any", "all"):
            risky.append({"host": host, "reason": "wildcard defeats the allow-list"})
        elif re.match(r"^\d+\.\d+\.\d+\.\d+", host) and host.startswith("127."):
            risky.append({"host": host, "reason": "loopback reaches the host services"})
        elif host.endswith((".internal", ".local")):
            risky.append({"host": host, "reason": "internal name space"})
    effective = [h for h in allow_list if h not in deny_list]
    return {"ok": True, "mode": policy_mode, "allow": effective,
            "denied": deny_list, "risky": risky,
            "dns": "resolve to an IP allow-list at run time; do not trust the name only",
            "verdict": "tight" if not risky else "needs review"}


# =========================================================================== #
# container-build
# =========================================================================== #
_BASE_HINTS = {
    "distroless": {"size_mb": 22, "shell": False, "cves": "minimal",
                   "note": "static/compiled binaries only, no package manager"},
    "alpine": {"size_mb": 7, "shell": True, "cves": "low",
               "note": "musl libc; check native wheels"},
    "slim": {"size_mb": 80, "shell": True, "cves": "low",
             "note": "glibc, good default for python/node"},
    "ubuntu": {"size_mb": 78, "shell": True, "cves": "medium",
               "note": "familiar but larger attack surface"},
    "scratch": {"size_mb": 0, "shell": False, "cves": "minimal",
                "note": "nothing at all; bring your own libs"},
}


def image_plan(runtime: str = "python", base: str = "", size_budget_mb: float = 300.0,
               needs: Any = None) -> Dict[str, Any]:
    """Plan a small, reproducible image: base choice, stages, layer order."""
    rt = rb.clean(runtime or "python", 40).lower()
    need_list = {rb.clean(n, 40).lower() for n in _as_list(needs) if rb.clean(n, 40)}
    budget = max(1.0, _num(size_budget_mb, 300.0))
    base_text = rb.clean(base, 120).lower()
    pick = ""
    for key in ("distroless", "scratch", "alpine", "slim", "ubuntu"):
        if key in base_text:
            pick = key
            break
    if not pick:
        if "shell" in need_list or rt in ("python", "node"):
            pick = "slim"
        elif rt in ("go", "rust", "c", "cpp"):
            pick = "distroless"
        else:
            pick = "slim"
    spec = _BASE_HINTS[pick]
    stages = [{"name": "build", "from": "%s:%s" % (rt, "build" if pick != "distroless" else "builder"),
               "purpose": "compile / install dependencies"}]
    if pick in ("distroless", "scratch"):
        stages.append({"name": "runtime", "from": pick,
                       "purpose": "copy only the built artefact"})
    layer_order = [
        "1. base image (pinned by digest)",
        "2. OS packages (least churn)",
        "3. language runtime",
        "4. dependency manifest + lockfile",
        "5. dependencies install",
        "6. application source (most churn last)",
        "7. entrypoint + non-root user",
    ]
    est = spec["size_mb"] + (60 if "gpu" in need_list else 0)
    return {"ok": True, "runtime": rt, "base": pick,
            "base_note": spec["note"], "budget_mb": budget,
            "estimated_mb": est,
            "within_budget": est <= budget,
            "multi_stage": len(stages) > 1, "stages": stages,
            "layer_order": layer_order,
            "hardening": ["non-root USER", "pinned base digest",
                          "no build tools in the final stage",
                          "HEALTHCHECK where the runtime supports it"],
            "verdict": ("fits the budget" if est <= budget
                        else "over budget — shrink the base or split the image")}


def layer_audit(layers: Any = None) -> Dict[str, Any]:
    """Audit Dockerfile-style layers: total size, waste, cache friendliness."""
    rows = [l if isinstance(l, dict) else {"instruction": rb.clean(l, 300)} for l in _as_list(layers)]
    if not rows:
        return _missing("layers", [{"instruction": "RUN apt-get install -y curl", "size_mb": 12},
                                   {"instruction": "COPY . /app", "size_mb": 180}])
    total = 0.0
    findings = []
    for index, row in enumerate(rows, 1):
        size = max(0.0, _num(row.get("size_mb"), 0.0))
        total += size
        text = rb.clean(row.get("instruction") or row.get("cmd") or "", 300)
        low = text.lower()
        if re.search(r"apt-get install(?!.*--no-install-recommends)", low):
            findings.append({"layer": index, "issue": "apt recommends inflate the image",
                             "fix": "add --no-install-recommends and clean /var/lib/apt/lists/*"})
        if re.search(r"(pip|npm|yarn)\s+install(?!.*--no-cache)", low):
            findings.append({"layer": index, "issue": "package cache is baked in",
                             "fix": "use --no-cache / npm ci --omit=dev"})
        if low.startswith("copy . ") or low.startswith("add . "):
            findings.append({"layer": index, "issue": "COPY . invalidates the cache on every change",
                             "fix": "copy the manifest first, install, then copy the source"})
        if "curl" in low and "| sh" in low:
            findings.append({"layer": index, "issue": "piping a download into a shell",
                             "fix": "download, verify a checksum, then run"})
        if size > 200:
            findings.append({"layer": index, "issue": "layer is %.0f MB" % size,
                             "fix": "multi-stage build or move artefacts out"})
    return {"ok": True, "layers": len(rows), "total_mb": round(total, 1),
            "findings": findings, "finding_count": len(findings),
            "cache_score": max(0, 100 - 12 * len(findings)),
            "rule": "the most-changed instruction goes last; the lockfile before the source"}


def repro_build_plan(inputs: Any = None, toolchain: Any = None, lockfile: str = "") -> Dict[str, Any]:
    """What must be pinned for a byte-identical rebuild."""
    files = [rb.clean(f, 200) for f in _as_list(inputs) if rb.clean(f, 200)]
    tools = [t if isinstance(t, dict) else {"name": rb.clean(t, 60)} for t in _as_list(toolchain)]
    if not files and not tools:
        return _missing("inputs or toolchain", {"inputs": ["pyproject.toml", "uv.lock"],
                                                "toolchain": [{"name": "python", "version": "3.12.4"}]})
    pins = []
    for tool in tools:
        name = rb.clean(tool.get("name") or "", 60)
        version = rb.clean(tool.get("version") or "", 40)
        if not name:
            continue
        pins.append({"tool": name, "version": version or "UNPINNED",
                     "pinned": bool(re.search(r"\d+\.\d+", version))})
    unlocked = [p["tool"] for p in pins if not p["pinned"]]
    checks = [
        "pin the base image by digest (not a tag)",
        "pin every toolchain version",
        "commit the lockfile and install from it only",
        "set SOURCE_DATE_EPOCH for timestamp-independent output",
        "sort file inputs before archiving",
        "record the build command verbatim in the manifest",
    ]
    if lockfile:
        checks.append("lockfile supplied: %s" % rb.clean(lockfile, 200))
    else:
        unlocked.append("lockfile")
    return {"ok": True, "inputs": files, "pins": pins,
            "unpinned": unlocked, "checks": checks,
            "verdict": "reproducible once every unpinned item is fixed" if unlocked
                       else "inputs look fully pinned"}


def image_size_budget(layers: Any = None, budget_mb: float = 300.0) -> Dict[str, Any]:
    """Where the bytes went, and what to cut first."""
    rows = [l if isinstance(l, dict) else {"name": rb.clean(l, 80)} for l in _as_list(layers)]
    budget = max(1.0, _num(budget_mb, 300.0))
    if not rows:
        return _missing("layers", [{"name": "base", "size_mb": 80},
                                   {"name": "deps", "size_mb": 150},
                                   {"name": "app", "size_mb": 12}])
    sized = []
    for row in rows:
        name = rb.clean(row.get("name") or row.get("layer") or "layer", 80)
        size = max(0.0, _num(row.get("size_mb"), 0.0))
        sized.append({"name": name, "size_mb": size})
    total = sum(r["size_mb"] for r in sized)
    sized.sort(key=lambda r: -r["size_mb"])
    cuts = []
    for row in sized:
        if row["size_mb"] <= 0:
            continue
        cuts.append({"layer": row["name"], "save_mb": round(row["size_mb"] * 0.5, 1),
                     "how": "multi-stage copy or a slimmer base"})
        if len(cuts) == 3:
            break
    return {"ok": True, "total_mb": round(total, 1), "budget_mb": budget,
            "headroom_mb": round(budget - total, 1), "within_budget": total <= budget,
            "largest": sized[:5], "cut_first": cuts,
            "rule": "cut the largest layer first; a rebuild is cheaper than a new base"}


# =========================================================================== #
# rule-engine
# =========================================================================== #
def _resolve_path(facts: Dict[str, Any], path: str) -> Any:
    """Resolve `a.b.c` against nested facts (dicts and lists by index)."""
    node: Any = facts
    for part in [p for p in str(path or "").split(".") if p]:
        if isinstance(node, dict):
            node = node.get(part)
        elif isinstance(node, (list, tuple)):
            try:
                node = node[int(part)]
            except Exception:
                return None
        else:
            return None
    return node


_OPS = {
    "==": lambda a, b: a == b,
    "!=": lambda a, b: a != b,
    ">": lambda a, b: _num(a) > _num(b),
    ">=": lambda a, b: _num(a) >= _num(b),
    "<": lambda a, b: _num(a) < _num(b),
    "<=": lambda a, b: _num(a) <= _num(b),
    "in": lambda a, b: a in b if isinstance(b, (list, tuple, set, str)) else False,
    "not_in": lambda a, b: a not in b if isinstance(b, (list, tuple, set, str)) else True,
    "contains": lambda a, b: b in a if isinstance(a, (list, tuple, set, str)) else False,
}


def _eval_condition(cond: Any, facts: Dict[str, Any]) -> bool:
    if isinstance(cond, bool):
        return cond
    if isinstance(cond, dict):
        if "all" in cond:
            return all(_eval_condition(c, facts) for c in _as_list(cond["all"]))
        if "any" in cond:
            return any(_eval_condition(c, facts) for c in _as_list(cond["any"]))
        if "not" in cond:
            return not _eval_condition(cond["not"], facts)
        field = cond.get("field") or cond.get("fact") or cond.get("path") or ""
        op = rb.clean(cond.get("op") or "==", 12)
        value = cond.get("value")
        actual = _resolve_path(facts, field)
        fn = _OPS.get(op)
        if fn is None:
            return False
        try:
            return bool(fn(actual, value))
        except Exception:
            return False
    return False


def rule_eval(rules: Any = None, facts: Any = None, max_iterations: int = 10) -> Dict[str, Any]:
    """Forward-chain a rule set over facts until no rule fires (Drools/Easy Rules).

    A rule: {"name": "vip", "when": {...condition...}, "then": {"tier": "gold"}}.
    Conditions support all/any/not nesting, so both simple and composite rule
    sets evaluate the same way.  Firing stops when nothing new is produced.
    """
    rule_list = [r for r in _as_list(rules) if isinstance(r, dict)]
    if not rule_list:
        return _missing("rules", [{"name": "high-value",
                                   "when": {"field": "total", "op": ">=", "value": 100},
                                   "then": {"tier": "gold"}}])
    state = dict(facts) if isinstance(facts, dict) else {}
    fired: List[Dict[str, Any]] = []
    limit = max(1, _int(max_iterations, 10))
    for round_index in range(1, limit + 1):
        round_fired = 0
        for rule in rule_list:
            name = rb.clean(rule.get("name") or rule.get("id") or "rule", 80)
            if any(f["name"] == name for f in fired):
                continue
            if not _eval_condition(rule.get("when") or rule.get("if"), state):
                continue
            consequence = rule.get("then") or rule.get("actions") or {}
            applied = {}
            if isinstance(consequence, dict):
                for key, value in consequence.items():
                    state[key] = value
                    applied[key] = value
            fired.append({"name": name, "round": round_index, "applied": applied})
            round_fired += 1
        if round_fired == 0:
            break
    return {"ok": True, "fired": fired, "facts": state, "rounds": round_index,
            "fire_count": len(fired),
            "conflict_policy": "first rule wins; a rule fires at most once",
            "unfired": len(rule_list) - len(fired)}


def decision_table(rules: Any = None, inputs: Any = None) -> Dict[str, Any]:
    """Evaluate a decision table (conditions in columns, rows are rules)."""
    rule_list = [r for r in _as_list(rules) if isinstance(r, dict)]
    fact_map = inputs if isinstance(inputs, dict) else {}
    if not rule_list:
        return _missing("rules", [{"conditions": {"amount": {"op": ">", "value": 500}},
                                   "result": "manual_review"}])
    hits = []
    for index, rule in enumerate(rule_list, 1):
        conditions = rule.get("conditions") if isinstance(rule.get("conditions"), dict) else {}
        passed, detail = True, {}
        for field, expected in conditions.items():
            actual = _resolve_path(fact_map, field)
            if isinstance(expected, dict):
                op = rb.clean(expected.get("op") or "==", 12)
                value = expected.get("value")
            else:
                op, value = "==", expected
            fn = _OPS.get(op, _OPS["=="])
            try:
                ok = bool(fn(actual, value))
            except Exception:
                ok = False
            detail[field] = {"actual": actual, "expected": value, "op": op, "pass": ok}
            passed = passed and ok
        if passed:
            hits.append({"row": index, "result": rule.get("result") or rule.get("then"),
                         "detail": detail})
    return {"ok": True, "matched": hits[:20], "match_count": len(hits),
            "policy": "hit policy FIRST" if hits else "no row matched",
            "rows": len(rule_list)}


def cel_expr(expr: str = "", facts: Any = None) -> Dict[str, Any]:
    """Static audit of a CEL-style expression (never executed).

    CEL expressions look like `user.age >= 18 && user.country in ["PK","AE"]`.
    This parses the comparison atoms, resolves what it can against the facts and
    reports the ones that stay unknown.  It deliberately does NOT eval().
    """
    text = rb.clean(expr, 600)
    if not text:
        return _missing("expr", 'user.age >= 18 && user.country in ["PK", "AE"]')
    fact_map = facts if isinstance(facts, dict) else {}
    atoms = []
    for match in re.finditer(
            r'([A-Za-z_][\w.]*)\s*(==|!=|>=|<=|>|<|in|not\s+in|contains)\s*'
            r'(\[[^\]]*\]|"[^"]*"|\'[^\']*\'|-?\d+(?:\.\d+)?|true|false)', text):
        field, op, raw_value = match.group(1), match.group(2), match.group(3)
        op = re.sub(r"\s+", "_", op)
        if raw_value.startswith("["):
            try:
                value: Any = json.loads(raw_value.replace("'", '"'))
            except Exception:
                value = raw_value
        elif raw_value.startswith(('"', "'")):
            value = raw_value[1:-1]
        elif raw_value in ("true", "false"):
            value = raw_value == "true"
        else:
            value = float(raw_value)
        actual = _resolve_path(fact_map, field)
        fn = _OPS.get(op, _OPS["=="])
        try:
            known = actual is not None
            result = bool(fn(actual, value)) if known else None
        except Exception:
            known, result = False, None
        atoms.append({"field": field, "op": op, "value": value,
                      "actual": actual, "known": known, "result": result})
    brackets = text.count("(") - text.count(")")
    return {"ok": True, "atoms": atoms, "atom_count": len(atoms),
            "balanced_parens": brackets == 0,
            "operators": sorted({a["op"] for a in atoms}),
            "unevaluated": [a["field"] for a in atoms if not a["known"]],
            "verdict": ("well-formed" if atoms and brackets == 0
                        else "needs review"),
            "note": "static audit only — the expression is never executed"}


def policy_matrix(rules: Any = None, dimensions: Any = None) -> Dict[str, Any]:
    """Build a policy matrix and find uncovered or conflicting cells."""
    rule_list = [r for r in _as_list(rules) if isinstance(r, dict)]
    dims = [rb.clean(d, 40) for d in _as_list(dimensions) if rb.clean(d, 40)]
    if not rule_list:
        return _missing("rules", [{"role": "admin", "action": "write", "effect": "allow"}])
    if not dims:
        keys = set()
        for rule in rule_list:
            keys.update(k for k in rule if k in ("role", "action", "resource", "env"))
        dims = sorted(keys) or ["role", "action"]
    cells: Dict[Tuple, str] = {}
    conflicts = []
    for rule in rule_list:
        key = tuple(rb.clean(rule.get(d) or "*", 60).lower() for d in dims)
        effect = rb.clean(rule.get("effect") or rule.get("result") or "allow", 12).lower()
        if key in cells and cells[key] != effect:
            conflicts.append({"cell": dict(zip(dims, key)),
                              "effects": [cells[key], effect]})
        cells.setdefault(key, effect)
    values = {d: sorted({rb.clean(r.get(d) or "*", 60) for r in rule_list}) for d in dims}
    expected = 1
    for value_list in values.values():
        expected *= max(1, len(value_list))
    denied = sum(1 for effect in cells.values() if effect == "deny")
    return {"ok": True, "dimensions": dims, "values": values,
            "cells_defined": len(cells), "cells_possible": expected,
            "coverage_pct": round(100 * len(cells) / max(1, expected), 1),
            "deny_cells": denied, "conflicts": conflicts,
            "default": "deny (a missing cell must never mean allow)",
            "verdict": ("conflicts found" if conflicts else
                        "complete" if len(cells) >= expected else "gaps present")}


# =========================================================================== #
# workflow-orchestration
# =========================================================================== #
def durable_exec_plan(steps: Any = None, workflow_id: str = "wf") -> Dict[str, Any]:
    """Plan durable steps: what is journaled, what may be retried.

    Durable execution (Cadence/Temporal/Restate/DBOS/Inngest) requires every side
    effect to sit in a recorded step so a replay does not repeat it.
    """
    raw = [s if isinstance(s, dict) else {"name": rb.clean(s, 80)} for s in _as_list(steps)]
    if not raw:
        return _missing("steps", [{"name": "charge_card", "side_effect": True, "retries": 0},
                                  {"name": "send_email", "side_effect": True, "retries": 2}])
    wf = rb.clean(workflow_id or "wf", 80) or "wf"
    planned, warnings = [], []
    for index, step in enumerate(raw, 1):
        name = rb.clean(step.get("name") or step.get("id") or "step%d" % index, 80)
        effect = bool(step.get("side_effect"))
        retries = max(0, _int(step.get("retries"), 0))
        idempotent = bool(step.get("idempotent"))
        if effect and retries and not idempotent:
            warnings.append("%s retries a non-idempotent side effect" % name)
        planned.append({"order": index, "name": name,
                        "journaled": True, "side_effect": effect,
                        "retries": retries, "idempotent": idempotent,
                        "compensation": rb.clean(step.get("compensation") or "", 80) or None})
    return {"ok": True, "workflow_id": wf, "steps": planned,
            "warnings": warnings,
            "rules": ["every side effect is its own step",
                      "a replay must skip completed steps (journal lookup first)",
                      "timers and signals are recorded, never polled",
                      "workflow code stays deterministic; IO lives in activities"],
            "verdict": "safe to replay" if not warnings else "fix the warnings first"}


def saga_plan(steps: Any = None) -> Dict[str, Any]:
    """Plan compensating actions so a failure unwinds in reverse order."""
    raw = [s if isinstance(s, dict) else {"name": rb.clean(s, 80)} for s in _as_list(steps)]
    if not raw:
        return _missing("steps", [{"name": "reserve_stock", "compensate": "release_stock"},
                                  {"name": "charge", "compensate": "refund"}])
    forward, missing = [], []
    for index, step in enumerate(raw, 1):
        name = rb.clean(step.get("name") or "step%d" % index, 80)
        comp = rb.clean(step.get("compensate") or step.get("compensation") or "", 80)
        forward.append({"order": index, "action": name, "compensate": comp or None})
        if not comp and not step.get("optional"):
            missing.append(name)
    unwind = [row["compensate"] for row in reversed(forward) if row["compensate"]]
    return {"ok": True, "forward": forward, "unwind": unwind,
            "uncompensated": missing,
            "policy": "on failure run the compensations in reverse order, skipping finished ones",
            "verdict": "saga complete" if not missing else "add compensations for: %s" % ", ".join(missing)}


def signal_wait_plan(waits: Any = None, workflow_id: str = "wf") -> Dict[str, Any]:
    """Plan durable waits (signals/timers) and flag waits that cannot be woken."""
    raw = [w if isinstance(w, dict) else {"name": rb.clean(w, 80)} for w in _as_list(waits)]
    if not raw:
        return _missing("waits", [{"name": "payment_confirmed", "timeout_hours": 24},
                                  {"name": "manual_approval", "timeout_hours": 72}])
    wf = rb.clean(workflow_id or "wf", 80)
    planned, problems = [], []
    for index, wait in enumerate(raw, 1):
        name = rb.clean(wait.get("name") or wait.get("signal") or "wait%d" % index, 80)
        hours = _num(wait.get("timeout_hours"), 24.0)
        on_timeout = rb.clean(wait.get("on_timeout") or "fail", 20).lower()
        if hours <= 0:
            problems.append("%s has no timeout (a lost signal hangs the workflow)" % name)
        if on_timeout not in ("fail", "compensate", "continue", "escalate"):
            problems.append("%s has an unknown on_timeout=%r" % (name, on_timeout))
        planned.append({"order": index, "signal": name, "timeout_hours": hours,
                        "on_timeout": on_timeout, "durable": True})
    return {"ok": True, "workflow_id": wf, "waits": planned, "problems": problems,
            "rule": "every wait is durable and has an explicit timeout + fallback",
            "verdict": "ok" if not problems else "fix the problems first"}


def orchestration_check(steps: Any = None, edges: Any = None) -> Dict[str, Any]:
    """Validate a workflow graph: cycles, orphans, unreachable nodes."""
    nodes = [rb.clean(s.get("name") if isinstance(s, dict) else s, 80) for s in _as_list(steps)]
    nodes = [n for n in nodes if n]
    if not nodes:
        return _missing("steps", ["fetch", "validate", "write"])
    pairs = []
    for edge in _as_list(edges):
        if isinstance(edge, (list, tuple)) and len(edge) >= 2:
            pairs.append((rb.clean(edge[0], 80), rb.clean(edge[1], 80)))
        elif isinstance(edge, dict):
            src = rb.clean(edge.get("from") or edge.get("src") or "", 80)
            dst = rb.clean(edge.get("to") or edge.get("dst") or "", 80)
            if src and dst:
                pairs.append((src, dst))
    if not pairs:
        pairs = [(nodes[i], nodes[i + 1]) for i in range(len(nodes) - 1)]
    graph: Dict[str, List[str]] = {n: [] for n in nodes}
    unknown = set()
    for src, dst in pairs:
        if src not in graph:
            unknown.add(src)
            continue
        if dst not in graph:
            unknown.add(dst)
            continue
        graph[src].append(dst)
    indegree = {n: 0 for n in nodes}
    outdegree = {n: 0 for n in nodes}
    for src, targets in graph.items():
        outdegree[src] = len(targets)
        for dst in targets:
            indegree[dst] += 1
    roots = [n for n in nodes if indegree[n] == 0]
    # cycle detection (DFS colouring)
    colour = {n: 0 for n in nodes}
    cycles: List[List[str]] = []
    stack: List[str] = []

    def visit(node: str) -> None:
        colour[node] = 1
        stack.append(node)
        for nxt in graph.get(node, []):
            if colour.get(nxt) == 1:
                start = stack.index(nxt)
                cycles.append(stack[start:] + [nxt])
            elif colour.get(nxt) == 0:
                visit(nxt)
        stack.pop()
        colour[node] = 2

    for node in nodes:
        if colour[node] == 0:
            visit(node)
    reached = set()
    # Walk from the real entry points only.  A node with no inbound AND no
    # outbound edge is an isolated island, not a start: counting it as a root
    # would make every disconnected graph look connected.
    queue = [n for n in roots if outdegree[n] > 0]
    while queue:
        node = queue.pop()
        if node in reached:
            continue
        reached.add(node)
        queue.extend(graph.get(node, []))
    orphan = [n for n in nodes if n not in reached]
    return {"ok": True, "nodes": len(nodes), "edges": len(pairs),
            "roots": roots, "cycles": cycles[:5],
            "unreachable": orphan, "unknown_refs": sorted(unknown),
            "verdict": ("invalid" if cycles else
                        "disconnected" if orphan else "valid DAG")}


# =========================================================================== #
# cicd-pipeline
# =========================================================================== #
def pipeline_plan(stages: Any = None, triggers: Any = None, runner: str = "ubuntu") -> Dict[str, Any]:
    """Plan a pipeline: stage order, gating, and where it can fail fast."""
    raw = [s if isinstance(s, dict) else {"name": rb.clean(s, 60)} for s in _as_list(stages)]
    if not raw:
        return _missing("stages", [{"name": "lint", "seconds": 30},
                                   {"name": "test", "seconds": 240},
                                   {"name": "build", "seconds": 300, "needs": ["test"]}])
    trigger_list = [rb.clean(t, 40).lower() for t in _as_list(triggers) if rb.clean(t, 40)] or ["push"]
    planned, total = [], 0.0
    for index, stage in enumerate(raw, 1):
        name = rb.clean(stage.get("name") or "stage%d" % index, 60)
        seconds = _num(stage.get("seconds"), 60.0)
        needs = [rb.clean(n, 60) for n in _as_list(stage.get("needs")) if rb.clean(n, 60)]
        total += max(0.0, seconds)
        planned.append({"order": index, "name": name, "seconds": seconds,
                        "needs": needs or ([planned[-1]["name"]] if planned else []),
                        "fail_fast": bool(stage.get("fail_fast", index == 1)),
                        "artifacts": [rb.clean(a, 80) for a in _as_list(stage.get("artifacts"))]})
    fastest = min(planned, key=lambda s: s["seconds"]) if planned else None
    return {"ok": True, "runner": rb.clean(runner, 40) or "ubuntu",
            "triggers": trigger_list, "stages": planned,
            "critical_path_seconds": round(total, 1),
            "cheapest_first": fastest["name"] if fastest else "",
            "rules": ["cheap checks first (lint before tests before build)",
                      "cache dependencies between runs",
                      "gate merges on the test stage, not the build stage"],
            "verdict": "runs in ~%.0fs on a cold runner" % total}


def runner_matrix(targets: Any = None, os_list: Any = None, runtime_list: Any = None) -> Dict[str, Any]:
    """Build a CI matrix, then prune the combinations that cannot work."""
    target_list = [rb.clean(t, 80) for t in _as_list(targets) if rb.clean(t, 80)]
    oses = [rb.clean(o, 40).lower() for o in _as_list(os_list) if rb.clean(o, 40)] or ["ubuntu-latest"]
    runtimes = [rb.clean(r, 40) for r in _as_list(runtime_list) if rb.clean(r, 40)] or ["default"]
    if not target_list:
        return _missing("targets", ["cs", "course"])
    combos = []
    skipped = []
    for target in target_list:
        for os_name in oses:
            for runtime in runtimes:
                if os_name == "windows-latest" and target.lower() in ("gpu", "cuda"):
                    skipped.append({"target": target, "os": os_name, "runtime": runtime,
                                    "reason": "no CUDA on hosted Windows runners"})
                    continue
                combos.append({"target": target, "os": os_name, "runtime": runtime})
    return {"ok": True, "combinations": combos, "count": len(combos),
            "skipped": skipped, "skip_count": len(skipped),
            "estimate": {"jobs": len(combos), "minutes": len(combos) * 6},
            "rule": "prune impossible cells instead of letting them fail red"}


def gate_policy(checks: Any = None, thresholds: Any = None, mode: str = "enforce") -> Dict[str, Any]:
    """Turn check results into a merge gate decision."""
    rows = [c if isinstance(c, dict) else {"name": rb.clean(c, 60)} for c in _as_list(checks)]
    if not rows:
        return _missing("checks", [{"name": "tests", "passed": 120, "failed": 0},
                                   {"name": "coverage", "value": 81.5}])
    limits = thresholds if isinstance(thresholds, dict) else {}
    results, failed = [], []
    for row in rows:
        name = rb.clean(row.get("name") or "check", 60)
        failed_count = _int(row.get("failed"), 0)
        value = row.get("value")
        limit = limits.get(name)
        ok = failed_count == 0
        if limit is not None and value is not None:
            try:
                ok = ok and float(value) >= float(limit)
            except Exception:
                ok = False
        results.append({"name": name, "ok": ok, "value": value,
                        "failed": failed_count, "threshold": limit})
        if not ok:
            failed.append(name)
    policy_mode = rb.clean(mode or "enforce", 20).lower()
    decision = "block" if failed else "allow"
    if policy_mode == "advisory" and failed:
        decision = "allow-with-warning"
    return {"ok": True, "mode": policy_mode, "checks": results,
            "failed": failed, "decision": decision,
            "rule": "a gate blocks on a failed hard check; advisory mode only warns"}


__all__ = [
    "sandbox_plan", "isolation_check", "exec_plan", "mount_policy", "egress_policy",
    "image_plan", "layer_audit", "repro_build_plan", "image_size_budget",
    "rule_eval", "decision_table", "cel_expr", "policy_matrix",
    "durable_exec_plan", "saga_plan", "signal_wait_plan", "orchestration_check",
    "pipeline_plan", "runner_matrix", "gate_policy",
]
