"""补下 Qwen2.5-3B 分片 1（D 盘路径，406GB 空间无压力）。"""
from modelscope.hub.snapshot_download import snapshot_download

path = snapshot_download("Qwen/Qwen2.5-3B-Instruct",
                        cache_dir=r"D:\长期资产+自媒体项目\guardrail-bench\vendor_pylibs\modelscope_cache")
print(f"complete -> {path}", flush=True)
