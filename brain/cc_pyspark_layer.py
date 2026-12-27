"""cc-pyspark adapter layer v1.0
Source repo: https://github.com/commoncrawl/cc-pyspark (MIT).
No upstream source code copied; OKTIMAS adapter/command builder.
Catalogs Common Crawl PySpark example jobs and builds spark-submit run plans.

Commands: ccpyspark check|jobs|job <name>|plan <name> [input] [output]|audit [n]
"""
from __future__ import annotations
import json, os, shutil
from pathlib import Path
from typing import Any, Dict, List

VERSION="1.0.0-oktimas-adapter"
SOURCE="https://github.com/commoncrawl/cc-pyspark"
LICENSE="MIT"
_DATA=Path(__file__).resolve().parent/"data"
_AUDIT=_DATA/"cc_pyspark_audit.jsonl"
_USAGE="ccpyspark: check | jobs | job <name> | plan <name> [input] [output] | audit [n]"

JOBS = {
    "server_count": {"script":"server_count.py","desc":"Count web server names from WARC/WAT response headers","input":"warc/wat paths file","output":"Spark table/output dir"},
    "server_ip_address": {"script":"server_ip_address.py","desc":"List host names and IP addresses","input":"wat/warc paths file","output":"output"},
    "html_tag_count": {"script":"html_tag_count.py","desc":"Count HTML tags in WARC response records","input":"warc paths file","output":"output"},
    "word_count": {"script":"word_count.py","desc":"Word/term frequency from WET extracted text","input":"wet paths file","output":"output"},
    "wat_extract_links": {"script":"wat_extract_links.py","desc":"Extract links from WAT files","input":"wat paths file","output":"output"},
    "hostlinks_to_graph": {"script":"hostlinks_to_graph.py","desc":"Build host-level web graph from extracted links","input":"links output","output":"graph output"},
    "cc_index_export": {"script":"cc_index_export.py","desc":"Run SQL query on CC columnar index and export table","input":"cc-index table path","output":"export output"},
    "cc_index_word_count": {"script":"cc_index_word_count.py","desc":"Select WARC records by SQL query then count words","input":"cc-index table path","output":"output"},
    "wet_extractor": {"script":"wet_extractor.py","desc":"Extract text using FastWARC/Resiliparse","input":"warc paths file","output":"wet/text output"},
}

def audit_path(): return Path(os.environ.get("OKTIMAS_CCPYSPARK_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("ccpyspark",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass

def list_jobs()->Dict[str,Any]:
    return {"ok":True,"count":len(JOBS),"jobs":[{"name":k, **v} for k,v in JOBS.items()]}

def job_info(name:str)->Dict[str,Any]:
    k=(name or "").strip().lower()
    if k not in JOBS: return {"ok":False,"error":f"unknown job: {name}","known":sorted(JOBS.keys())}
    return {"ok":True,"name":k, **JOBS[k]}

def build_plan(name:str, input_path:str="./input/test_warc.txt", output:str="output", repo_dir:str="")->Dict[str,Any]:
    info=job_info(name)
    if not info.get("ok"): return info
    repo=(repo_dir or os.environ.get("OKTIMAS_CC_PYSPARK_DIR") or "<cc-pyspark-clone>").strip()
    script=os.path.join(repo, info["script"])
    cmd=["spark-submit", script, "--num_output_partitions","1","--log_level","WARN", input_path, output]
    plan={
        "ok":True,"name":info["name"],"script":info["script"],"repo_dir":repo,
        "command":" ".join(cmd),"argv":cmd,
        "notes":[
            "Spark + Java required. pip install pyspark==3.5.10 for local mode.",
            "No upstream code copied; command points to user's local cc-pyspark clone.",
            "Set OKTIMAS_CC_PYSPARK_DIR to local clone path."
        ]
    }
    _audit("plan",{"job":name})
    return plan

def check_view():
    spark=shutil.which("spark-submit") or shutil.which("spark-submit.cmd")
    py=shutil.which("python")
    return (f"CC-PYSPARK LAYER v{VERSION} — {SOURCE} ({LICENSE}) | jobs={len(JOBS)} "
            f"| spark_submit={'yes' if spark else 'no'} python={'yes' if py else 'no'} "
            f"| repo_dir={os.environ.get('OKTIMAS_CC_PYSPARK_DIR','(not set)')}")

def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "ccpyspark audit khali hai."
    return "ccpyspark audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)

def handle_ccpyspark_command(text:str, raw:str=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=4)
    if not parts or parts[0].lower() not in ("ccpyspark","ccspark"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"
    a=parts[2] if len(parts)>2 else ""
    b=parts[3] if len(parts)>3 else ""
    c=parts[4] if len(parts)>4 else ""
    if sub=="check": return check_view()
    if sub=="audit":
        try:n=int(a or "20")
        except Exception:n=20
        return audit_view(n)
    if sub=="jobs":
        r=list_jobs(); return "CC-PYSPARK JOBS:\n"+"\n".join(f"  - {j['name']}: {j['desc']} ({j['script']})" for j in r["jobs"])
    if sub=="job":
        r=job_info(a); 
        if not r.get("ok"): return f"❌ {r.get('error')}"
        return f"CC-PYSPARK JOB {r['name']}\nscript: {r['script']}\ninput: {r['input']}\noutput: {r['output']}\n{r['desc']}"
    if sub=="plan":
        r=build_plan(a, b or "./input/test_warc.txt", c or "output")
        if not r.get("ok"): return f"❌ {r.get('error')}"
        return "CC-PYSPARK PLAN\n"+json.dumps(r, indent=2, ensure_ascii=False)
    return f"❌ {_USAGE}"

def tool_ccpyspark(op="check", name="", input_path="./input/test_warc.txt", output="output", repo_dir=""):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="jobs": return json.dumps(list_jobs(), ensure_ascii=False)
        if op=="job": return json.dumps(job_info(name), ensure_ascii=False)
        if op=="plan": return json.dumps(build_plan(name,input_path,output,repo_dir), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ ccpyspark error: {e}"

__all__=["VERSION","SOURCE","LICENSE","JOBS","list_jobs","job_info","build_plan","check_view","handle_ccpyspark_command","tool_ccpyspark"]
