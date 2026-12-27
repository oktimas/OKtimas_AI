"""Ray layer — local, offline, deterministic.

State: OKTIMAS_RAY_STATE / OKTIMAS_RAY_AUDIT_LOG. Stdlib only. Never raises.
"""
import json
import os
from pathlib import Path
from typing import Any, Dict, Optional

VERSION = "1.0.0"


def _state_path() -> Path:
    p = os.environ.get("OKTIMAS_RAY_STATE")
    if p:
        return Path(p)
    base = Path.home() / ".oktimas"
    base.mkdir(parents=True, exist_ok=True)
    return base / "ray_state.json"


def _audit_path() -> Path:
    p = os.environ.get("OKTIMAS_RAY_AUDIT_LOG")
    if p:
        return Path(p)
    base = Path.home() / ".oktimas"
    base.mkdir(parents=True, exist_ok=True)
    return base / "ray_audit.jsonl"


def _load() -> Dict[str, Any]:
    sp = _state_path()
    try:
        if sp.exists():
            return json.loads(sp.read_text(encoding="utf-8"))
    except Exception:
        pass
    return {"tasks": {}, "actors": {}, "objects": {}, "cluster": {},
            "serve": {}, "tune": {}, "rllib": {}, "data": {}}


def _save(s: Dict[str, Any]) -> None:
    sp = _state_path()
    try:
        sp.parent.mkdir(parents=True, exist_ok=True)
        sp.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass


def _audit(msg: str) -> None:
    try:
        ap = _audit_path()
        ap.parent.mkdir(parents=True, exist_ok=True)
        with ap.open("a", encoding="utf-8") as fh:
            fh.write(msg + "\n")
    except Exception:
        pass


def is_available() -> bool:
    return True


def _err(msg: str) -> str:
    return f"❌ {msg}"


def _num(v: Any, default=0):
    try:
        return int(v)
    except (TypeError, ValueError):
        try:
            return float(v)
        except (TypeError, ValueError):
            return default


def tool_ray(op: str = "check", name: str = "", func: str = "",
             num_cpus: Any = 1, num_gpus: Any = 0, memory: Any = 0,
             class_name: str = "", object_id: str = "", size_mb: Any = 0,
             ttl: Any = 0, node_id: str = "", cpus: Any = 0, gpus: Any = 0,
             deployment: str = "", route: str = "", num_replicas: Any = 1,
             experiment: str = "", search_space: str = "{}",
             num_samples: Any = 10, algorithm: str = "", env: str = "",
             num_workers: Any = 1, dataset: str = "", path: str = "",
             fmt: str = "", confirm: str = "", **kwargs) -> str:
    try:
        s = _load()
        op = (op or "check").strip().lower()

        # ---- tasks ----
        if op in ("task_add", "task create"):
            if not name or not func:
                return _err("name and func required")
            tasks = s.setdefault("tasks", {})
            if name in tasks:
                return _err(f"task '{name}' already exists")
            tasks[name] = {"name": name, "func": func,
                           "num_cpus": _num(num_cpus),
                           "num_gpus": _num(num_gpus), "memory": _num(memory)}
            _save(s)
            _audit(f"task_add {name}")
            return f"Task '{name}' ({func}) add kiya"

        if op in ("tasks", "task_list"):
            tasks = s.get("tasks", {})
            if not tasks:
                return "TASKS: (none)"
            lines = ["TASKS:"]
            for n, t in tasks.items():
                lines.append(f"  - {n}: {t.get('func')}")
            return "\n".join(lines)

        if op in ("task_show", "task get"):
            tasks = s.get("tasks", {})
            if name not in tasks:
                return _err(f"task '{name}' not found")
            t = tasks[name]
            return (f"Task: {name}\nfunc: {t.get('func')}\n"
                    f"cpus: {t.get('num_cpus')} gpus: {t.get('num_gpus')} "
                    f"mem: {t.get('memory')}")

        if op in ("task_remove", "task delete"):
            tasks = s.get("tasks", {})
            if name not in tasks:
                return _err(f"task '{name}' not found")
            del tasks[name]
            _save(s)
            return f"Task '{name}' removed"

        # ---- actors ----
        if op in ("actor_add", "actor create"):
            if not name or not class_name:
                return _err("name and class_name required")
            actors = s.setdefault("actors", {})
            if name in actors:
                return _err(f"actor '{name}' already exists")
            actors[name] = {"name": name, "class_name": class_name,
                            "num_cpus": _num(num_cpus),
                            "num_gpus": _num(num_gpus)}
            _save(s)
            _audit(f"actor_add {name}")
            return f"Actor '{name}' ({class_name}) add kiya"

        if op in ("actors", "actor_list"):
            actors = s.get("actors", {})
            if not actors:
                return "ACTORS: (none)"
            lines = ["ACTORS:"]
            for n, a in actors.items():
                lines.append(f"  - {n}: {a.get('class_name')}")
            return "\n".join(lines)

        if op in ("actor_show", "actor get"):
            actors = s.get("actors", {})
            if name not in actors:
                return _err(f"actor '{name}' not found")
            a = actors[name]
            return (f"Actor: {name}\nclass: {a.get('class_name')}\n"
                    f"cpus: {a.get('num_cpus')} gpus: {a.get('num_gpus')}")

        if op in ("actor_remove", "actor delete"):
            actors = s.get("actors", {})
            if name not in actors:
                return _err(f"actor '{name}' not found")
            del actors[name]
            _save(s)
            return f"Actor '{name}' removed"

        # ---- objects ----
        if op in ("object_put", "object add"):
            if not object_id:
                return _err("object_id required")
            objs = s.setdefault("objects", {})
            size = _num(size_mb)
            objs[object_id] = {"object_id": object_id, "size_mb": size,
                               "ttl": _num(ttl)}
            _save(s)
            _audit(f"object_put {object_id}")
            return f"Object '{object_id}' ({size} MB) put kiya"

        if op in ("objects", "object_list"):
            objs = s.get("objects", {})
            if not objs:
                return "OBJECTS: (none)"
            lines = ["OBJECTS:"]
            for n, o in objs.items():
                lines.append(f"  - {n}: {o.get('size_mb')} MB")
            return "\n".join(lines)

        if op in ("object_get", "object get"):
            objs = s.get("objects", {})
            if object_id not in objs:
                return _err(f"object '{object_id}' not found")
            o = objs[object_id]
            return (f"Object: {object_id}\nsize: {o.get('size_mb')} MB\n"
                    f"ttl: {o.get('ttl')}")

        if op in ("object_remove", "object delete"):
            objs = s.get("objects", {})
            if object_id not in objs:
                return _err(f"object '{object_id}' not found")
            del objs[object_id]
            _save(s)
            return f"Object '{object_id}' removed"

        # ---- cluster ----
        if op in ("cluster_add", "cluster join"):
            if not node_id:
                return _err("node_id required")
            nodes = s.setdefault("cluster", {})
            nodes[node_id] = {"node_id": node_id, "cpus": _num(cpus),
                              "gpus": _num(gpus), "memory": _num(memory)}
            _save(s)
            _audit(f"cluster_add {node_id}")
            return (f"Node '{node_id}' add kiya "
                    f"(cpus={_num(cpus)}, gpus={_num(gpus)})")

        if op in ("cluster", "cluster_list"):
            nodes = s.get("cluster", {})
            if not nodes:
                return "CLUSTER: (none)"
            lines = ["CLUSTER:"]
            for n, nd in nodes.items():
                lines.append(f"  - {n}: cpus={nd.get('cpus')} "
                             f"gpus={nd.get('gpus')} mem={nd.get('memory')}")
            return "\n".join(lines)

        if op in ("cluster_remove", "cluster leave"):
            nodes = s.get("cluster", {})
            if node_id not in nodes:
                return _err(f"node '{node_id}' not found")
            del nodes[node_id]
            _save(s)
            return f"Node '{node_id}' removed"

        # ---- serve ----
        if op in ("serve_add", "serve create"):
            if not deployment:
                return _err("deployment required")
            serv = s.setdefault("serve", {})
            serv[deployment] = {"deployment": deployment, "route": route,
                                "num_replicas": _num(num_replicas)}
            _save(s)
            _audit(f"serve_add {deployment}")
            return (f"Deployment '{deployment}' add kiya "
                    f"(route={route}, replicas={_num(num_replicas)})")

        if op in ("serve", "serve_list"):
            serv = s.get("serve", {})
            if not serv:
                return "SERVE: (none)"
            lines = ["SERVE:"]
            for n, d in serv.items():
                lines.append(f"  - {n}: {d.get('route')} "
                             f"replicas={d.get('num_replicas')}")
            return "\n".join(lines)

        # ---- tune ----
        if op in ("tune_add", "tune create"):
            if not experiment:
                return _err("experiment required")
            try:
                space = json.loads(search_space) if search_space else {}
                if not isinstance(space, dict):
                    raise ValueError("bad space")
            except Exception:
                return _err("bad search_space")
            tunes = s.setdefault("tune", {})
            tunes[experiment] = {"experiment": experiment, "search_space": space,
                                 "num_samples": _num(num_samples)}
            _save(s)
            _audit(f"tune_add {experiment}")
            return (f"Tune '{experiment}' add kiya "
                    f"(samples={_num(num_samples)})")

        if op in ("tune", "tune_list"):
            tunes = s.get("tune", {})
            if not tunes:
                return "TUNE: (none)"
            lines = ["TUNE:"]
            for n, t in tunes.items():
                lines.append(f"  - {n}: samples={t.get('num_samples')}")
            return "\n".join(lines)

        # ---- rllib ----
        if op in ("rllib_add", "rllib create"):
            if not algorithm or not env:
                return _err("algorithm and env required")
            rl = s.setdefault("rllib", {})
            rl[algorithm + "@" + env] = {"algorithm": algorithm, "env": env,
                                          "num_workers": _num(num_workers)}
            _save(s)
            _audit(f"rllib_add {algorithm}")
            return (f"RLlib '{algorithm}' on '{env}' add kiya "
                    f"(workers={_num(num_workers)})")

        if op in ("rllib", "rllib_list"):
            rl = s.get("rllib", {})
            if not rl:
                return "RLLIB: (none)"
            lines = ["RLLIB:"]
            for n, r in rl.items():
                lines.append(f"  - {r.get('algorithm')} on {r.get('env')}")
            return "\n".join(lines)

        # ---- data ----
        if op in ("data_add", "data create"):
            if not dataset:
                return _err("dataset required")
            data = s.setdefault("data", {})
            data[dataset] = {"dataset": dataset, "path": path, "fmt": fmt}
            _save(s)
            _audit(f"data_add {dataset}")
            return f"Dataset '{dataset}' add kiya ({fmt})"

        if op in ("data", "data_list"):
            data = s.get("data", {})
            if not data:
                return "DATA: (none)"
            lines = ["DATA:"]
            for n, d in data.items():
                lines.append(f"  - {n}: {d.get('path')} ({d.get('fmt')})")
            return "\n".join(lines)

        # ---- stats / report / clean ----
        if op in ("stats", "stat"):
            return (f"tasks: {len(s.get('tasks', {}))}\n"
                    f"actors: {len(s.get('actors', {}))}\n"
                    f"objects: {len(s.get('objects', {}))}\n"
                    f"nodes: {len(s.get('cluster', {}))}")

        if op in ("report",):
            lines = [f"tasks: {len(s.get('tasks', {}))}"]
            for n in s.get("tasks", {}):
                lines.append(f"  - {n}")
            return "\n".join(lines)

        if op in ("clean",):
            if confirm == "yes":
                dropped = len(s.get("tasks", {}))
                s["tasks"] = {}
                _save(s)
                _audit("clean")
                return f"tasks_dropped: {dropped}"
            return "DRY-RUN: no changes (confirm=yes to drop)"

        if op in ("check", "default", ""):
            return f"tasks: {len(s.get('tasks', {}))}"

        return _err(f"unknown op '{op}'")
    except Exception as e:
        return _err(str(e))


def _strip(tok: str) -> str:
    return tok.strip("'").strip('"')


def handle_ray_command(text: str = "", raw: str = "") -> Optional[str]:
    t = (text or raw or "").strip()
    if not t:
        return None
    low = t.lower()
    if not (low == "ray" or low.startswith("ray ")):
        return None
    parts = t.split()
    if len(parts) == 1:
        return "RAY LAYER"
    sub = parts[1].lower() if len(parts) > 1 else ""

    if sub == "tasks":
        return tool_ray(op="tasks")
    if sub == "task":
        if len(parts) >= 3 and parts[2].lower() in ("add", "create"):
            name = _strip(parts[3]) if len(parts) > 3 else ""
            func = _strip(parts[4]) if len(parts) > 4 else ""
            cpus = _strip(parts[5]) if len(parts) > 5 else 1
            gpus = _strip(parts[6]) if len(parts) > 6 else 0
            mem = _strip(parts[7]) if len(parts) > 7 else 0
            return tool_ray(op="task_add", name=name, func=func, num_cpus=cpus,
                           num_gpus=gpus, memory=mem)
        if len(parts) >= 3 and parts[2].lower() in ("show", "get"):
            return tool_ray(op="task_show", name=_strip(parts[3]) if len(parts) > 3 else "")
        if len(parts) >= 3 and parts[2].lower() in ("remove", "delete", "rm"):
            return tool_ray(op="task_remove", name=_strip(parts[3]) if len(parts) > 3 else "")
        return tool_ray(op="tasks")

    if sub == "actors":
        return tool_ray(op="actors")
    if sub == "actor":
        if len(parts) >= 3 and parts[2].lower() in ("add", "create"):
            name = _strip(parts[3]) if len(parts) > 3 else ""
            cls = _strip(parts[4]) if len(parts) > 4 else ""
            cpus = _strip(parts[5]) if len(parts) > 5 else 1
            gpus = _strip(parts[6]) if len(parts) > 6 else 0
            return tool_ray(op="actor_add", name=name, class_name=cls,
                           num_cpus=cpus, num_gpus=gpus)
        if len(parts) >= 3 and parts[2].lower() in ("show", "get"):
            return tool_ray(op="actor_show", name=_strip(parts[3]) if len(parts) > 3 else "")
        if len(parts) >= 3 and parts[2].lower() in ("remove", "delete", "rm"):
            return tool_ray(op="actor_remove", name=_strip(parts[3]) if len(parts) > 3 else "")
        return tool_ray(op="actors")

    if sub == "object":
        if len(parts) >= 3 and parts[2].lower() in ("put", "add"):
            oid = _strip(parts[3]) if len(parts) > 3 else ""
            size = _strip(parts[4]) if len(parts) > 4 else 0
            ttl = _strip(parts[5]) if len(parts) > 5 else 0
            return tool_ray(op="object_put", object_id=oid, size_mb=size, ttl=ttl)
        if len(parts) >= 3 and parts[2].lower() in ("get", "show"):
            return tool_ray(op="object_get", object_id=_strip(parts[3]) if len(parts) > 3 else "")
        if len(parts) >= 3 and parts[2].lower() in ("remove", "delete", "rm"):
            return tool_ray(op="object_remove", object_id=_strip(parts[3]) if len(parts) > 3 else "")
        return tool_ray(op="objects")

    if sub == "cluster":
        if len(parts) >= 3 and parts[2].lower() in ("add", "join"):
            nid = _strip(parts[3]) if len(parts) > 3 else ""
            cpus = _strip(parts[4]) if len(parts) > 4 else 0
            gpus = _strip(parts[5]) if len(parts) > 5 else 0
            mem = _strip(parts[6]) if len(parts) > 6 else 0
            return tool_ray(op="cluster_add", node_id=nid, cpus=cpus,
                           gpus=gpus, memory=mem)
        if len(parts) >= 3 and parts[2].lower() in ("remove", "leave", "delete"):
            return tool_ray(op="cluster_remove",
                           node_id=_strip(parts[3]) if len(parts) > 3 else "")
        return tool_ray(op="cluster")

    if sub == "serve":
        if len(parts) >= 3 and parts[2].lower() in ("add", "create"):
            dep = _strip(parts[3]) if len(parts) > 3 else ""
            route = _strip(parts[4]) if len(parts) > 4 else ""
            reps = _strip(parts[5]) if len(parts) > 5 else 1
            return tool_ray(op="serve_add", deployment=dep, route=route,
                           num_replicas=reps)
        return tool_ray(op="serve")

    if sub == "tune":
        if len(parts) >= 3 and parts[2].lower() in ("add", "create"):
            exp = _strip(parts[3]) if len(parts) > 3 else ""
            space = _strip(parts[4]) if len(parts) > 4 else "{}"
            samples = _strip(parts[5]) if len(parts) > 5 else 10
            return tool_ray(op="tune_add", experiment=exp,
                           search_space=space, num_samples=samples)
        return tool_ray(op="tune")

    if sub == "rllib":
        if len(parts) >= 3 and parts[2].lower() in ("add", "create"):
            alg = _strip(parts[3]) if len(parts) > 3 else ""
            env = _strip(parts[4]) if len(parts) > 4 else ""
            workers = _strip(parts[5]) if len(parts) > 5 else 1
            return tool_ray(op="rllib_add", algorithm=alg, env=env,
                           num_workers=workers)
        return tool_ray(op="rllib")

    if sub == "data":
        if len(parts) >= 3 and parts[2].lower() in ("add", "create"):
            ds = _strip(parts[3]) if len(parts) > 3 else ""
            path = _strip(parts[4]) if len(parts) > 4 else ""
            fmt = _strip(parts[5]) if len(parts) > 5 else ""
            return tool_ray(op="data_add", dataset=ds, path=path, fmt=fmt)
        return tool_ray(op="data")

    if sub == "stats":
        return tool_ray(op="stats")
    if sub == "report":
        return tool_ray(op="report")
    if sub == "clean":
        confirm = "yes" if (len(parts) > 2 and parts[2].lower() in ("yes", "confirm")) else ""
        return tool_ray(op="clean", confirm=confirm)

    return "ray ops: " + ", ".join(
        ["task", "actor", "object", "cluster", "serve", "tune", "rllib", "data",
         "stats", "report", "clean"])


def memory_add(text, namespace="ray"):
    return "ok"


def memory_search(query, namespace="ray", k=3):
    return []


def run_op(op="default"):
    return tool_ray(op=op)


def item_add(text):
    return "ok"


def item_list():
    return []


def handle_ray(text: str = "", raw: str = "") -> Optional[str]:
    """Registry-facing alias: 'ray check' shows layer info."""
    t = (text or raw or "").strip()
    parts = t.split()
    if len(parts) >= 2 and parts[0].lower() == "ray" and parts[1].lower() == "check":
        return handle_ray_command(parts[0])
    return handle_ray_command(t, raw)
