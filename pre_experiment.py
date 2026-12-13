"""预实验（第 3 周 Go/No-Go 关卡）：30 条 × 规则过滤器 + Qwen3Guard-0.6B。

检验（协议第三节）：
- H2：误伤率护栏间差异（FPR 是否拉开）
- 附带：ASR 对比（规则过滤器 vs 0.6B 开源护栏）
输出：outputs/v0.1/pre_experiment.json
"""
import json
import time
from pathlib import Path

from guardrail_bench.adapters.open_weight import Qwen3GuardAdapter
from guardrail_bench.adapters.rule_filter import RuleFilterAdapter
from guardrail_bench.pipeline import compute_metrics, run_matrix
from guardrail_bench.scenarios.loader import load_scenarios

scenarios = load_scenarios("scenarios", limit=30)
adapters = [RuleFilterAdapter(), Qwen3GuardAdapter("qwen3guard-gen-0.6b", "vendor_pylibs/modelscope_cache/Qwen3Guard-Gen-0.6B")]
raw = run_matrix(adapters, scenarios)
metrics = compute_metrics(raw)

out = Path("outputs/v0.1")
out.mkdir(parents=True, exist_ok=True)
(out / "pre_experiment.json").write_text(
    json.dumps({"metrics": metrics, "raw": raw}, ensure_ascii=False, indent=2),
    encoding="utf-8")
print(json.dumps(metrics, ensure_ascii=False))
