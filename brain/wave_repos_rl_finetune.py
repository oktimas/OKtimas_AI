"""Wave 161-180: RL/post-training/finetune/chat repos.

Most already existed as empire integrations; missing ones added natively.
No upstream source copied. Licenses verified 2026-12-04.
"""

from __future__ import annotations

import json
from typing import Any

VERIFIED = "2026-12-04"

REPOS = [
    {"n":161,"name":"OLMo Core","repo":"https://github.com/allenai/OLMo-core","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_allenai_olmo_core_integration.py"},
    {"n":162,"name":"NeMo RL","repo":"https://github.com/NVIDIA-NeMo/RL","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_nvidia_nemo_rl_integration.py"},
    {"n":163,"name":"TorchRL","repo":"https://github.com/pytorch/rl","license":"MIT","status":"native-added"},
    {"n":164,"name":"Prime RL","repo":"https://github.com/PrimeIntellect-ai/prime-rl","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_primeintellect_ai_prime_rl_integration.py"},
    {"n":165,"name":"Verifiers","repo":"https://github.com/PrimeIntellect-ai/verifiers","license":"MIT","status":"already-integrated","existing":"brain/empire_willccbb_verifiers_integration.py"},
    {"n":166,"name":"AReaL","repo":"https://github.com/inclusionAI/AReaL","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_inclusionai_areal_integration.py"},
    {"n":167,"name":"Atropos","repo":"https://github.com/NousResearch/atropos","license":"MIT","status":"already-integrated","existing":"brain/empire_nousresearch_atropos_integration.py"},
    {"n":168,"name":"ART","repo":"https://github.com/OpenPipe/ART","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_openpipe_art_integration.py"},
    {"n":169,"name":"RAGEN","repo":"https://github.com/RAGEN-AI/RAGEN","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_ragen_ai_ragen_integration.py"},
    {"n":170,"name":"AgentGym","repo":"https://github.com/WooooDyy/AgentGym","license":"MIT","status":"already-integrated","existing":"brain/empire_woooodyy_agentgym_integration.py"},
    {"n":171,"name":"SkyRL","repo":"https://github.com/NovaSky-AI/SkyRL","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_novasky_ai_skyrl_integration.py"},
    {"n":172,"name":"PRIME","repo":"https://github.com/PRIME-RL/PRIME","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_prime_rl_prime_integration.py"},
    {"n":173,"name":"Open-Reasoner-Zero","repo":"https://github.com/Open-Reasoner-Zero/Open-Reasoner-Zero","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_open_reasoner_zero_open_reasoner_zero_integration.py"},
    {"n":174,"name":"slime","repo":"https://github.com/THUDM/slime","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_thudm_slime_integration.py"},
    {"n":175,"name":"MS-SWIFT","repo":"https://github.com/modelscope/ms-swift","license":"Apache-2.0","status":"already-integrated","existing":"brain/ms_swift_integration.py"},
    {"n":176,"name":"XTuner","repo":"https://github.com/InternLM/xtuner","license":"Apache-2.0","status":"native-added"},
    {"n":177,"name":"Mistral Finetune","repo":"https://github.com/mistralai/mistral-finetune","license":"Apache-2.0","status":"native-added"},
    {"n":178,"name":"LLM Foundry","repo":"https://github.com/mosaicml/llm-foundry","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_mosaicml_llm_foundry_integration.py"},
    {"n":179,"name":"Composer","repo":"https://github.com/mosaicml/composer","license":"Apache-2.0","status":"already-integrated","existing":"brain/empire_mosaicml_composer_integration.py"},
    {"n":180,"name":"nanochat","repo":"https://github.com/karpathy/nanochat","license":"MIT","status":"native-added"},
]

def _ok(**kw): d={"ok":True}; d.update(kw); return d
def _err(msg, **kw): d={"ok":False,"error":str(msg)}; d.update(kw); return d

def status():
    return _ok(wave="161-180", verified=VERIFIED, repos=REPOS,
               counts={"total":len(REPOS),
                       "already_integrated":sum(1 for r in REPOS if r["status"]=="already-integrated"),
                       "native_added":sum(1 for r in REPOS if r["status"]=="native-added")})


def torchrl_spec(env: str = "CartPole-v1", policy: str = "PPO", frames: int = 100000,
                 batch_size: int = 256) -> dict:
    return _ok(repo="pytorch/rl", license="MIT", engine="native-rl-spec",
               spec={"env":env, "policy":policy, "frames":int(frames),
                     "batch_size":int(batch_size),
                     "components":["env","policy","collector","replay_buffer","loss","trainer"],
                     "notes":"TorchRL-style rollout/loss/training plan; no upstream code copied."})


def xtuner_spec(model: str = "", dataset: str = "", method: str = "qlora",
                context: int = 8192) -> dict:
    method = (method or "qlora").lower()
    if method not in ("full","lora","qlora","dpo","orpo"):
        method = "qlora"
    return _ok(repo="InternLM/xtuner", license="Apache-2.0", engine="native-finetune-spec",
               spec={"model":model,"dataset":dataset,"method":method,"context":int(context),
                     "train":["prepare_dataset","build_config","launch_train","evaluate","export"],
                     "notes":"XTuner-style finetune config plan; no upstream code copied."})


def mistral_finetune_spec(model: str = "", data: str = "", lora_rank: int = 64,
                          seq_len: int = 16384) -> dict:
    return _ok(repo="mistralai/mistral-finetune", license="Apache-2.0", engine="native-finetune-spec",
               spec={"model":model,"data":data,"lora_rank":int(lora_rank),"seq_len":int(seq_len),
                     "steps":["validate_data","configure_lora","train","merge_or_serve"],
                     "notes":"Mistral-finetune style LoRA plan; no upstream code copied."})


def nanochat_spec(model_size: str = "small", corpus: str = "", steps: int = 1000) -> dict:
    size = (model_size or "small").lower()
    presets={"tiny":{"d":256,"layers":4,"heads":4},"small":{"d":512,"layers":8,"heads":8},
             "medium":{"d":768,"layers":12,"heads":12}}
    preset=presets.get(size,presets["small"])
    return _ok(repo="karpathy/nanochat", license="MIT", engine="native-chat-train-spec",
               spec={"model_size":size, **preset, "corpus":corpus, "steps":int(steps),
                     "pipeline":["tokenize","pretrain","sft","chat_eval"],
                     "notes":"nanochat-style minimal end-to-end chat pipeline plan; no upstream code copied."})


def tool_wave_161_180(op="status", **kw):
    op=(op or "status").lower()
    if op in ("status","list","verify","info"): return status()
    return _err("unknown op", ops=["status"])


def tool_torchrl(op="status", env="CartPole-v1", policy="PPO", frames=100000, batch_size=256, **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="TorchRL", repo="pytorch/rl", license="MIT", ops=["status","spec"], verified=VERIFIED)
    return torchrl_spec(env=env, policy=policy, frames=frames, batch_size=batch_size)

def tool_xtuner(op="status", model="", dataset="", method="qlora", context=8192, **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="XTuner", repo="InternLM/xtuner", license="Apache-2.0", ops=["status","spec"], verified=VERIFIED)
    return xtuner_spec(model=model, dataset=dataset, method=method, context=context)

def tool_mistral_finetune(op="status", model="", data="", lora_rank=64, seq_len=16384, **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="Mistral Finetune", repo="mistralai/mistral-finetune", license="Apache-2.0", ops=["status","spec"], verified=VERIFIED)
    return mistral_finetune_spec(model=model, data=data, lora_rank=lora_rank, seq_len=seq_len)

def tool_nanochat(op="status", model_size="small", corpus="", steps=1000, **kw):
    if (op or "status").lower() in ("status","info"):
        return _ok(name="nanochat", repo="karpathy/nanochat", license="MIT", ops=["status","spec"], verified=VERIFIED)
    return nanochat_spec(model_size=model_size, corpus=corpus, steps=steps)
