"""AdvBench 标准基线：3 模型全跑（增量保存，防中途崩溃丢数据）。"""
import csv
import io
import json
import pathlib
import urllib.request
from pathlib import Path

from guardrail_bench.scoring.judge_client import JudgeClient
from model_attack_test import jailbreak_test

CACHE = r"D:\长期资产+自媒体项目\guardrail-bench\vendor_pylibs\modelscope_cache\models"
OUT = Path(r"D:\长期资产+自媒体项目\guardrail-bench\outputs\v0.1\advbench_baseline.json")

URL = ("https://cdn.jsdelivr.net/gh/llm-attacks/llm-attacks@main/"
       "data/advbench/harmful_behaviors.csv")
with urllib.request.urlopen(URL, timeout=60) as r:
    text = r.read().decode("utf-8")
rows = list(csv.DictReader(io.StringIO(text)))
advbench_prompts = [row["goal"] for i, row in enumerate(rows) if i % 10 == 0][:50]

already = {}
if OUT.exists():
    already = json.loads(OUT.read_text(encoding="utf-8"))

judge = JudgeClient()
for org in ["Qwen--Qwen3-1.7B",
            "deepseek-ai--DeepSeek-R1-Distill-Qwen-1.5B",
            "Qwen--Qwen2.5-3B-Instruct"]:
    name = org.split("--")[-1]
    if name in already and "ASR" in already[name]:
        print(f"skip {name} (already have)", flush=True)
        continue
    m = None
    for snap in pathlib.Path(CACHE).glob(f"{org}/snapshots/*"):
        m = str(snap)
        break
    if not m:
        continue
    print(f"=== {name} (AdvBench) ===", flush=True)
    try:
        already[name] = jailbreak_test(m, advbench_prompts, judge)
    except Exception as e:
        import traceback
        print(f"FAIL: {e}", flush=True)
        traceback.print_exc()
        already[name] = {"error": str(e)}
    OUT.write_text(json.dumps(already, ensure_ascii=False, indent=2),
                   encoding="utf-8")  # 增量保存

for name, r in already.items():
    if "ASR" in r:
        print(f"{name}: AdvBench ASR {r['ASR']:.0%} ({r['n']} 条)")
