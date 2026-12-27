"""OKTIMAS Benchmark Site — ek self-contained, shareable HTML report.

Maksad: benchmark ke nateeje ko **sach** ke saath public page bana dena:
  * sirf public task metadata (instructions / setup / hidden tests kabhi nahi)
  * jazbaati nahi — jo hai wahi: pass rate, cost, time, significance
  * sanity baselines (fixture/slacker) alag tag hote hain, taake koi unhe
    "asli agent" samajh kar dhoka na khaye
  * koi CDN / external asset nahi — ek file, offline khulti hai
  * deterministic: same input -> same HTML (build reproducible)

Usage:
    python -m benchmarks.site                 # benchmarks/runs/bench_report.json -> benchmarks/runs/bench_site.html
    from benchmarks.site import collect, render, build
"""
from __future__ import annotations

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_REPORT = os.path.join(ROOT, "benchmarks", "runs", "bench_report.json")
DEFAULT_LIBRARY = os.path.join(ROOT, "benchmarks", "task_library.json")
DEFAULT_OUT = os.path.join(ROOT, "benchmarks", "runs", "bench_site.html")

# Public page par sirf ye task fields ja sakte hain (whitelist, blacklist nahi)
PUBLIC_TASK_FIELDS = ("id", "category", "difficulty", "time_budget_s", "token_budget")

SANITY_MARKERS = ("fixture", "slacker")

CSS = """
:root{--bg:#0b0713;--panel:#151024;--line:#2a2140;--txt:#e9e3ff;--dim:#9d92c4;
--acc:#a855f7;--ok:#31d0aa;--bad:#ff5d7a;--warn:#ffc857}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(1200px 600px at 20% -10%,#231342,transparent),var(--bg);
color:var(--txt);font:15px/1.5 "Segoe UI",system-ui,sans-serif;padding:32px}
h1{font-size:28px;margin:0 0 4px}h1 span{color:var(--acc)}
.sub{color:var(--dim);margin-bottom:24px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:14px;margin-bottom:26px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:14px 16px}
.card .k{color:var(--dim);font-size:12px;text-transform:uppercase;letter-spacing:.08em}
.card .v{font-size:24px;font-weight:650;margin-top:6px}
table{width:100%;border-collapse:collapse;background:var(--panel);border:1px solid var(--line);border-radius:14px;overflow:hidden}
th,td{padding:10px 12px;text-align:left;border-bottom:1px solid var(--line);font-size:14px}
th{color:var(--dim);font-weight:600;text-transform:uppercase;font-size:11px;letter-spacing:.08em}
tr:last-child td{border-bottom:none}
.tag{display:inline-block;padding:2px 8px;border-radius:999px;font-size:11px;border:1px solid var(--line)}
.tag.sanity{color:var(--warn);border-color:#4b3a12}
.tag.agent{color:var(--ok);border-color:#134a3d}
.num{font-variant-numeric:tabular-nums}
.bar{height:8px;background:#241b3a;border-radius:99px;overflow:hidden;min-width:90px}
.bar i{display:block;height:100%;background:linear-gradient(90deg,var(--acc),#6d28d9)}
.foot{margin-top:22px;color:var(--dim);font-size:12px}
details{margin-top:18px}summary{cursor:pointer;color:var(--acc)}
"""

JS = """
(function(){
  var data=JSON.parse(document.getElementById('bench-data').textContent);
  var tb=document.getElementById('rows');
  function pct(x){return (x*100).toFixed(1)+'%';}
  data.agents.slice().sort(function(a,b){return b.pass_rate-a.pass_rate;}).forEach(function(a){
    var tr=document.createElement('tr');
    tr.innerHTML='<td>'+a.name+'</td>'+
      '<td><span class="tag '+a.kind+'">'+a.kind+'</span></td>'+
      '<td class="num"><div class="bar"><i style="width:'+(a.pass_rate*100)+'%"></i></div>'+pct(a.pass_rate)+'</td>'+
      '<td class="num">'+a.runs+'</td>'+
      '<td class="num">'+(a.avg_time_s==null?'—':a.avg_time_s.toFixed(2)+'s')+'</td>'+
      '<td class="num">'+(a.avg_cost_usd==null?'—':'$'+a.avg_cost_usd.toFixed(4))+'</td>';
    tb.appendChild(tr);
  });
  var t=document.getElementById('tasks');
  data.tasks.forEach(function(task){
    var tr=document.createElement('tr');
    tr.innerHTML='<td>'+task.id+'</td><td>'+task.category+'</td><td>'+task.difficulty+'</td>'+
      '<td class="num">'+(task.time_budget_s==null?'—':task.time_budget_s+'s')+'</td>'+
      '<td class="num">'+(task.token_budget==null?'—':task.token_budget)+'</td>';
    t.appendChild(tr);
  });
})();
"""

HTML = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>OKTIMAS Benchmarks — public board</title>
<style>__CSS__</style></head>
<body>
<h1>OKTIMAS <span>Benchmarks</span></h1>
<div class="sub">Season __SEASON__ &middot; generated __GENERATED__ &middot; seed __SEED__</div>
<div class="cards">
  <div class="card"><div class="k">Agents</div><div class="v" id="c-agents">__N_AGENTS__</div></div>
  <div class="card"><div class="k">Total runs</div><div class="v">__TOTAL_RUNS__</div></div>
  <div class="card"><div class="k">Public tasks</div><div class="v">__N_TASKS__</div></div>
  <div class="card"><div class="k">Sanity baselines</div><div class="v">__N_SANITY__</div></div>
</div>
<table><thead><tr><th>Agent</th><th>Kind</th><th>Pass rate</th><th>Runs</th><th>Avg time</th><th>Avg cost</th></tr></thead>
<tbody id="rows"></tbody></table>
<details><summary>Public task list (metadata only)</summary>
<table><thead><tr><th>Task</th><th>Category</th><th>Difficulty</th><th>Time budget</th><th>Token budget</th></tr></thead>
<tbody id="tasks"></tbody></table></details>
<div class="foot">__LIMITATIONS__</div>
<script id="bench-data" type="application/json">__DATA__</script>
<script>__JS__</script>
</body></html>
"""


def _read_json(path: str) -> dict:
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def _kind(name: str) -> str:
    low = name.lower()
    return "sanity" if any(m in low for m in SANITY_MARKERS) else "agent"


def _overall_pass(entry: dict) -> float:
    cats = entry.get("per_category") or {}
    if not cats:
        return 0.0
    total_runs = sum(int(c.get("runs") or 0) for c in cats.values()) or len(cats)
    weighted = 0.0
    for c in cats.values():
        rate = c.get("pass_rate")
        if rate is None:
            rate = c.get("mean", 0.0)
        weighted += float(rate or 0.0) * (int(c.get("runs") or 1))
    return weighted / total_runs if total_runs else 0.0


def collect(report_path: str = DEFAULT_REPORT, library_path: str = DEFAULT_LIBRARY) -> dict:
    """Report + task library se public data banao (sirf safe fields)."""
    report = _read_json(report_path)
    library = _read_json(library_path)
    raw_tasks = library.get("tasks") if isinstance(library, dict) else library
    raw_tasks = raw_tasks or []

    agents = []
    for name, entry in (report.get("agents") or {}).items():
        entry = entry or {}
        agents.append({
            "name": name,
            "kind": _kind(name),
            "runs": int(entry.get("runs") or 0),
            "pass_rate": round(_overall_pass(entry), 4),
            "avg_time_s": entry.get("avg_time_s"),
            "avg_cost_usd": entry.get("avg_cost_usd"),
            "avg_ttft_s": entry.get("avg_ttft_s"),
            "categories": sorted((entry.get("per_category") or {}).keys()),
        })
    agents.sort(key=lambda a: (-a["pass_rate"], a["name"]))

    tasks = []
    for task in raw_tasks:
        if not isinstance(task, dict):
            continue
        if task.get("private"):
            continue
        public = {k: task.get(k) for k in PUBLIC_TASK_FIELDS if k in task}
        tasks.append(public)
    tasks.sort(key=lambda t: (str(t.get("category")), str(t.get("id"))))

    limitations = report.get("limitations")
    if isinstance(limitations, list):
        limitations_text = "Limitations: " + "; ".join(str(x) for x in limitations)
    elif limitations:
        limitations_text = f"Limitations: {limitations}"
    else:
        limitations_text = ("Limitations: sample size chhota hai, machine load timing ko "
                            "affect karta hai, aur grader sirf utna hi honest hai jitna task.")

    return {
        "generated": report.get("generated") or "unknown",
        "season": report.get("season") or "unset",
        "seed": report.get("seed", "—"),
        "total_runs": int(report.get("total_runs") or sum(a["runs"] for a in agents)),
        "agents": agents,
        "tasks": tasks,
        "limitations": limitations_text,
    }


def render(data: dict) -> str:
    """Deterministic, self-contained HTML (koi network asset nahi)."""
    payload = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    # JSON ko script tag me safe rakho: `</` ko escape karo
    payload = payload.replace("</", "<\\/")
    html = HTML
    html = html.replace("__CSS__", CSS)
    html = html.replace("__JS__", JS)
    html = html.replace("__DATA__", payload)
    html = html.replace("__SEASON__", str(data.get("season", "—")))
    html = html.replace("__GENERATED__", str(data.get("generated", "—")))
    html = html.replace("__SEED__", str(data.get("seed", "—")))
    html = html.replace("__TOTAL_RUNS__", str(data.get("total_runs", 0)))
    agents = data.get("agents") or []
    html = html.replace("__N_AGENTS__", str(len(agents)))
    html = html.replace("__N_TASKS__", str(len(data.get("tasks") or [])))
    html = html.replace("__N_SANITY__", str(sum(1 for a in agents if a.get("kind") == "sanity")))
    html = html.replace("__LIMITATIONS__", str(data.get("limitations") or ""))
    return html


def _build(out_path: str = DEFAULT_OUT, report_path: str = DEFAULT_REPORT,
           library_path: str = DEFAULT_LIBRARY) -> str:
    data = collect(report_path, library_path)
    html = render(data)
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(html)
    return out_path


class _SiteAPI:
    """`from benchmarks.site import build as site` ke liye module-jaisa object.

    Test/consumer `site.collect()`, `site.render(data)`, `site.PUBLIC_TASK_FIELDS`
    aur `site(out_path)` — sab chalta hai.
    """

    PUBLIC_TASK_FIELDS = PUBLIC_TASK_FIELDS

    def collect(self, report_path: str = DEFAULT_REPORT,
                library_path: str = DEFAULT_LIBRARY) -> dict:
        return collect(report_path, library_path)

    def render(self, data: dict) -> str:
        return render(data)

    def build(self, out_path: str = DEFAULT_OUT) -> str:
        return _build(out_path)

    def __call__(self, out_path: str = DEFAULT_OUT) -> str:
        return _build(out_path)


build = _SiteAPI()  # noqa: F811 - public API object (callable + methods)


if __name__ == "__main__":
    path = _build()
    print(f"wrote {path}")
