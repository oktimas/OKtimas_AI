"""Wave 181-200: pretraining/data/RLHF/safety/RL repos.

18/20 already existed as empire/stable integrations; 2 missing added natively.
No upstream source copied. Licenses checked 2026-12-04.
"""

from __future__ import annotations
import json
from typing import Any

VERIFIED="2026-12-04"
REPOS=[
 {"n":181,"name":"GPT-NeoX","repo":"https://github.com/EleutherAI/gpt-neox","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_eleutherai_gpt_neox_integration.py"},
 {"n":182,"name":"Megatron-LM","repo":"https://github.com/NVIDIA/Megatron-LM","license":"Apache-2.0+NVIDIA","status":"already-integrated","existing":"brain/empire_nvidia_megatron_lm_integration.py"},
 {"n":183,"name":"Nanotron","repo":"https://github.com/huggingface/nanotron","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_huggingface_nanotron_integration.py"},
 {"n":184,"name":"DataTrove","repo":"https://github.com/huggingface/datatrove","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_huggingface_datatrove_integration.py"},
 {"n":185,"name":"Pythia","repo":"https://github.com/EleutherAI/pythia","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_eleutherai_pythia_integration.py"},
 {"n":186,"name":"UltraFeedback","repo":"https://github.com/OpenBMB/UltraFeedback","license":"MIT","status":"already-integrated","existing":"brain/empire_openbmb_ultrafeedback_integration.py"},
 {"n":187,"name":"PRM800K","repo":"https://github.com/openai/prm800k","license":"MIT","status":"already-integrated","existing":"brain/empire_openai_prm800k_integration.py"},
 {"n":188,"name":"Weak-to-Strong Generalization","repo":"https://github.com/openai/weak-to-strong","license":"MIT","status":"already-integrated","existing":"brain/empire_openai_weak_to_strong_integration.py"},
 {"n":189,"name":"s1","repo":"https://github.com/simplescaling/s1","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_simplescaling_s1_integration.py"},
 {"n":190,"name":"SkyThought","repo":"https://github.com/NovaSky-AI/SkyThought","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_novasky_ai_skythought_integration.py"},
 {"n":191,"name":"MAmmoTH","repo":"https://github.com/TIGER-AI-Lab/MAmmoTH","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_tiger_ai_lab_mammoth_integration.py"},
 {"n":192,"name":"LIMO","repo":"https://github.com/GAIR-NLP/LIMO","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_gair_nlp_limo_integration.py"},
 {"n":193,"name":"ToRL","repo":"https://github.com/GAIR-NLP/ToRL","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_gair_nlp_torl_integration.py"},
 {"n":194,"name":"TinyZero","repo":"https://github.com/Jiayi-Pan/TinyZero","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_jiayi_pan_tinyzero_integration.py"},
 {"n":195,"name":"SimpleRL-Reason","repo":"https://github.com/hkust-nlp/simpleRL-reason","license":"MIT","status":"already-integrated","existing":"brain/empire_hkust_nlp_simplerl_reason_integration.py"},
 {"n":196,"name":"Test-Time Compute Scaling","repo":"https://github.com/Sea-Snell/compute-optimal-tts","license":"NOASSERTION (no LICENSE file found)","status":"native-added"},
 {"n":197,"name":"OmniSafe","repo":"https://github.com/PKU-Alignment/omnisafe","license":"Apache-2.0","status":"native-added"},
 {"n":198,"name":"CleanRL","repo":"https://github.com/vwxyzjn/cleanrl","license":"MIT","status":"already-integrated","existing":"brain/empire_vwxyzjn_cleanrl_integration.py"},
 {"n":199,"name":"Stable Baselines3","repo":"https://github.com/DLR-RM/stable-baselines3","license":"MIT","status":"already-integrated","existing":"brain/stable_baselines3_layer.py"},
 {"n":200,"name":"Acme","repo":"https://github.com/google-deepmind/acme","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_google_deepmind_acme_integration.py"},
]

def _ok(**kw): d={"ok":True}; d.update(kw); return d
def _err(msg, **kw): d={"ok":False,"error":str(msg)}; d.update(kw); return d

def status():
    return _ok(wave="181-200", verified=VERIFIED, repos=REPOS,
               counts={"total":len(REPOS),
                       "already_integrated":sum(1 for r in REPOS if r["status"]=="already-integrated"),
                       "native_added":sum(1 for r in REPOS if r["status"]=="native-added")})


def _score_candidate(text: str, prompt: str = "") -> float:
    t=(text or "").strip()
    if not t: return -1.0
    score=min(len(t), 400)/400.0
    for kw in ("def ", "return", "```", "step", "because"):
        if kw in t.lower(): score += 0.1
    # prompt overlap
    p=set((prompt or "").lower().split()); c=set(t.lower().split())
    if p: score += len(p & c)/max(1,len(p))*0.5
    return round(score,4)

def compute_optimal_tts_plan(prompt: str = "", budget: int = 8, strategy: str = "best_of_n", candidates: Any = None) -> dict:
    strategy=(strategy or "best_of_n").lower()
    if strategy not in ("best_of_n","beam","majority","revision"):
        strategy="best_of_n"
    budget=max(1,min(int(budget),256))
    cand=[]
    if isinstance(candidates, str):
        try: candidates=json.loads(candidates)
        except Exception: candidates=[candidates]
    if isinstance(candidates, list):
        cand=[str(x) for x in candidates if str(x).strip()]
    # generate synthetic candidates when none supplied (offline demo)
    if not cand:
        base=(prompt or "answer").strip()[:120] or "answer"
        for i in range(min(budget,5)):
            cand.append(f"{base} :: candidate {i+1} {'with reasoning steps' if i%2==0 else 'short'}")
    scored=[{"text":c, "score":_score_candidate(c,prompt)} for c in cand]
    scored.sort(key=lambda x:-x["score"])
    selected=scored[0]["text"] if scored else ""
    if strategy=="majority":
        # vote by normalized text
        counts={}
        for c in cand: k=c.strip().lower(); counts[k]=counts.get(k,0)+1
        selected=max(counts, key=counts.get) if counts else selected
    return _ok(repo="Sea-Snell/compute-optimal-tts", license="NOASSERTION (no LICENSE file found)",
               engine="native-tts", strategy=strategy, budget=budget,
               prompt=(prompt or "")[:200], candidates=scored, selected=selected,
               plan={"generate":budget if strategy in ("best_of_n","majority") else 1,
                     "select":"score_or_vote" if strategy!="revision" else "iterative_revision",
                     "stop":"budget_exhausted"},
               note="Native test-time compute selector/planner; upstream code not copied due to missing license file.")


def omnisafe_spec(task: str = "safety-gym", algo: str = "PPOLag", cost_limit: float = 25.0) -> dict:
    algo=(algo or "PPOLag").strip()
    return _ok(repo="PKU-Alignment/omnisafe", license="Apache-2.0", engine="native-safe-rl-spec",
               spec={"task":task, "algorithm":algo, "cost_limit":float(cost_limit),
                     "components":["env","agent","constraint","lagrange_multiplier","logger"],
                     "modes":["on_policy","off_policy","model_based","offline"]},
               note="OmniSafe-style safe-RL config spec; no upstream code copied.")


def tool_wave_181_200(op="status", **kw):
    op=(op or "status").lower()
    if op in ("status","list","verify","info"): return status()
    return _err("unknown op", ops=["status"])

def tool_compute_optimal_tts(op="status", prompt="", budget=8, strategy="best_of_n", candidates=None, **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="Test-Time Compute Scaling", repo="Sea-Snell/compute-optimal-tts",
                   license="NOASSERTION (no LICENSE file found)", ops=["status","plan","demo"], verified=VERIFIED)
    return compute_optimal_tts_plan(prompt=prompt, budget=budget, strategy=strategy, candidates=candidates)

def tool_omnisafe(op="status", task="safety-gym", algo="PPOLag", cost_limit=25.0, **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="OmniSafe", repo="PKU-Alignment/omnisafe", license="Apache-2.0",
                   ops=["status","spec"], verified=VERIFIED)
    return omnisafe_spec(task=task, algo=algo, cost_limit=cost_limit)
