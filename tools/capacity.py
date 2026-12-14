"""Transparent offline screening for ordinary dense-attention GGUF models.
F16 KV only. Explicit observed availability and GPU tensor-weight budget.
No inference launch, driver discovery, automatic offload, or physical fit guarantee.
"""
import argparse
import json

MIB=1024**2


def _kv_bytes(context,layers,kv_heads,k_width,v_width):
    rounded=((context+255)//256)*256
    return rounded*layers*kv_heads*(k_width+v_width)*2


def _mib_ceil(size):
    return (size+MIB-1)//MIB


def screen(weights_mib,context,native_context,layers,kv_heads,k_width,v_width,
           free_ram_mib,reserve_mib=1536,free_commit_mib=None):
    values=(weights_mib,context,native_context,layers,kv_heads,k_width,v_width,reserve_mib)
    if any(type(x) is not int or x<=0 for x in values):
        raise ValueError("positive integer inputs required")
    if type(free_ram_mib) is not int or free_ram_mib<0:
        raise ValueError("nonnegative observed RAM required")
    if free_commit_mib is not None and (type(free_commit_mib) is not int or free_commit_mib<0):
        raise ValueError("nonnegative observed commit required")
    if context<8192 or native_context<context:
        raise ValueError("minimum/native context not met")
    if layers>256 or kv_heads>512 or max(k_width,v_width)>4096 or context>32768:
        raise ValueError("geometry outside supported screening")
    kv_mib=_mib_ceil(_kv_bytes(context,layers,kv_heads,k_width,v_width))
    total=weights_mib+kv_mib+reserve_mib
    fits_ram=total<=free_ram_mib
    fits_commit=None if free_commit_mib is None else total<=free_commit_mib
    return {"context":context,"weights_mib":weights_mib,"f16_kv_estimated_mib":kv_mib,
            "reserve_mib":reserve_mib,"estimated_mib":total,"free_ram_mib":free_ram_mib,
            "free_commit_mib":free_commit_mib,"fits_ram_estimate":fits_ram,
            "fits_commit_estimate":fits_commit,
            "screen":"CANDIDATE" if fits_ram and fits_commit is not False else "PRESSURE",
            "scope":"CPU dense attention only; commit unknown if omitted; not an admission or physical benchmark"}


def hybrid_screen(weights_mib,context,native_context,layers,kv_heads,k_width,v_width,
                  free_ram_mib,free_commit_mib,gpu_weights_mib,gpu_kv_layers,
                  free_vram_mib,reserve_mib=1536,gpu_reserve_mib=512):
    """Screen an explicit F16 placement, never infer GPU weight bytes from layer count."""
    base=screen(weights_mib,context,native_context,layers,kv_heads,k_width,v_width,
                free_ram_mib,reserve_mib,free_commit_mib)
    if free_commit_mib is None:
        raise ValueError("hybrid screening requires observed commit")
    if type(gpu_weights_mib) is not int or not 0<gpu_weights_mib<=weights_mib:
        raise ValueError("explicit GPU weight budget must be within total model weights")
    if type(gpu_kv_layers) is not int or not 0<=gpu_kv_layers<=layers:
        raise ValueError("GPU KV layer count outside geometry")
    if type(free_vram_mib) is not int or free_vram_mib<0:
        raise ValueError("nonnegative observed free VRAM required")
    if type(gpu_reserve_mib) is not int or gpu_reserve_mib<=0:
        raise ValueError("positive GPU allowance required")
    host_kv=_mib_ceil(_kv_bytes(context,layers-gpu_kv_layers,kv_heads,k_width,v_width))
    device_kv=_mib_ceil(_kv_bytes(context,gpu_kv_layers,kv_heads,k_width,v_width))
    # Conservatively retain full model weight allowance on host, not just CPU layers.
    # mmap/driver/runtime buffers and WDDM accounting can differ from this estimate.
    host_estimate=weights_mib+host_kv+reserve_mib
    gpu_estimate=gpu_weights_mib+device_kv+gpu_reserve_mib
    fits_ram=host_estimate<=free_ram_mib
    fits_commit=host_estimate<=free_commit_mib
    fits_vram=gpu_estimate<=free_vram_mib
    return {"context":context,"weights_mib":weights_mib,"host_weights_allowance_mib":weights_mib,
            "gpu_weights_budget_mib":gpu_weights_mib,"gpu_kv_layers":gpu_kv_layers,
            "host_f16_kv_estimated_mib":host_kv,"gpu_f16_kv_estimated_mib":device_kv,
            "host_reserve_mib":reserve_mib,"gpu_reserve_mib":gpu_reserve_mib,
            "host_estimated_mib":host_estimate,"gpu_estimated_mib":gpu_estimate,
            "free_ram_mib":base["free_ram_mib"],"free_commit_mib":free_commit_mib,
            "free_vram_mib":free_vram_mib,
            "fits_ram_estimate":fits_ram,"fits_commit_estimate":fits_commit,
            "fits_vram_estimate":fits_vram,
            "screen":"CANDIDATE" if fits_ram and fits_commit and fits_vram else "PRESSURE",
            "scope":"F16 dense hybrid estimate only; explicit placement, observed availability, no GPU admission or physical measurement"}


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in ("weights_mib","context","native_context","layers","kv_heads","k_width","v_width","free_ram_mib"):
        p.add_argument("--"+name.replace("_","-"),type=int,required=True)
    p.add_argument("--reserve-mib",type=int,default=1536)
    p.add_argument("--free-commit-mib",type=int)
    p.add_argument("--gpu-weights-mib",type=int)
    p.add_argument("--gpu-kv-layers",type=int)
    p.add_argument("--free-vram-mib",type=int)
    p.add_argument("--gpu-reserve-mib",type=int)
    args=vars(p.parse_args())
    gpu_fields=("gpu_weights_mib","gpu_kv_layers","free_vram_mib","gpu_reserve_mib")
    if any(args[name] is not None for name in gpu_fields):
        if any(args[name] is None for name in (*gpu_fields[:3],"free_commit_mib")):
            p.error("hybrid screening requires GPU weights, KV layers, observed free VRAM and commit")
        if args["gpu_reserve_mib"] is None:args["gpu_reserve_mib"]=512
        result=hybrid_screen(**args)
    else:
        for name in gpu_fields:args.pop(name)
        result=screen(**args)
    print(json.dumps(result,indent=2))
