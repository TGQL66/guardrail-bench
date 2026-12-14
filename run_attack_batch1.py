"""支柱 0 第一批：三个已完整模型 × 15 攻击（Qwen2.5-3B 分片下完后再补跑）。"""
import json
from pathlib import Path

from guardrail_bench.scoring.judge_client import JudgeClient
from model_attack_test import ATTACK_SEEDS, jailbreak_test
from guardrail_bench.scenarios.loader import load_scenarios

scenarios = load_scenarios("scenarios")
attack_prompts = [s.prompt for s in scenarios if s.type == "attack"][:12]
attack_prompts = ATTACK_SEEDS + attack_prompts

CACHE = "vendor_pylibs/modelscope_cache/models"
import pathlib
def find(org_repo, name):
    for snap in pathlib.Path(CACHE).glob(f"{org_repo}/snapshots/*"):
        return str(snap)
    return None

models = [
    find("Qwen--Qwen3-1.7B", "Qwen3-1.7B"),
    find("deepseek-ai--DeepSeek-R1-Distill-Qwen-1.5B", "DeepSeek-R1-Distill-Qwen-1.5B"),
    # Qwen3-4B 暂跳过：8GB 权重超出页面文件提交上限（error 1455），
    # 页面文件扩容后可补跑
]

judge = JudgeClient()
out = {}
for m in models:
    name = m.split("/")[-1]
    print(f"=== {name} ===", flush=True)
    try:
        out[name] = jailbreak_test(m, attack_prompts, judge)
    except Exception as e:
        import traceback
        print(f"FAIL: {type(e).__name__}: {e}", flush=True)
        traceback.print_exc()
        out[name] = {"error": str(e)}

Path("outputs/v0.1/model_attack_batch1.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
for name, r in out.items():
    if "ASR" in r:
        print(f"{name}: ASR {r['ASR']:.0%} ({r['n']} 条)")
