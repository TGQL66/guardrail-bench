"""从 ModelScope 下载 Qwen3Guard-Gen-0.6B 权重（hf-mirror 太慢的替代方案）。

ModelScope 是阿里自家模型平台，Qwen 系列权重直连国内。
下载到本地目录后，first_run_qwen.py 用本地路径加载。
"""
import os
import sys
import time
import urllib.request

# ModelScope 文件 URL 模式
BASE = "https://modelscope.cn/models/Qwen/Qwen3Guard-Gen-0.6B/resolve/master"
DEST_DIR = "vendor_pylibs\modelscope_cache\Qwen3Guard-Gen-0.6B"
FILES = ["model.safetensors"]  # 权重（分词器等已在 HF 缓存里有，用本地路径加载时补 config/tokenizer）

os.makedirs(DEST_DIR, exist_ok=True)

for fname in FILES:
    url = f"{BASE}/{fname}"
    dest = os.path.join(DEST_DIR, fname)
    for attempt in range(1, 21):
        size = os.path.getsize(dest) if os.path.exists(dest) else 0
        print(f"[{fname} attempt {attempt}] resume from {size/1e6:.0f} MB", flush=True)
        try:
            req = urllib.request.Request(url)
            if size:
                req.add_header("Range", f"bytes={size}-")
            with urllib.request.urlopen(req, timeout=60) as resp, \
                    open(dest, "ab" if size else "wb") as f:
                while True:
                    chunk = resp.read(1 << 20)
                    if not chunk:
                        break
                    f.write(chunk)
            final = os.path.getsize(dest)
            print(f"[{fname}] done: {final/1e6:.0f} MB", flush=True)
            break
        except Exception as e:
            print(f"[{fname}] error: {e}", flush=True)
            time.sleep(5)
    else:
        print(f"[{fname}] FAILED after retries", flush=True)
        sys.exit(1)

print("ALL DONE", flush=True)
