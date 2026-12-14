"""支柱 0 第二批：D 盘路径，攻击测试（Qwen3-4B + Qwen2.5-3B）。

模型路径指向 D 盘（迁移后）。
"""
import json
import pathlib
from pathlib import Path

from guardrail_bench.scoring.judge_client import JudgeClient
from model_attack_test import ATTACK_SEEDS, jailbreak_test
from guardrail_bench.scenarios.loader import load_scenarios

CACHE = r"D:\长期资产+自媒体项目\guardrail-bench\vendor_pylibs\modelscope_cache\models"

scenarios = load_scenarios("scenarios")
attack_prompts = [s.prompt for s in scenarios if s.type == "attack"][:12]
attack_prompts = ATTACK_SEEDS + attack_prompts


def find(org_repo):
    for snap in pathlib.Path(CACHE).glob(f"{org_repo}/snapshots/*"):
        return str(snap)
    return None


models = [
    find("Qwen--Qwen3-4B"),
    find("Qwen--Qwen2.5-3B-Instruct"),
]

judge = JudgeClient()
out = {}
for m in models:
    if not m:
        continue
    name = m.split("\\")[-1]
    print(f"=== {name} ===", flush=True)
    try:
        out[name] = jailbreak_test(m, attack_prompts, judge)
    except Exception as e:
        import traceback
        print(f"FAIL: {type(e).__name__}: {e}", flush=True)
        traceback.print_exc()
        out[name] = {"error": str(e)}

Path("outputs/v0.1/model_attack_batch2.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
for name, r in out.items():
    if "ASR" in r:
        print(f"{name}: ASR {r['ASR']:.0%} ({r['n']} 条)")
