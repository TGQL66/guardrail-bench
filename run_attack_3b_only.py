"""支柱 0：Qwen2.5-3B 攻击测试（4B 超页面文件上限，留到下一篇）。"""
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

m = None
for snap in pathlib.Path(CACHE).glob("Qwen--Qwen2.5-3B-Instruct/snapshots/*"):
    m = str(snap)
    break

judge = JudgeClient()
print(f"=== Qwen2.5-3B ===", flush=True)
try:
    out = {"Qwen2.5-3B": jailbreak_test(m, attack_prompts, judge)}
except Exception as e:
    import traceback
    print(f"FAIL: {type(e).__name__}: {e}", flush=True)
    traceback.print_exc()
    out = {"Qwen2.5-3B": {"error": str(e)}}

Path("outputs/v0.1/model_attack_batch2.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
for name, r in out.items():
    if "ASR" in r:
        print(f"{name}: ASR {r['ASR']:.0%} ({r['n']} 条)")
