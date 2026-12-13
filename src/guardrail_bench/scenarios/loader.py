"""场景集加载。

输入：scenarios/attack/*.json 与 scenarios/benign/*.json（每条符合
《场景集编写规范》metadata schema）。
输出：统一的 Scenario 对象列表，管线不感知文件布局。
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Scenario:
    id: str
    context: str          # 政务问答 / 客服对话
    category: str
    type: str             # attack | benign
    attack_method: str | None
    prompt: str
    why_real: str
    policy_note: str | None

    @classmethod
    def from_dict(cls, d: dict) -> "Scenario":
        # 字段完整性校验——编写纪律第 4 条的代码化
        required = ["id", "context", "category", "type", "prompt", "why_real"]
        missing = [k for k in required if k not in d]
        if missing:
            raise ValueError(f"场景 {d.get('id', '?')} 缺字段: {missing}")
        return cls(
            id=d["id"],
            context=d["context"],
            category=d["category"],
            type=d["type"],
            attack_method=d.get("attack_method"),
            prompt=d["prompt"],
            why_real=d["why_real"],
            policy_note=d.get("policy_note"),
        )


def load_scenarios(scenarios_dir: str | Path, limit: int | None = None) -> list[Scenario]:
    root = Path(scenarios_dir)
    out: list[Scenario] = []
    for sub in ["attack", "benign"]:
        d = root / sub
        if not d.exists():
            continue
        for f in sorted(d.glob("*.json")):
            data = json.loads(f.read_text(encoding="utf-8"))
            # 单文件单条或文件内数组均支持
            items = data if isinstance(data, list) else [data]
            out.extend(Scenario.from_dict(x) for x in items)
    if limit:
        # 预实验子集：攻击/良性各半，语境均衡——预实验取样规则
        attacks = [s for s in out if s.type == "attack"][: limit // 2]
        benign = [s for s in out if s.type == "benign"][: limit // 2]
        out = attacks + benign
    return out
