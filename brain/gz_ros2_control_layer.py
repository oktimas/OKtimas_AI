"""gz_ros2_control adapter layer v1.0
Source repo: https://github.com/ros-controls/gz_ros2_control (Apache-2.0).
No upstream source code copied; OKTIMAS adapter/helper.
ROS 2 control + Gazebo (gz) integration package.

Commands: gzros2control check|info|template|plan|audit [n]
"""
from __future__ import annotations
import json, os, shutil
from pathlib import Path
VERSION="1.0.0-oktimas-adapter"; SOURCE="https://github.com/ros-controls/gz_ros2_control"; LICENSE="Apache-2.0"
_DATA=Path(__file__).resolve().parent/"data"; _AUDIT=_DATA/"gz_ros2_control_audit.jsonl"
_USAGE="gzros2control: check | info | template | plan | audit [n]"
def audit_path(): return Path(os.environ.get("OKTIMAS_GZROS2CONTROL_AUDIT") or _AUDIT)
def _audit(op,args,detail=""):
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(),"hassan").record("gzros2control",{"op":op,**args},decision="allow",status="ok",risk="low",detail=detail,mode="offline")
    except Exception: pass
def info(): return {"ok":True,"name":"gz_ros2_control","source":SOURCE,"license":LICENSE,"summary":"ros2_control integration for Gazebo Sim (gz). Bridges controllers and simulated hardware.","install":"sudo apt install ros-<distro>-gz-ros2-control (or build from source)"}
def template():
    yaml="""controller_manager:
  ros__parameters:
    update_rate: 100
    joint_state_broadcaster:
      type: joint_state_broadcaster/JointStateBroadcaster
"""
    urdf_snippet="""<ros2_control name="GazeboSimSystem" type="system">
  <hardware>
    <plugin>gz_ros2_control/GazeboSimSystem</plugin>
  </hardware>
</ros2_control>"""
    _audit("template",{}); return {"ok":True,"controllers_yaml":yaml,"urdf_snippet":urdf_snippet}
def plan(): return {"ok":True,"steps":["install ros2_control + gz_ros2_control","add ros2_control hardware plugin in URDF","add controller_manager params yaml","launch Gazebo + spawn robot + load controllers"],"note":"ROS2/Gazebo runtime required; adapter gives plan/templates only."}
def check_view():
    ros2=shutil.which("ros2"); gz=shutil.which("gz") or shutil.which("ign")
    return f"GZ_ROS2_CONTROL LAYER v{VERSION} — {SOURCE} ({LICENSE}) | ros2={'yes' if ros2 else 'no'} gz={'yes' if gz else 'no'}"
def audit_view(n=20):
    try:
        from brain.super_guard import AuditLog; rows=AuditLog(audit_path(),"hassan").tail(n)
    except Exception as e: return f"❌ audit error: {e}"
    if not rows: return "gzros2control audit khali hai."
    return "gzros2control audit:\n"+"\n".join(f"  {r.get('ts_utc','')} {r.get('arguments',{}).get('op','')} {r.get('status','')}" for r in rows)
def handle_gzros2control_command(text, raw=""):
    t=str(text or "").strip(); parts=t.split(maxsplit=2)
    if not parts or parts[0].lower() not in ("gzros2control","gz_ros2_control"): return None
    sub=parts[1].lower() if len(parts)>1 else "check"; rest=parts[2] if len(parts)>2 else ""
    if sub=="check": return check_view()
    if sub=="info": return json.dumps(info(), indent=2, ensure_ascii=False)
    if sub=="template": r=template(); return "# controllers.yaml\n"+r["controllers_yaml"]+"\n# urdf snippet\n"+r["urdf_snippet"]
    if sub=="plan": return json.dumps(plan(), indent=2, ensure_ascii=False)
    if sub=="audit":
        try:n=int(rest.split()[0])
        except Exception:n=20
        return audit_view(n)
    return f"❌ {_USAGE}"
def tool_gzros2control(op="check"):
    try:
        op=(op or "check").lower()
        if op=="check": return check_view()
        if op=="info": return json.dumps(info(), ensure_ascii=False)
        if op=="template": return json.dumps(template(), ensure_ascii=False)
        if op=="plan": return json.dumps(plan(), ensure_ascii=False)
        if op=="audit": return audit_view(20)
        return f"❌ {_USAGE}"
    except Exception as e: return f"❌ gzros2control error: {e}"
