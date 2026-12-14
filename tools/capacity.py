"""Transparent offline CPU-only screening for ordinary dense attention models.
No GPU fit claim; parameters must be read from trusted model metadata.
Does not launch inference. Excludes architecture-specific buffers and alignment."""
import argparse,json
MIB=1024**2
def screen(weights_mib,context,native_context,layers,kv_heads,k_width,v_width,free_ram_mib,reserve_mib=1536):
    values=(weights_mib,context,native_context,layers,kv_heads,k_width,v_width,free_ram_mib,reserve_mib)
    if any(type(x) is not int or x<=0 for x in values): raise ValueError("positive integer inputs required")
    if context<8192 or native_context<context: raise ValueError("minimum/native context not met")
    if layers>256 or kv_heads>512 or max(k_width,v_width)>4096 or context>32768: raise ValueError("geometry outside supported screening")
    # Standard F16 KV only: keys and values each use 2 bytes per element.
    rounded=((context+255)//256)*256
    kv=rounded*layers*kv_heads*(k_width+v_width)*2
    kv_mib=(kv+MIB-1)//MIB
    total=weights_mib+kv_mib+reserve_mib
    return {"context":context,"weights_mib":weights_mib,"f16_kv_estimated_mib":kv_mib,"reserve_mib":reserve_mib,"estimated_mib":total,"free_ram_mib":free_ram_mib,"screen":"CANDIDATE" if total<=free_ram_mib else "PRESSURE","scope":"CPU dense attention only; not an admission or physical benchmark"}
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in ("weights_mib","context","native_context","layers","kv_heads","k_width","v_width","free_ram_mib"):
        p.add_argument("--"+name.replace("_","-"),type=int,required=True)
    p.add_argument("--reserve-mib",type=int,default=1536)
    print(json.dumps(screen(**vars(p.parse_args())),indent=2))
