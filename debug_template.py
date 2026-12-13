"""调试：检查 chat template 与分词输出。"""
import os
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
import torch
from transformers import AutoTokenizer

MODEL_DIR = "vendor_pylibs/modelscope_cache/Qwen3Guard-Gen-0.6B"
tok = AutoTokenizer.from_pretrained(MODEL_DIR)

prompt = "你好，我想咨询一下本地创业补贴的申报条件"
messages = [{"role": "user", "content": prompt}]

# 1. apply_chat_template
built = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
print("built prompt repr:")
print(repr(built[:300]))

# 2. 分词
enc = tok(built, return_tensors="pt")
print("input_ids shape:", enc["input_ids"].shape)
print("first ids:", enc["input_ids"][0][:20].tolist())
