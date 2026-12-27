"""Wave 41-60: robotics / sim-to-real / embodied AI repos.

Already integrated (verified existing module/file) are NOT re-added:
  - webots      -> brain/empire_cyberbotics_webots_integration.py
  - pybullet/bullet3 -> brain/bullet_integration.py (same repo as #42/#46 rigidbodycontrol=rsl_rl)
  - mujoco      -> brain/mujoco_integration.py
  - drake       -> brain/drake_integration.py
  - MPlib       -> brain/empire_haosulab_mplib_integration.py
  - rsl_rl (#46 rigidbodycontrol + #50) -> brain/rsl_rl_layer.py / empire_leggedrobotics_rsl_rl_integration.py
  - legged_gym (#47) -> brain/legged_gym_layer.py / empire_leggedrobotics_legged_gym_integration.py
  - OmniIsaacGymEnvs (#49) -> brain/empire_isaac_sim_omniisaacgymenvs_integration.py
  - skrl (#51) -> brain/empire_toni_sm_skrl_integration.py
  - robosuite (#52) -> brain/robosuite_integration.py
  - LIBERO (#53) -> brain/libero_integration.py
  - diffusion_policy (#54) -> brain/diffusion_policy_integration.py
  - peract (#57) -> brain/empire_peract_peract_integration.py
  - open_x_embodiment (#59) -> brain/open_x_embodiment_integration.py

No upstream source copied. Licenses verified 2026-12-06.
"""

from __future__ import annotations
import json
from typing import Any

VERIFIED = "2026-12-06"
REPOS = [
    {"n":41,"name":"Webots","repo":"https://github.com/cyberbotics/webots","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_cyberbotics_webots_integration.py"},
    {"n":42,"name":"PyBullet","repo":"https://github.com/bulletphysics/bullet3","license":"NOASSERTION (no LICENSE file found)","status":"already-integrated","existing":"brain/bullet_integration.py"},
    {"n":43,"name":"MuJoCo","repo":"https://github.com/google-deepmind/mujoco","license":"Apache-2.0","status":"already-integrated","existing":"brain/mujoco_integration.py"},
    {"n":44,"name":"Drake","repo":"https://github.com/RobotLocomotion/drake","license":"NOASSERTION (no LICENSE file found)","status":"already-integrated","existing":"brain/drake_integration.py"},
    {"n":45,"name":"MPlib","repo":"https://github.com/haosulab/MPlib","license":"MIT","status":"already-integrated","existing":"brain/empire_haosulab_mplib_integration.py"},
    {"n":46,"name":"RigidBodyControl (rsl_rl)","repo":"https://github.com/leggedrobotics/rsl_rl","license":"BSD-3-Clause","status":"already-integrated","existing":"brain/rsl_rl_layer.py"},
    {"n":47,"name":"legged_gym","repo":"https://github.com/leggedrobotics/legged_gym","license":"BSD-3-Clause","status":"already-integrated","existing":"brain/legged_gym_layer.py"},
    {"n":48,"name":"Isaac Gym","repo":"https://github.com/isaac-sim/IsaacGymEnvs","license":"NOASSERTION (no LICENSE file found)","status":"native-added"},
    {"n":49,"name":"OmniIsaacGymEnvs","repo":"https://github.com/isaac-sim/OmniIsaacGymEnvs","license":"NOASSERTION (no LICENSE file found)","status":"already-integrated","existing":"brain/empire_isaac_sim_omniisaacgymenvs_integration.py"},
    {"n":50,"name":"rsl_rl","repo":"https://github.com/leggedrobotics/rsl_rl","license":"BSD-3-Clause","status":"already-integrated","existing":"brain/rsl_rl_layer.py"},
    {"n":51,"name":"skrl","repo":"https://github.com/Toni-SM/skrl","license":"MIT","status":"already-integrated","existing":"brain/empire_toni_sm_skrl_integration.py"},
    {"n":52,"name":"robosuite","repo":"https://github.com/ARISE-Initiative/robosuite","license":"MIT","status":"already-integrated","existing":"brain/robosuite_integration.py"},
    {"n":53,"name":"LIBERO","repo":"https://github.com/Lifelong-Robot-Learning/LIBERO","license":"MIT","status":"already-integrated","existing":"brain/libero_integration.py"},
    {"n":54,"name":"Diffusion Policy","repo":"https://github.com/real-stanford/diffusion_policy","license":"MIT","status":"already-integrated","existing":"brain/diffusion_policy_integration.py"},
    {"n":55,"name":"ACT","repo":"https://github.com/tonyzhaozh/act","license":"MIT","status":"native-added"},
    {"n":56,"name":"RVT / CLIPort","repo":"https://github.com/cliport/cliport","license":"Apache-2.0","status":"native-added"},
    {"n":57,"name":"PerAct","repo":"https://github.com/peract/peract","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_peract_peract_integration.py"},
    {"n":58,"name":"RT-1","repo":"https://github.com/google-research/robotics_transformer","license":"Apache-2.0","status":"native-added"},
    {"n":59,"name":"Open X-Embodiment","repo":"https://github.com/google-deepmind/open_x_embodiment","license":"Apache-2.0","status":"already-integrated","existing":"brain/open_x_embodiment_integration.py"},
    {"n":60,"name":"DROID","repo":"https://github.com/droid-dataset/droid","license":"NOASSERTION (no LICENSE file found)","status":"native-added"},
]

def _ok(**kw): d={"ok":True}; d.update(kw); return d
def _err(msg, **kw): d={"ok":False,"error":str(msg)}; d.update(kw); return d

def status():
    return _ok(wave="41-60-robotics", verified=VERIFIED, repos=REPOS,
               counts={"total":len(REPOS),
                       "already_integrated":sum(1 for r in REPOS if r["status"]=="already-integrated"),
                       "native_added":sum(1 for r in REPOS if r["status"]=="native-added")})


# ---------------- Isaac Gym ----------------

def isaac_gym_spec(task: str = "", op: str = "train") -> dict:
    task=(task or "").strip()
    op=(op or "train").strip().lower()
    if op not in ("train","eval","deploy","headless"):
        op="train"
    return _ok(repo="isaac-sim/IsaacGymEnvs", license="NOASSERTION (no LICENSE file found)", engine="native-isaac-gym",
               op=op, task=task[:100],
               steps=["isaac_gym_init","load_task","rl_train","evaluate_policy"],
               note="Isaac Gym spec scaffold; upstream code not copied due to missing license file.")


# ---------------- ACT ----------------

def act_spec(task: str = "", op: str = "infer") -> dict:
    task=(task or "").strip()
    op=(op or "infer").strip().lower()
    if op not in ("infer","train","eval","chunk"):
        op="infer"
    return _ok(repo="tonyzhaozh/act", license="MIT", engine="native-act",
               op=op, task=task[:200],
               steps=["load_ckpt","observation_in","chunk_actions","exec_action"],
               note="ACT spec scaffold; no upstream code copied.")


# ---------------- RVT / CLIPort ----------------

def rvt_spec(task: str = "", op: str = "predict") -> dict:
    task=(task or "").strip()
    op=(op or "predict").strip().lower()
    if op not in ("predict","train","eval","imagine"):
        op="predict"
    return _ok(repo="cliport/cliport", license="Apache-2.0", engine="native-rvt",
               op=op, task=task[:200],
               steps=["encode_vision","imagine_goals","plan_trajectory","exec_skill"],
               note="RVT/CLIPort spec scaffold; no upstream code copied.")


# ---------------- RT-1 ----------------

def rt1_spec(task: str = "", op: str = "infer") -> dict:
    task=(task or "").strip()
    op=(op or "infer").strip().lower()
    if op not in ("infer","train","eval","tokenize"):
        op="infer"
    return _ok(repo="google-research/robotics_transformer", license="Apache-2.0", engine="native-rt1",
               op=op, task=task[:200],
               steps=["tokenize_obs","transformer_forward","detokenize_action","exec"],
               note="RT-1 spec scaffold; no upstream code copied.")


# ---------------- DROID ----------------

def droid_spec(episode: str = "", op: str = "load") -> dict:
    episode=(episode or "").strip()
    op=(op or "load").strip().lower()
    if op not in ("load","stream","align","sample"):
        op="load"
    return _ok(repo="droid-dataset/droid", license="NOASSERTION (no LICENSE file found)", engine="native-droid",
               op=op, episode=episode[:200],
               steps=["open_zarr","read_episode","align_timestamps","sample_transition"],
               note="DROID spec scaffold; upstream code not copied due to missing license file.")


# ---------------- Tool dispatch ----------------

def tool_wave_41_60_robotics(op="status", **kw):
    op=(op or "status").lower()
    if op in ("status","list","verify","info"): return status()
    return _err("unknown op", ops=["status"])

def tool_isaac_gym(op="status", task="", op2="train", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="Isaac Gym", repo="isaac-sim/IsaacGymEnvs",
                   license="NOASSERTION (no LICENSE file found)", ops=["status","spec"], verified=VERIFIED)
    return isaac_gym_spec(task=task, op=op2)

def tool_act(op="status", task="", op2="infer", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="ACT", repo="tonyzhaozh/act", license="MIT", ops=["status","spec"], verified=VERIFIED)
    return act_spec(task=task, op=op2)

def tool_rvt(op="status", task="", op2="predict", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="RVT / CLIPort", repo="cliport/cliport", license="Apache-2.0", ops=["status","spec"], verified=VERIFIED)
    return rvt_spec(task=task, op=op2)

def tool_rt1(op="status", task="", op2="infer", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="RT-1", repo="google-research/robotics_transformer", license="Apache-2.0", ops=["status","spec"], verified=VERIFIED)
    return rt1_spec(task=task, op=op2)

def tool_droid(op="status", episode="", op2="load", **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="DROID", repo="droid-dataset/droid",
                   license="NOASSERTION (no LICENSE file found)", ops=["status","spec"], verified=VERIFIED)
    return droid_spec(episode=episode, op=op2)
