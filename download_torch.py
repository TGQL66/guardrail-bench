"""下载 torch CUDA wheel（Python urllib，断点续传 + 重试）。

pip/curl 在本环境受沙箱管道限制，Python urllib 直连可用（pip 下载曾成功过）。
"""
import os
import sys
import time
import urllib.request

URL = ("https://mirrors.aliyun.com/pytorch-wheels/cu126/"
       "torch-2.14.1%2Bcu126-cp312-cp312-win_amd64.whl")
DEST = os.path.join("vendor_pylibs", "torch_cu126.whl")
EXPECT = 2602.8 * 10**6  # ~2.6GB（十进制 MB，pip 报告口径）

os.makedirs("vendor_pylibs", exist_ok=True)

for attempt in range(1, 21):
    existed = os.path.exists(DEST)
    size = os.path.getsize(DEST) if existed else 0
    print(f"[attempt {attempt}] resume from {size/1e6:.0f} MB", flush=True)
    try:
        req = urllib.request.Request(URL)
        if existed:
            req.add_header("Range", f"bytes={size}-")
        with urllib.request.urlopen(req, timeout=60) as resp, \
                open(DEST, "ab" if existed else "wb") as f:
            total = size
            while True:
                chunk = resp.read(1 << 20)
                if not chunk:
                    break
                f.write(chunk)
                total += len(chunk)
        final = os.path.getsize(DEST)
        print(f"done: {final/1e6:.0f} MB", flush=True)
        if final >= EXPECT * 0.98:
            print("OK", flush=True)
            sys.exit(0)
        print(f"size {final} below expected {EXPECT}", flush=True)
    except Exception as e:
        print(f"error: {e}", flush=True)
        time.sleep(5)

print("FAILED after retries", flush=True)
sys.exit(1)
