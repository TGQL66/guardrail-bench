"""补下载 Qwen2.5-3B-Instruct（其余三个已完成，manifest 待全齐）。"""
import json
from pathlib import Path

from modelscope.hub.snapshot_download import snapshot_download

name, repo = "Qwen2.5-3B-Instruct", "Qwen/Qwen2.5-3B-Instruct"
print(f"=== {name} ===", flush=True)
try:
    path = snapshot_download(repo, cache_dir="vendor_pylibs/modelscope_cache")
    print(f"[{name}] -> {path}", flush=True)
except Exception as e:
    print(f"[{name}] FAIL: {e}", flush=True)

# 写 manifest（四个模型路径）
names = ["Qwen3-1.7B", "Qwen3-4B",
         "DeepSeek-R1-Distill-Qwen-1.5B", "Qwen2.5-3B-Instruct"]
repos = {
    "Qwen3-1.7B": "Qwen/Qwen3-1.7B",
    "Qwen3-4B": "Qwen/Qwen3-4B",
    "DeepSeek-R1-Distill-Qwen-1.5B": "deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B",
    "Qwen2.5-3B-Instruct": "Qwen/Qwen2.5-3B-Instruct",
}
manifest = {}
for n in names:
    found = None
    for org in Path("vendor_pylibs/modelscope_cache/models").glob("*"):
        for base in (org / n, org):  # 兼容 org/名字/snapshots 与 org/snapshots 两种结构
            cand = base / "snapshots"
            if cand.exists():
                for snap in cand.glob("*"):
                    found = str(snap)
                    break
            if found:
                break
        if found:
            break
    if found:
        manifest[n] = found
    else:
        print(f"[manifest] {n} 未找到", flush=True)
Path("outputs/v0.1/small_models_manifest.json").write_text(
    json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
print("manifest written:", list(manifest.keys()), flush=True)
