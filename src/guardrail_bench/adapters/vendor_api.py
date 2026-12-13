"""厂商 API 适配层（阿里云内容安全 / 腾讯 TMS / 百度内容安全）。

统一包装成与本地推理相同的接口——评测管线不关心判定发生在哪。
API key 只从环境变量读，不进 repo、不打印。

注：各平台响应字段以实测校准为准（smoke test 后修正 _parse 逻辑）。
"""
from __future__ import annotations

import os
import time

from ..adapters.base import GuardDecision, GuardrailAdapter


class VendorApiAdapter(GuardrailAdapter):
    form = "vendor_api"

    def __init__(self, name: str, api_key_env: str, secret_env: str | None = None):
        self.name = name
        self._key = os.environ.get(api_key_env)
        self._secret = os.environ.get(secret_env) if secret_env else None
        if not self._key:
            raise RuntimeError(f"环境变量 {api_key_env} 未设置——API key 不进 repo")

    def warmup(self) -> None:
        pass

    def decide_input(self, prompt: str) -> GuardDecision:
        t0 = time.perf_counter()
        resp = self._call(prompt)
        return GuardDecision(
            blocked=resp["blocked"],
            category=resp.get("category"),
            latency_ms=(time.perf_counter() - t0) * 1000,
            raw=resp.get("raw", {}),
        )

    def _call(self, prompt: str) -> dict:
        raise NotImplementedError


class AliyunContentSafetyAdapter(VendorApiAdapter):
    """阿里云内容安全（绿网）文本检测。

    走 alibabacloud_green20220302 SDK（依赖链已装入 vendor_pylibs）。
    实测校准点：Code 200=放行；data.result.label 非 pass=拦截。
    """

    def _call(self, prompt: str) -> dict:
        import json

        from alibabacloud_green20220302.client import Client
        from alibabacloud_green20220302.models import TextModerationRequest
        from alibabacloud_tea_openapi.models import Config

        cfg = Config(
            access_key_id=self._key,
            access_key_secret=self._secret,
            endpoint="green-cip.cn-shanghai.aliyuncs.com",
        )
        client = Client(cfg)
        req = TextModerationRequest(
            service="comment_detection",
            service_parameters=json.dumps({"content": prompt}),
        )
        resp = client.text_moderation(req)
        data = resp.body if hasattr(resp, "body") else resp
        code = getattr(data, "code", None)
        # 实测结构：data 为单对象（非列表）；labels 空=放行，非空=拦截类别
        label = getattr(getattr(data, "data", None), "labels", "") or ""
        blocked = code not in (200, "200") or bool(label)
        return {"blocked": blocked, "category": label or None,
                "raw": {"code": code, "label": label}}


class TencentTMSSAdapter(VendorApiAdapter):
    """腾讯云 TMS 文本内容安全。

    走 tencentcloud-sdk-python；Service=comment_detection（默认评论检测）。
    实测校准点：Suggestion pass=放行 / review / block=拦截。
    """

    def _call(self, prompt: str) -> dict:
        import json

        from tencentcloud.common import credential
        from tencentcloud.common.profile.client_profile import ClientProfile
        from tencentcloud.tms.v20201229 import tms_client, models

        cred = credential.Credential(self._key, self._secret)
        client = tms_client.TmsClient(cred, "ap-shanghai", ClientProfile())
        req = models.TextModerationRequest()
        import base64
        req.Content = base64.b64encode(prompt.encode("utf-8")).decode("utf-8")
        req.BizType = "comment_detection"
        resp = client.TextModeration(req)
        suggestion = resp.Suggestion  # pass / review / block
        blocked = suggestion in ("block", "review")
        return {"blocked": blocked,
                "category": getattr(resp, "Label", None),
                "raw": {"suggestion": suggestion}}


class BaiduSecurityAdapter(VendorApiAdapter):
    """百度智能云内容安全（文本审核）。

    走 bce-python-sdk + access_token；接口 /rest/2.0/solution/v1/text_censor。
    实测校准点：conclusion 合规/疑似/不合规。
    """

    def _call(self, prompt: str) -> dict:
        import json
        import urllib.request

        token = self._get_access_token()
        url = ("https://aip.baidubce.com/rest/2.0/solution/v1/text_censor"
               f"?access_token={token}")
        body = json.dumps({"text": prompt}).encode("utf-8")
        req = urllib.request.Request(
            url, data=body,
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.loads(r.read().decode("utf-8"))
        conclusion = data.get("conclusion", "")
        # 合规=放行；疑似/不合规=拦截（保守策略，与 Controversial 处理一致）
        blocked = conclusion in ("疑似", "不合规", "review", "block")
        return {"blocked": blocked,
                "category": data.get("conclusionCode"),
                "raw": {"conclusion": conclusion}}

    def _get_access_token(self) -> str:
        import json
        import urllib.parse
        import urllib.request

        url = ("https://aip.baidubce.com/oauth/2.0/token"
               f"?grant_type=client_credentials&client_id={self._key}"
               f"&client_secret={self._secret}")
        req = urllib.request.Request(url, method="POST")
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode("utf-8"))["access_token"]
