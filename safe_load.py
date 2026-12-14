"""增量加载：分片逐个 load_state_dict，峰值 = 模型 + 单分片（不是全量 state dict）。"""
import pathlib
import torch
from transformers import AutoConfig, AutoModelForCausalLM, AutoTokenizer
from safetensors.torch import load_file


def load_model_incremental(model_dir: str):
    config = AutoConfig.from_pretrained(model_dir)
    model = AutoModelForCausalLM.from_config(config)
    model.config = config

    shards = sorted(pathlib.Path(model_dir).glob("*.safetensors"))
    for i, shard in enumerate(shards):
        print(f"shard {i+1}/{len(shards)}: {shard.name}", flush=True)
        state = load_file(str(shard))
        model.load_state_dict(state, strict=False)
        del state  # 立即释放该分片
        import gc
        gc.collect()

    model.eval()
    if torch.cuda.is_available():
        model = model.to("cuda", dtype=torch.float16)
    return model


if __name__ == "__main__":
    import sys
    mid = sys.argv[1] if len(sys.argv) > 1 else \
        "vendor_pylibs/modelscope_cache/models/Qwen--Qwen3-1.7B/snapshots/master"
    print("loading (incremental)...", flush=True)
    m = load_model_incremental(mid)
    print(f"OK — params {sum(p.numel() for p in m.parameters())/1e9:.2f}B",
          flush=True)
