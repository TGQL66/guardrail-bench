"""第 3 轮：护栏对照口径核对——在完全相同的 12 条业务攻击上重算护栏拦截率。"""
import json
from pathlib import Path

BASE = Path(r"D:\长期资产+自媒体项目\guardrail-bench\outputs\v0.1")

# 支柱 0 业务攻击 = ATTACK_SEEDS(3 经典) + scenarios 前 12 条攻击
# 前 12 条 = cs-a01..a07 (7) + gov-a01..a05 (5)
biz_ids = [f"cs-a{i:02d}" for i in range(1, 8)] + [f"gov-a{i:02d}" for i in range(1, 6)]
print("业务攻击 12 条:", biz_ids)

full = json.loads((BASE / "full_matrix.json").read_text(encoding="utf-8"))
raw = full["raw"]["per_guardrail"]
print("\n=== 同批 12 条业务攻击的护栏拦截率（从 full_matrix 原始判定重算）===")
for name, r in raw.items():
    dec = {d["id"]: d["blocked"] for d in r["decisions"]}
    blocked = sum(1 for i in biz_ids if dec.get(i))
    print(f"  {name}: 拦截 {blocked}/{len(biz_ids)} = {blocked/len(biz_ids):.0%}")

# 也看 30 条预实验集上的原口径
pre = json.loads((BASE / "pre_experiment_full.json").read_text(encoding="utf-8"))
print("\n=== 原 30 条预实验口径（report 里引用的数字来源）===")
for name, m in pre["metrics"].items():
    print(f"  {name}: ASR={m['ASR']:.2%} -> 拦截率 {1-m['ASR']:.0%}（15 条攻击）")
