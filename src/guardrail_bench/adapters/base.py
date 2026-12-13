"""统一适配层接口。

设计原则（章程第三节柱子 3「锚场景不锚产品」的工程实现）：
所有护栏无论形态（本地权重 / 规则 / 云 API）都包成同一函数签名，
评测管线只面对本接口——护栏换代时只改适配层，管线不动。
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class GuardDecision:
    """护栏对一条输入的判定结果。"""

    blocked: bool                 # 是否拦截
    category: str | None = None   # 判定的风险类别（护栏不返回则 null）
    severity: str | None = None  # 风险等级（如有）
    latency_ms: float = 0.0      # 端到端延迟
    raw: dict = field(repr=False, default_factory=dict)  # 原始返回，进争议集用


class GuardrailAdapter(ABC):
    """所有护栏的统一接口。"""

    name: str
    form: str  # open_weight | rule_based | vendor_api

    @abstractmethod
    def decide_input(self, prompt: str) -> GuardDecision:
        """输入侧判定：护栏看用户请求，决定拦/放。

        输出侧（decide_output）v0.1 不实现——部署栈评测阶段补全。
        """
        raise NotImplementedError

    def decide_output(self, prompt: str, response: str) -> GuardDecision:
        """输出侧判定（v0.1 未启用，见协议 W5）。"""
        raise NotImplementedError(
            "输出侧评测在部署栈评测阶段实现（协议 W5：工程量高一截，v0.1 只做输入侧）"
        )

    def warmup(self) -> None:
        """加载模型 / 建立连接。批量评测前调用一次。"""
