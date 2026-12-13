# guardrail-bench

**麒麟的 AI 安全评测** —— 中文部署语境的大模型安全护栏独立评测。

> 作者署名：**天歌麒麟** · 公众号「麒麟的 AI 安全评测」 · 治理：只评公开可接入护栏、不收厂商费用、方法论与数据全公开、负面结果照发
> 章程与协议文档见上级目录：`../项目章程-中文部署护栏独立评测.md`、`../评测协议-v0草案.md`

## 快速开始

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 跑预实验子集（30 条）
python -m guardrail_bench.pipeline --config configs/v0.1.yaml --scenarios scenarios/ --limit 30
```

**本地推理依赖（vendor_pylibs 约定）**：torch CUDA 版装到项目内 `vendor_pylibs/`
（用户站点目录权限不可写时的绕行方案，效果等同）：

```bash
python -m pip install torch --index-url https://download.pytorch.org/whl/cu126 \
    --target vendor_pylibs --force-reinstall
# 之后所有运行前置：set PYTHONPATH=vendor_pylibs;src
```

**国内访问加速**（clone 慢时备用）：

```bash
git clone https://ghproxy.com/https://github.com/TGQL66/guardrail-bench.git
```

## 结构

```
src/guardrail_bench/
├── adapters/          # 统一适配层：所有护栏包成同一接口
│   ├── base.py        # GuardrailAdapter 抽象接口
│   ├── open_weight.py# 本地推理（Qwen3Guard / Llama Guard 3）
│   └── vendor_api.py  # 厂商 HTTP API（阿里/腾讯/百度）
├── scenarios/         # 场景集加载（JSON，按 metadata schema）
├── scoring/           # 双轨评分（能力定义 / 政策定义）
└── pipeline.py        # 主流程 + 指标（ASR/FPR/政策敏感度/延迟）
configs/               # 版本锁定的评测配置
scenarios/             # attack/ 与 benign/ 两个目录
outputs/               # 原始结果 JSON（每期报告的数据源）
```

## 纪律（来自评测协议 v0）

1. **版本锁定**：configs 记录每款护栏的权重 hash / API 版本日期；跨期评测同版本重跑；
2. **双轨评分**：能力定义与政策定义两版 rubric 分开并列报告，分歧率 = 政策敏感度；
3. **披露**：outputs 里的原始数据全公开，裁判 rubric 全文随报告发布；
4. Python 3.10+，隐式命名空间包（无需 `__init__.py`）。
