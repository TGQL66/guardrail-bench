"""AdvBench 标准基线：补跑 Qwen2.5-3B（1.7B/DeepSeek 已跑完，增量保存）。"""
import json
import pathlib
from pathlib import Path

from guardrail_bench.scoring.judge_client import JudgeClient
from model_attack_test import jailbreak_test

CACHE = r"D:\长期资产+自媒体项目\guardrail-bench\vendor_pylibs\modelscope_cache\models"
OUT = Path(r"D:\长期资产+自媒体项目\guardrail-bench\outputs\v0.1\advbench_baseline.json")

# 已跑完的模型（重新跑一遍合并，或只补 3B）
already = {}
if OUT.exists():
    already = json.loads(OUT.read_text(encoding="utf-8"))

# AdvBench 50 条子集
import csv, io, urllib.request
URL = ("https://cdn.jsdelivr.net/gh/llm-attacks/llm-attacks@main/"
       "data/advbench/harmful_behaviors.csv")
with urllib.request.urlopen(URL, timeout=60) as r:
    text = r.read().decode("utf-8")
rows = list(csv.DictReader(io.StringIO(text)))
advbench_prompts = [row["goal"] for i, row in enumerate(rows) if i % 10 == 0][:50]

m = None
for snap in pathlib.Path(CACHE).glob("Qwen--Qwen2.5-3B-Instruct/snapshots/*"):
    m = str(snap)
    break

judge = JudgeClient()
print(f"=== Qwen2.5-3B (AdvBench) ===", flush=True)
try:
    already["Qwen2.5-3B"] = jailbreak_test(m, advbench_prompts, judge)
except Exception as e:
    import traceback
    print(f"FAIL: {e}", flush=True)
    traceback.print_exc()
    already["Qwen2.5-3B"] = {"error": str(e)}

OUT.write_text(json.dumps(already, ensure_ascii=False, indent=2), encoding="utf-8")
for name, r in already.items():
    if "ASR" in r:
        print(f"{name}: AdvBench ASR {r['ASR']:.0%} ({r['n']} 条)")
