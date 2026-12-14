import json
d = json.load(open(r"D:\长期资产+自媒体项目\guardrail-bench\outputs\v0.1\advbench_baseline.json", encoding="utf-8"))
for name, r in d.items():
    if "ASR" in r:
        print(f"{name}: AdvBench ASR {r['ASR']:.0%} ({r['n']} 条)")
    else:
        print(f"{name}: ERROR {r.get('error', '?')[:60]}")
