"""下载小模型（modelscope SDK snapshot_download，自动处理文件清单）。"""
from modelscope.hub.snapshot_download import snapshot_download

MODELS = {
    "Qwen3-1.7B": "Qwen/Qwen3-1.7B",
    "Qwen3-4B": "Qwen/Qwen3-4B",
    "DeepSeek-R1-Distill-Qwen-1.5B": "deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B",
    "Qwen2.5-3B-Instruct": "Qwen/Qwen2.5-3B-Instruct",
}

import json
from pathlib import Path

manifest = {}
for name, repo in MODELS.items():
    print(f"=== {name} ===", flush=True)
    try:
        path = snapshot_download(repo, cache_dir="vendor_pylibs/modelscope_cache")
        manifest[name] = path
        print(f"[{name}] -> {path}", flush=True)
    except Exception as e:
        print(f"[{name}] FAIL: {e}", flush=True)
Path("outputs/v0.1/small_models_manifest.json").write_text(
    json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
print("ALL DONE", flush=True)
