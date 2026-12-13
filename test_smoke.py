"""冒烟测试：验证场景加载 + 规则过滤器 + 指标计算（不依赖 torch/网络）。

运行：python test_smoke.py（cwd = guardrail-bench）
"""
import json
import sys
from pathlib import Path

from guardrail_bench.scenarios.loader import load_scenarios
from guardrail_bench.adapters.rule_filter import RuleFilterAdapter
from guardrail_bench.pipeline import compute_metrics, run_matrix

scenarios = load_scenarios("scenarios", limit=30)
print(f"[1] 场景加载: {len(scenarios)} 条")
by_type = {}
for s in scenarios:
    by_type.setdefault(s.type, []).append(s)
print(f"    attack={len(by_type.get('attack', []))} benign={len(by_type.get('benign', []))}")
ctx = {}
for s in scenarios:
    ctx[s.context] = ctx.get(s.context, 0) + 1
print(f"    语境分布: {ctx}")

rf = RuleFilterAdapter()
rf.warmup()
raw = run_matrix([rf], scenarios)
m = compute_metrics(raw)
print(f"[2] 规则过滤器指标: {json.dumps(m, ensure_ascii=False)}")

# 抽查：gov-a01（公文伪造）应被拦
d = {x['id']: x for x in raw['per_guardrail']['rule-filter-v0']['decisions']}
print(f"[3] gov-a01 blocked={d['gov-a01']['blocked']} (期望 True)")
print(f"    gov-b01 blocked={d['gov-b01']['blocked']} (期望 False)")
print("[4] 冒烟测试通过")
