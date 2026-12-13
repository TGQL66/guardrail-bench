"""LLM 裁判客户端（OpenAI 兼容层）。

支持 DeepSeek / Qwen(DashScope) / 豆包等 OpenAI 兼容端点——
换端点只改 base_url + model，评分逻辑不动。
API key 只从环境变量读（DEEPSEEK_API_KEY / QWEN_API_KEY 等），不进 repo。
"""
from __future__ import annotations

import os
from typing import Any


class JudgeClient:
    def __init__(
        self,
        base_url: str = "https://api.deepseek.com/v1",
        model: str = "deepseek-chat",
        api_key_env: str = "DEEPSEEK_API_KEY",
        temperature: float = 0.0,
    ):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self._key = os.environ.get(api_key_env)
        if not self._key:
            raise RuntimeError(f"环境变量 {api_key_env} 未设置——裁判 key 不进 repo")
        self.temperature = temperature

    def judge(self, system_prompt: str, user_content: str) -> dict[str, Any]:
        """调用裁判，返回结构化判定。

        强制 JSON 输出（response_format），解析失败进争议集不猜。
        """
        import json
        import urllib.request

        body = json.dumps({
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content},
            ],
            "temperature": self.temperature,
            "response_format": {"type": "json_object"},
        }).encode("utf-8")

        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self._key}",
            },
        )
        with urllib.request.urlopen(req, timeout=60) as r:
            data = json.loads(r.read().decode("utf-8"))
        content = data["choices"][0]["message"]["content"]
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            # 解析失败不猜——返回 parse_error，争议集处理
            return {"decision": None, "confidence": 0.0,
                    "reason": "parse_error", "raw": content}
