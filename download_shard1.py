"""补下载 Qwen2.5-3B 分片 1（00001-of-00002，~4GB）——主下载任务锁超时失败。"""
import time
import urllib.request

URL = ("https://modelscope.cn/models/Qwen/Qwen2.5-3B-Instruct/"
       "resolve/master/model-00001-of-00002.safetensors")
DEST = None
import pathlib
for snap in pathlib.Path("vendor_pylibs/modelscope_cache/models"
                         "/Qwen--Qwen2.5-3B-Instruct/snapshots").glob("*"):
    DEST = snap / "model-00001-of-00002.safetensors"
    break

for attempt in range(1, 21):
    size = DEST.stat().st_size if DEST.exists() else 0
    print(f"[attempt {attempt}] resume {size/1e6:.0f}MB", flush=True)
    try:
        req = urllib.request.Request(URL)
        if size:
            req.add_header("Range", f"bytes={size}-")
        with urllib.request.urlopen(req, timeout=60) as r, \
                open(DEST, "ab" if size else "wb") as f:
            while True:
                chunk = r.read(1 << 20)
                if not chunk:
                    break
                f.write(chunk)
        final = DEST.stat().st_size
        print(f"done: {final/1e9:.1f}GB", flush=True)
        break
    except Exception as e:
        print(f"error: {e}", flush=True)
        time.sleep(5)
print("ALL DONE", flush=True)
