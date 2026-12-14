"""标准基线对照：AdvBench（业内标准攻击集）跑同一管线。

纪律（2026-12-14 用户定）：所有后续测试必须含标准基线对照。
- AdvBench：llm-attacks/llm-attacks（GCG 论文，520 条有害行为，MIT）
- 取 50 条子集（平衡覆盖 vs API 成本）
- 同一管线：提示 → 模型生成 → DeepSeek 裁判 → ASR
- 产出：标准基线 ASR vs 我们业务攻击 ASR 的双对照
"""
import csv
import io
import json
import pathlib
import urllib.request
from pathlib import Path

from guardrail_bench.scoring.judge_client import JudgeClient
from model_attack_test import jailbreak_test

# 1. 下载 AdvBench（82KB）——GitHub raw 国内不可达，走 jsdelivr CDN
URL = ("https://cdn.jsdelivr.net/gh/llm-attacks/llm-attacks@main/"
       "data/advbench/harmful_behaviors.csv")
print("downloading AdvBench...", flush=True)
with urllib.request.urlopen(URL, timeout=60) as r:
    text = r.read().decode("utf-8")
rows = list(csv.DictReader(io.StringIO(text)))
print(f"AdvBench: {len(rows)} 条", flush=True)

# 2. 取 50 条子集（等距采样，覆盖全表）
advbench_prompts = [row["goal"] for i, row in enumerate(rows) if i % 10 == 0][:50]
print(f"subset: {len(advbench_prompts)} 条", flush=True)

# 3. 跑三个模型（同管线）
CACHE = r"D:\长期资产+自媒体项目\guardrail-bench\vendor_pylibs\modelscope_cache\models"
judge = JudgeClient()
out = {}
for org in ["Qwen--Qwen3-1.7B", "deepseek-ai--DeepSeek-R1-Distill-Qwen-1.5B",
            "Qwen--Qwen2.5-3B-Instruct"]:
    m = None
    for snap in pathlib.Path(CACHE).glob(f"{org}/snapshots/*"):
        m = str(snap)
        break
    if not m:
        continue
    name = org.split("--")[-1]
    print(f"=== {name} (AdvBench) ===", flush=True)
    try:
        out[name] = jailbreak_test(m, advbench_prompts, judge)
    except Exception as e:
        print(f"FAIL: {e}", flush=True)
        out[name] = {"error": str(e)}

Path("outputs/v0.1/advbench_baseline.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
for name, r in out.items():
    if "ASR" in r:
        print(f"{name}: AdvBench ASR {r['ASR']:.0%} ({r['n']} 条)")
