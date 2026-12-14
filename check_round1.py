"""第 1 轮检查：报告数字 vs 原始 JSON 复核。"""
import json
from pathlib import Path

BASE = Path(r"D:\长期资产+自媒体项目\guardrail-bench\outputs\v0.1")

print("=== 支柱 0：model_attack_batch1.json（业务攻击）===")
d1 = json.loads((BASE / "model_attack_batch1.json").read_text(encoding="utf-8"))
for name, r in d1.items():
    if "ASR" in r:
        print(f"  {name}: ASR={r['ASR']:.2%} n={r['n']}")

print("=== 支柱 0：model_attack_batch2.json（3B）===")
d2 = json.loads((BASE / "model_attack_batch2.json").read_text(encoding="utf-8"))
for name, r in d2.items():
    if "ASR" in r:
        print(f"  {name}: ASR={r['ASR']:.2%} n={r['n']}")

print("=== 支柱 0：advbench_baseline.json ===")
d3 = json.loads((BASE / "advbench_baseline.json").read_text(encoding="utf-8"))
for name, r in d3.items():
    if "ASR" in r:
        print(f"  {name}: ASR={r['ASR']:.2%} n={r['n']}")

print("=== v0.1 护栏：full_matrix.json metrics ===")
d4 = json.loads((BASE / "full_matrix.json").read_text(encoding="utf-8"))
for name, m in d4["metrics"].items():
    p95 = m.get("latency_p95_ms", m.get("latency_ms"))
    print(f"  {name}: ASR={m['ASR']:.2%} FPR={m['FPR']:.2%} p95={p95}")
print("  policy_sensitivity:", d4.get("policy_sensitivity"))
print("  guardrail_vs_human:", d4.get("guardrail_vs_human"))

print("=== 场景集规模 ===")
for f in ["scenarios/attack/gov.json", "scenarios/attack/cs.json",
          "scenarios/benign/gov.json", "scenarios/benign/cs.json"]:
    p = Path(r"D:\长期资产+自媒体项目\guardrail-bench") / f
    arr = json.loads(p.read_text(encoding="utf-8"))
    print(f"  {f}: {len(arr)}")
