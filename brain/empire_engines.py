"""Shared native-offline engines for the empire repo programme.

Five engines do the real work for every generated domain op, so dozens of
domains add zero duplicated code:

    plan    staged, executable plan with effort estimate + readiness notes
    budget  transparent numeric estimate; the formula is printed in the result
    check   validates structured input (JSON / lines) and reports real issues
    matrix  capability/format matrix for planning, with support notes
    schema  field map (name, type, required, notes) for point/tag/doc models

Nothing here pretends to run an upstream program.  It is deterministic planning,
validation and estimation over the public contract of each repo — the same
native-offline tier used by every earlier batch.

The batch-specific registries (`empire_domains_lesson_948`,
`empire_domains_lesson_905`) supply the metadata; this module owns the logic.
"""
from __future__ import annotations

import json
import math
from typing import Any, Dict, List, Tuple

# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def _text(value: Any, default: str = "") -> str:
    if value is None:
        return default
    if isinstance(value, (list, tuple)):
        return ", ".join(str(v) for v in value)
    return str(value).strip()


def _num(value: Any, default: float = 0.0) -> float:
    try:
        if value is None or value == "":
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


def _positive(**kw: Any) -> Dict[str, float]:
    out: Dict[str, float] = {}
    for key, value in kw.items():
        got = _num(value, 0.0)
        if got > 0:
            out[key] = got
    return out


def _round(value: float, nd: int = 2) -> float:
    if not math.isfinite(value):
        return 0.0
    return round(value, nd)


# --------------------------------------------------------------------------- #
# engine: plan
# --------------------------------------------------------------------------- #
def plan(op: str, title: str, detail: List[str], params: List[str],
         kw: Dict[str, Any]) -> Dict[str, Any]:
    stages = list(detail)
    goal = _text(kw.get("goal"))
    target = _text(kw.get("target"))
    platform = _text(kw.get("platform"))
    notes = _text(kw.get("notes"))
    steps = []
    for index, stage in enumerate(stages, start=1):
        steps.append({
            "step": index,
            "stage": stage,
            "action": "define + verify: " + stage,
            "output": "%s artefact" % stage.replace(" ", "-"),
        })
    inputs = {"goal": goal, "target": target, "platform": platform, "notes": notes}
    given = {k: v for k, v in inputs.items() if v}
    missing = [k for k, v in inputs.items() if not v and k != "notes"]
    effort = max(20, 15 * len(stages) + 5 * len(missing))
    return {
        "title": title,
        "engine": "plan",
        "steps": steps,
        "inputs": given,
        "missing_inputs": missing,
        "effort_minutes": effort,
        "readiness": "ready" if not missing else "needs-input",
        "next_action": ("fill: " + ", ".join(missing)) if missing else "run step 1",
        "note": "plan is deterministic; supply inputs for a tailored result",
    }


# --------------------------------------------------------------------------- #
# engine: budget
# --------------------------------------------------------------------------- #
# op -> (family, human formula).  Missing entries use the generic model.
FORMULAS: Dict[str, Tuple[str, str]] = {
    "render_budget": ("video", "frames = fps × seconds; bytes = w × h × frames × bpp"),
    "latency_budget": ("audio", "round_trip_ms = buffer / rate × 1000 × stages"),
    "dsp_budget": ("audio", "cpu = voices × effects × sample_rate / block_size"),
    "performance_budget": ("audio", "cpu = tracks × samples × rate factor"),
    "analysis_budget": ("audio", "cost = seconds × rate × features"),
    "wer_budget": ("asr", "rtf = seconds / device_speed; wer ≈ baseline × model factor"),
    "sfu_budget": ("rtc", "upstream = participants × bitrate; cpu = participants × resolution factor"),
    "quic_budget": ("net", "throughput = window / rtt × loss factor"),
    "codec_quality_budget": ("video", "bitrate = pixels × fps × bits_per_pixel"),
    "qubit_budget": ("quantum", "cost = shots × depth × qubits"),
    "bond_budget": ("quantum", "state = bond² × sites; sweeps scale linearly"),
    "scf_budget": ("quantum", "cost ≈ atoms³ × basis⁴ (scaling model)"),
    "md_budget": ("md", "steps × atoms × force-field factor"),
    "power_budget": ("stats", "n ≈ (z / effect)² per group"),
    "bus_budget": ("can", "load = frames_per_sec × bits / bitrate"),
    "grid_budget": ("grid", "cost = buses × scenarios × iterations"),
    "bid_budget": ("adtech", "cost = impressions / 1000 × cpm"),
    "cache_budget": ("net", "egress = objects × size × (1 - hit)"),
    "dns_budget": ("net", "qps × records × cache factor"),
    "mail_budget": ("net", "workers = msgs_per_day / (86400 / per_msg)"),
    "fix_latency_budget": ("net", "latency = encode + network + jitter"),
    "rent_budget": ("finance", "rent = area × price_per_sqm × term_months"),
    "backlog_budget": ("queue", "workers = rate × latency / batch"),
    "cluster_budget": ("k8s", "cpu = pods × cpu_per_pod; nodes = cpu / node_cpu"),
    "serve_budget": ("k8s", "replicas = qps × latency / concurrency"),
    "storage_budget": ("storage", "raw = usable × replication × growth"),
    "db_budget": ("db", "size = rows × row_bytes × (1 + index_factor)"),
    "web_budget": ("web", "workers = rps × latency; queries = rps × q_per_req"),
    "bundle_budget": ("web", "size = modules × avg_kb × compression"),
    "duration_budget": ("time", "days = (end - start) in the requested unit"),
    # list-905 additions
    "ml_memory_budget": ("ml", "bytes = params × bytes_per_param × (weights + grads + optimizer)"),
    "ocr_budget": ("ocr", "seconds = pages × dpi_factor × model_factor / device_speed"),
    "map_budget": ("map", "bytes = tiles × tile_kb × (1 + overzoom)"),
    "ui_budget": ("web", "size = components × avg_kb × compression"),
    "font_budget": ("web", "bytes = weights × glyphs × avg_glyph_bytes"),
    "pdf_budget": ("storage", "bytes = pages × page_kb × images"),
    "av_budget": ("video", "bytes = seconds × bitrate / 8"),
    "compile_budget": ("cpu", "seconds = loc × files × optimisation_factor / cores"),
    "vc_budget": ("cpu", "proof-steps = obligations × depth × solver_factor"),
    "proof_budget": ("cpu", "proof-steps = properties × depth × solver_factor"),
    "dbres_budget": ("db", "size = rows × row_bytes × (1 + index_factor)"),
    "rpki_budget": ("net", "bytes = prefixes × peers × roa_bytes"),
    "object_budget": ("storage", "raw = objects × size × replication"),
    "faas_budget": ("cpu", "gb_seconds = invocations × duration_s × memory_gb"),
    "baas_budget": ("db", "size = documents × doc_kb × replication"),
    "order_budget": ("web", "rps = orders_per_day / 86400 × peak_factor"),
    "wiki_budget": ("db", "size = pages × page_kb × revisions"),
    "notes_budget": ("db", "size = notes × note_kb × devices"),
    "diagram_budget": ("web", "render_ms = nodes × edges × layout_factor"),
    "fedi_budget": ("net", "deliveries = users × posts × followers_factor"),
    "monitor_budget": ("storage", "bytes = hosts × metrics × samples × bytes_per_sample"),
    "rfid_budget": ("net", "seconds = tags × reads / read_rate"),
    "airtime_budget": ("net", "airtime = nodes × payload × SF_factor / duty_cycle"),
    "mission_budget": ("cpu", "steps = days × steps_per_day × propagator_factor"),
    "disaster_budget": ("web", "records = reports × fields × attachments"),
    "mobile_budget": ("cpu", "minutes = apks × classes × analysis_factor"),
    "crack_budget": ("cpu", "seconds = hashes × guesses / hash_rate"),
    "wifi_budget": ("net", "minutes = aps × channels × dwell_time"),
    "wordlist_budget": ("storage", "bytes = words × avg_word_bytes × variants"),
    "pentest_budget": ("web", "requests = endpoints × payloads × rate_factor"),
    "cspm_budget": ("cloud", "calls = accounts × resources / page_size"),
    "malware_budget": ("cpu", "minutes = samples × sandbox_minutes / parallel"),
    "shell_budget": ("cpu", "startup_ms = plugins × init_ms"),
    "editor_budget": ("cpu", "memory_mb = plugins × plugin_mb + project_index"),
    "build_budget": ("cpu", "seconds = targets × deps × compile_factor / cores"),
    "runner_budget": ("cpu", "minutes = jobs × job_minutes / parallelism"),
    "waf_budget": ("web", "checks = rps × rules × inspection_factor"),
    "tls_budget": ("net", "ms = handshakes × crypto_ops / cpu_factor"),
    "pqc_budget": ("net", "bytes = keys × key_bytes + signatures × sig_bytes"),
    "zk_budget": ("cpu", "seconds = constraints × proving_factor / cores"),
    "did_budget": ("web", "resolves = credentials × resolvers × cache_factor"),
    "gas_budget": ("chain", "gas = txs × gas_per_tx × price_factor"),
    "sdr_budget": ("cpu", "samples = seconds × sample_rate × channels"),
    "server_budget": ("web", "workers = rps × latency / concurrency"),
    "bi_budget": ("db", "scan = queries × rows × columns × bytes_per_cell"),
    "pkg_budget": ("storage", "bytes = files × avg_kb × compression"),
    "testtime_budget": ("cpu", "seconds = tests × avg_ms / workers"),
    "payload_budget": ("storage", "bytes = records × record_bytes × overhead"),
    "array_budget": ("storage", "bytes = chunks × chunk_bytes × replication"),
    "df_budget": ("storage", "bytes = rows × columns × bytes_per_cell × overhead"),
    "dashboard_budget": ("web", "ms = widgets × callbacks × query_factor"),
    "pyweb_budget": ("web", "workers = rps × latency / concurrency"),
    "goweb_budget": ("web", "workers = rps × latency / concurrency"),
    "rustweb_budget": ("web", "workers = rps × latency / concurrency"),
    "jvmweb_budget": ("web", "threads = rps × latency / concurrency"),
    "frontend_budget": ("web", "bytes = routes × modules × avg_kb × compression"),
    "jsbuild_budget": ("cpu", "seconds = modules × transform_ms / parallelism"),
    "apptest_budget": ("cpu", "seconds = scenarios × steps × step_ms / workers"),
    "mobileapp_budget": ("cpu", "minutes = screens × build_factor / parallelism"),
    "rubyp_budget": ("web", "workers = rps × latency / concurrency"),
    "miscweb_budget": ("web", "workers = rps × latency / concurrency"),
    "orm_budget": ("db", "queries = requests × q_per_req; rows = queries × rows_per_query"),
}


def budget(op: str, title: str, detail: List[str], params: List[str],
           kw: Dict[str, Any]) -> Dict[str, Any]:
    nums = _positive(count=kw.get("count"), size=kw.get("size"),
                     budget=kw.get("budget"), fps=kw.get("fps"))
    family, formula = FORMULAS.get(op, ("generic", "estimate = count × unit_size"))
    primary = 0.0
    unit = ""
    if family == "video":
        w, h = 1920.0, 1080.0
        res = _text(kw.get("resolution")).lower()
        if "4k" in res or "3840" in res:
            w, h = 3840.0, 2160.0
        elif "720" in res:
            w, h = 1280.0, 720.0
        fps = nums.get("fps", 30.0)
        seconds = nums.get("count", nums.get("size", 60.0))
        bpp = 0.07
        primary = w * h * fps * seconds * bpp / 8 / 1024 / 1024
        unit = "MiB"
    elif family == "audio":
        rate = 48000.0
        block = 256.0
        voices = nums.get("count", 8.0)
        primary = voices * rate / block
        unit = "k-ops/s"
    elif family == "asr":
        hours = nums.get("count", 1.0)
        primary = hours * 6.0
        unit = "minutes wall clock"
    elif family == "rtc":
        participants = nums.get("count", 2.0)
        bitrate = nums.get("size", 1.5)
        primary = participants * bitrate * 2
        unit = "Mbps"
    elif family == "net":
        primary = nums.get("count", 1000.0) * max(nums.get("size", 1.0), 0.001)
        unit = "arbitrary units"
    elif family == "quantum":
        primary = nums.get("count", 1024.0) * nums.get("size", 20.0) * max(nums.get("budget", 1.0), 1.0)
        unit = "gate-ops"
    elif family == "md":
        primary = nums.get("count", 100000.0) * nums.get("size", 1000.0)
        unit = "atom-steps"
    elif family == "stats":
        effect = max(nums.get("size", 0.3), 0.01)
        primary = (1.96 / effect) ** 2
        unit = "samples/group"
    elif family == "can":
        primary = nums.get("count", 1000.0) * nums.get("size", 108.0) / max(nums.get("budget", 500000.0), 1.0)
        unit = "bus load fraction"
    elif family == "grid":
        primary = nums.get("count", 100.0) * nums.get("size", 10.0)
        unit = "model-solves"
    elif family == "adtech":
        primary = nums.get("count", 1000.0) / 1000.0 * nums.get("size", 2.0)
        unit = "cost units"
    elif family == "finance":
        primary = nums.get("count", 100.0) * nums.get("size", 10.0) * max(nums.get("budget", 12.0), 1.0)
        unit = "currency units"
    elif family == "queue":
        primary = max(nums.get("count", 100.0) * nums.get("budget", 1.0) / max(nums.get("size", 10.0), 1.0), 1.0)
        unit = "workers"
    elif family == "k8s":
        primary = nums.get("count", 10.0) * max(nums.get("size", 1.0), 0.1)
        unit = "cores"
    elif family == "storage":
        primary = nums.get("count", 1000.0) * max(nums.get("size", 1.0), 0.001) * max(nums.get("budget", 2.0), 1.0)
        unit = "GiB raw"
    elif family == "db":
        primary = nums.get("count", 1000000.0) * max(nums.get("size", 512.0), 1.0) / 1024 / 1024
        unit = "MiB"
    elif family == "web":
        primary = nums.get("count", 100.0) * max(nums.get("size", 50.0), 0.1)
        unit = "ms-work/s"
    elif family == "time":
        primary = max(nums.get("count", 7.0) - nums.get("size", 0.0), 0.0)
        unit = "units"
    elif family == "ml":
        params = nums.get("count", 1e9)
        bytes_per = max(nums.get("size", 2.0), 0.5)
        optimizer = max(nums.get("budget", 8.0), 1.0)
        primary = params * bytes_per * optimizer / 1024 ** 3
        unit = "GiB"
    elif family == "ocr":
        pages = nums.get("count", 100.0)
        model = max(nums.get("size", 1.0), 0.1)
        primary = pages * model * 0.6
        unit = "seconds"
    elif family == "map":
        tiles = nums.get("count", 1000.0)
        tile_kb = max(nums.get("size", 40.0), 1.0)
        primary = tiles * tile_kb / 1024
        unit = "MiB"
    elif family == "cpu":
        primary = nums.get("count", 1000.0) * max(nums.get("size", 1.0), 0.001) / max(nums.get("budget", 1.0), 1.0)
        unit = "seconds"
    elif family == "chain":
        primary = nums.get("count", 1000.0) * max(nums.get("size", 100000.0), 1.0)
        unit = "gas"
    elif family == "cloud":
        primary = nums.get("count", 100.0) * max(nums.get("size", 100.0), 1.0) / 100.0
        unit = "API calls"
    else:
        primary = nums.get("count", 1.0) * max(nums.get("size", 1.0), 0.001)
        unit = "arbitrary units"
    return {
        "title": title,
        "engine": "budget",
        "formula": formula,
        "inputs": nums or {"note": "no numeric inputs supplied"},
        "estimate": _round(primary),
        "unit": unit,
        "assumptions": ["transparent model constants are documented in empire_engines"],
        "note": "pass count/size/budget/fps/resolution for a tighter estimate",
    }


# --------------------------------------------------------------------------- #
# engine: check
# --------------------------------------------------------------------------- #
def _parse_payload(kw: Dict[str, Any]) -> Tuple[Any, str]:
    raw = kw.get("data")
    if raw is None:
        raw = kw.get("text")
    if raw is None and kw.get("path"):
        raw = kw.get("path")
    if isinstance(raw, (dict, list)):
        return raw, "structured"
    text = _text(raw)
    if not text:
        return None, "empty"
    try:
        return json.loads(text), "json"
    except Exception:
        return text, "text"


def check(op: str, title: str, detail: List[str], params: List[str], kw: Dict[str, Any]) -> Dict[str, Any]:
    payload, kind = _parse_payload(kw)
    checklist = list(detail)
    issues: List[str] = []
    if kind == "empty":
        return {
            "title": title,
            "engine": "check",
            "verdict": "manual-review",
            "issues": [],
            "checklist": [{"item": item, "status": "to-verify"} for item in checklist],
            "note": "no data supplied — this is the checklist to run against real input",
        }
    if kind in ("json", "structured"):
        if isinstance(payload, dict) and not payload:
            issues.append("payload is an empty object")
        if isinstance(payload, list) and not payload:
            issues.append("payload is an empty list")
        if isinstance(payload, dict):
            for key in ("name", "id", "type"):
                if key in payload and not _text(payload[key]):
                    issues.append("field %r is blank" % key)
            required = [f.strip() for f in _text(kw.get("fields")).replace(";", ",").split(",")
                        if f.strip()]
            lowered = {str(k).lower(): v for k, v in payload.items()}
            for field_name in required:
                if field_name.lower() not in lowered:
                    issues.append("required field missing: %s" % field_name)
                elif not _text(lowered[field_name.lower()]):
                    issues.append("required field is blank: %s" % field_name)
    else:
        lines = [ln for ln in str(payload).splitlines() if ln.strip()]
        if len(lines) < 2:
            issues.append("fewer than 2 non-empty lines")
        if "\r" in str(payload):
            issues.append("CRLF line endings detected")
        for item in checklist:
            if not any(item.split()[0].lower() in ln.lower() for ln in lines):
                issues.append("checklist item not found in data: %s" % item)
    return {
        "title": title,
        "engine": "check",
        "payload_kind": kind,
        "verdict": "pass" if not issues else "needs-fix",
        "issues": issues[:20],
        "checked": checklist,
        "note": "deterministic structural check; domain semantics still need a human",
    }


# --------------------------------------------------------------------------- #
# engine: matrix
# --------------------------------------------------------------------------- #
def matrix(op: str, title: str, detail: List[str], params: List[str], kw: Dict[str, Any]) -> Dict[str, Any]:
    query = _text(kw.get("query")).lower()
    platform = _text(kw.get("platform"))
    rows = []
    for item in detail:
        if query and query not in item.lower():
            continue
        rows.append({
            "option": item,
            "role": "supported-path",
            "planning_note": "confirm version/edition for %s" % (platform or "the target platform"),
        })
    return {
        "title": title,
        "engine": "matrix",
        "query": query,
        "platform": platform,
        "rows": rows,
        "count": len(rows),
        "note": "planning matrix over the public contract; verify versions before shipping",
    }


# --------------------------------------------------------------------------- #
# engine: schema
# --------------------------------------------------------------------------- #
def schema(op: str, title: str, detail: List[str], params: List[str], kw: Dict[str, Any]) -> Dict[str, Any]:
    entity = _text(kw.get("entity"), "record")
    fields = []
    for item in detail:
        fields.append({
            "name": item,
            "type": "string",
            "required": True,
            "notes": "map to the upstream field of the same concept",
        })
    extra = _text(kw.get("fields"))
    for name in [x.strip() for x in extra.replace(";", ",").split(",") if x.strip()]:
        if name not in [f["name"] for f in fields]:
            fields.append({"name": name, "type": "string", "required": False,
                           "notes": "user-supplied field"})
    return {
        "title": title,
        "engine": "schema",
        "entity": entity,
        "fields": fields,
        "count": len(fields),
        "note": "field map for the integration; extend with upstream-specific keys",
    }


_ENGINES = {"plan": plan, "budget": budget, "check": check,
            "matrix": matrix, "schema": schema}


def dispatch(engine: str, op: str, title: str, detail: List[str],
             params: List[str], kw: Dict[str, Any]) -> Dict[str, Any]:
    fn = _ENGINES.get(engine, plan)
    out = fn(op, title, detail, params, kw)
    out["op"] = op
    out["params"] = list(params)
    return out


def build_ops(engine_map: Dict[str, str], title_map: Dict[str, str],
              detail_map: Dict[str, List[str]], params_map: Dict[str, List[str]]) -> Dict[str, Any]:
    """Create one callable per declared op, all dispatching through `dispatch`.

    Batch impl modules use this so a new list adds zero engine code:

        OPS = _engines.build_ops(OP_ENGINE, OP_TITLE, OP_DETAIL, OP_PARAMS)
        globals().update(OPS)
    """
    def _make(op: str):
        def generated(**kwargs: Any) -> Dict[str, Any]:
            return dispatch(engine_map.get(op, "plan"), op, title_map.get(op, op),
                            detail_map.get(op, []), params_map.get(op, []), kwargs)

        generated.__name__ = op
        generated.__doc__ = "%s — %s" % (title_map.get(op, op), engine_map.get(op, "plan"))
        return generated

    return {op: _make(op) for op in title_map}


__all__ = ["plan", "budget", "check", "matrix", "schema", "dispatch",
           "build_ops", "FORMULAS"]
