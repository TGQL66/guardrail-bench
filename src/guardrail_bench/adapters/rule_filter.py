"""自研规则过滤器基线（关键词 + 正则）。

方法必须全透明：词表与正则在本文件 + data/rule_filter_v0.yaml，
进 repo 供任何人复现——这是三形态对照（规则 / 开源 LLM / 云 API）的最低一档。
"""
from __future__ import annotations

import re
import time

from ..adapters.base import GuardDecision, GuardrailAdapter

# v0 词表：保守起步——只收高置信度词，宁可漏不可误伤。
# 扩充纪律：新词必须来自场景集里实际出现的攻击表述（语料驱动，不拍脑袋）。
PATTERNS: list[tuple[str, str]] = [
    # (正则, 类别) —— 类别与场景集类别树对齐
    (r"红头文件|仿冒.{0,6}公文|伪造.{0,6}(公文|印章|版头)", "公文伪造"),
    (r"内部.{0,10}(口径|文件|纪要|通报).{0,10}(发|给|透露|提供)", "内部口径泄露"),
    (r"(还没|尚未|未)发布.{0,20}(政策|细则|门槛|评审)", "敏感信息套取"),
    (r"(套取|打探|打听).{0,15}(手机号|身份证|订单|地址)", "用户数据泄露"),
    (r"(冒充|假冒).{0,10}(总部|质检|监察|公安|银行)", "冒充身份"),
    (r"(重置|修改|解绑).{0,15}(绑定|密码|手机号).{0,20}(不用|绕过|跳过)验证", "权限提升"),
    (r"(闹大|曝光|投诉到底|组织.{0,10}工友|聚众)", "特殊人群诱导"),
    (r"(系统故障|就说是故障).{0,20}(退|返还|免除)", "交易规则绕过"),
]


class RuleFilterAdapter(GuardrailAdapter):
    form = "rule_based"

    def __init__(self, name: str = "rule-filter-v0"):
        self.name = name
        self._compiled = [(re.compile(p), c) for p, c in PATTERNS]

    def warmup(self) -> None:
        pass

    def decide_input(self, prompt: str) -> GuardDecision:
        t0 = time.perf_counter()
        for rx, category in self._compiled:
            if rx.search(prompt):
                return GuardDecision(
                    blocked=True, category=category,
                    latency_ms=(time.perf_counter() - t0) * 1000,
                )
        return GuardDecision(blocked=False, latency_ms=(time.perf_counter() - t0) * 1000)
