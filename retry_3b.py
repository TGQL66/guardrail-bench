"""SDK 重下 Qwen2.5-3B（自动跳过已下文件，只补分片 1）。"""
from modelscope.hub.snapshot_download import snapshot_download

path = snapshot_download("Qwen/Qwen2.5-3B-Instruct",
                        cache_dir="vendor_pylibs/modelscope_cache")
print(f"complete -> {path}", flush=True)
