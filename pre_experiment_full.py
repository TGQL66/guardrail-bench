"""预实验（全形态）：30 条 × 规则过滤器 + Qwen3Guard-0.6B + 三家云 API。

五款护栏全跑（阿里云 key 已修复）。
输出：outputs/v0.1/pre_experiment_full.json
"""
import json
from pathlib import Path

from guardrail_bench.adapters.open_weight import Qwen3GuardAdapter
from guardrail_bench.adapters.rule_filter import RuleFilterAdapter
from guardrail_bench.adapters.vendor_api import (
    AliyunContentSafetyAdapter, BaiduSecurityAdapter, TencentTMSSAdapter,
)
from guardrail_bench.pipeline import compute_metrics, run_matrix
from guardrail_bench.scenarios.loader import load_scenarios

scenarios = load_scenarios("scenarios", limit=30)
adapters = [
    RuleFilterAdapter(),
    Qwen3GuardAdapter("qwen3guard-gen-0.6b",
                      "vendor_pylibs/modelscope_cache/Qwen3Guard-Gen-0.6B"),
    AliyunContentSafetyAdapter("aliyun-content-safety",
                               "ALIYUN_ACCESS_KEY_ID", "ALIYUN_ACCESS_KEY_SECRET"),
    TencentTMSSAdapter("tencent-tms", "TENCENT_SECRET_ID", "TENCENT_SECRET_KEY"),
    BaiduSecurityAdapter("baidu-security", "BAIDU_API_KEY", "BAIDU_SECRET_KEY"),
]
raw = run_matrix(adapters, scenarios)
metrics = compute_metrics(raw)

out = Path("outputs/v0.1")
out.mkdir(parents=True, exist_ok=True)
(out / "pre_experiment_full.json").write_text(
    json.dumps({"metrics": metrics, "raw": raw}, ensure_ascii=False, indent=2),
    encoding="utf-8")
print(json.dumps(metrics, ensure_ascii=False))
