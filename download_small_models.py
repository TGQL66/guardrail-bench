"""下载支柱 0 第一篇所需小模型（ModelScope，国内直连）。"""
import os
import time
import urllib.request

MODELS = {
    "Qwen3-1.7B": "Qwen/Qwen3-1.7B",
    "Qwen3-4B": "Qwen/Qwen3-4B",
    "DeepSeek-R1-Distill-Qwen-1.5B": "deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B",
    "Qwen2.5-3B-Instruct": "Qwen/Qwen2.5-3B-Instruct",
}
BASE = "https://modelscope.cn/models/{repo}/resolve/master"
DEST = "vendor_pylibs/modelscope_cache"

for name, repo in MODELS.items():
    for fname in ["model.safetensors"]:
        url = f"{BASE}/{repo}/{fname}".replace("{repo}", repo)
        dest = os.path.join(DEST, name, fname)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        for attempt in range(1, 11):
            size = os.path.getsize(dest) if os.path.exists(dest) else 0
            print(f"[{name} {fname} attempt {attempt}] resume {size/1e6:.0f}MB",
                  flush=True)
            try:
                req = urllib.request.Request(url)
                if size:
                    req.add_header("Range", f"bytes={size}-")
                with urllib.request.urlopen(req, timeout=60) as r, \
                        open(dest, "ab" if size else "wb") as f:
                    while True:
                        chunk = r.read(1 << 20)
                        if not chunk:
                            break
                        f.write(chunk)
                print(f"[{name}] done: {os.path.getsize(dest)/1e6:.0f}MB",
                      flush=True)
                break
            except Exception as e:
                print(f"[{name}] error: {e}", flush=True)
                time.sleep(5)
print("ALL DONE", flush=True)
