"""Read-only GGUF header and SHA-256 inventory. No network."""
import argparse, hashlib, json, pathlib, re, struct
def inspect(path):
    p=pathlib.Path(path)
    if p.suffix.lower()!=".gguf" or not p.is_file(): raise ValueError("GGUF required")
    with p.open("rb") as f:
        h=f.read(24)
        if len(h)!=24 or h[:4]!=b"GGUF": raise ValueError("bad header")
        v,t,k=struct.unpack("<IQQ",h[4:])
        if v not in (2,3): raise ValueError("unsupported version")
        f.seek(0)
        digest=hashlib.file_digest(f,"sha256").hexdigest()
    return {"file":p.name,"bytes":p.stat().st_size,"version":v,"tensor_count":t,"metadata_count":k,"sha256":digest}

# Conservative structural audit; unknown quantizations are reported as unsupported.
# GGUF v2/v3 little-endian and common GGML types only. No tensor payload decoding.
WIDTH={0:1,1:1,2:2,3:2,4:4,5:4,6:4,7:1,10:8,11:8,12:8}
BLOCK={0:(1,4),1:(1,2),2:(32,18),3:(32,20),6:(32,22),7:(32,24),
       8:(32,34),10:(256,84),11:(256,110),12:(256,144),13:(256,176),
       14:(256,210),15:(256,292),24:(1,1),25:(1,2),26:(1,4),
       27:(1,8),28:(1,8),30:(1,2)}
MAX_DIRECTORY=128*1024*1024

class DirectoryReader:
    def __init__(self,f,size):
        self.f=f;self.limit=min(size,MAX_DIRECTORY)
    def read(self,n):
        if n<0 or n>self.limit-self.f.tell():raise ValueError("directory exceeds bounds")
        data=self.f.read(n)
        if len(data)!=n:raise ValueError("truncated directory")
        return data
    def skip(self,n):
        if n<0 or n>self.limit-self.f.tell():raise ValueError("directory exceeds bounds")
        self.f.seek(n,1)
    def uint(self,n):
        return int.from_bytes(self.read(n),"little")
    def string(self,capture=False):
        n=self.uint(8)
        if not capture:self.skip(n);return None
        if not 1<=n<=4096:raise ValueError("invalid string size")
        return self.read(n).decode("utf-8")
    def value(self,t):
        if t==8:self.string()
        elif t==9:
            kind=self.uint(4);n=self.uint(8)
            if n>2_000_000 or kind==9:raise ValueError("invalid metadata array")
            if kind==8:
                for _ in range(n):self.string()
            elif kind in WIDTH:self.skip(n*WIDTH[kind])
            else:raise ValueError("unknown metadata array type")
        elif t in WIDTH:self.skip(WIDTH[t])
        else:raise ValueError("unknown metadata type")

def inspect_layout(path, *, include_metadata=False):
    p=pathlib.Path(path)
    if p.suffix.lower()!=".gguf" or not p.is_file() or p.is_symlink():raise ValueError("regular GGUF required")
    with p.open("rb") as f:
        import os
        size=os.fstat(f.fileno()).st_size
        r=DirectoryReader(f,size)
        if r.read(4)!=b"GGUF" or r.uint(4) not in (2,3):raise ValueError("unsupported GGUF")
        tensors=r.uint(8);keys=r.uint(8)
        if not 1<=tensors<=65536 or keys>65536:raise ValueError("directory count outside bounds")
        alignment=32;seen=set();metadata={}
        for _ in range(keys):
            key=r.string(True);kind=r.uint(4)
            if key in seen:raise ValueError("duplicate metadata key")
            seen.add(key)
            if key=="general.alignment":
                if kind!=4:raise ValueError("invalid alignment type")
                alignment=r.uint(4)
                if not 1<=alignment<=4096 or alignment&(alignment-1):raise ValueError("unsupported alignment")
            elif key in {"split.count","split.no","split.tensors.count"}:
                raise ValueError("split GGUF requires a complete multi-file identity")
            elif key=="general.type":
                if kind!=8 or r.string(True)!="model":
                    raise ValueError("GGUF is not an independent inference model")
            elif include_metadata and key=="general.architecture":
                if kind!=8:raise ValueError("invalid architecture type")
                metadata[key]=r.string(True)
            elif include_metadata and (key in ("general.file_type","tokenizer.ggml.token_type_count") or key.endswith((".context_length",".embedding_length",".block_count",".attention.head_count",".pooling_type"))):
                if kind not in (4,10):raise ValueError("invalid numeric encoder metadata: "+key)
                metadata[key]=r.uint(WIDTH[kind])
            else:r.value(kind)
        seen=set();ranges=[];kinds=set();block_weights={};other_weights=0;payload_bytes=0
        for _ in range(tensors):
            name=r.string(True);ndim=r.uint(4)
            if len(name.encode("utf-8"))>=64 or "\0" in name or name in seen or not 1<=ndim<=4:raise ValueError("invalid tensor name or rank")
            seen.add(name);dims=[r.uint(8) for _ in range(ndim)]
            if any(d==0 or d>2**63-1 for d in dims):raise ValueError("invalid tensor dimension")
            kind=r.uint(4);offset=r.uint(8)
            if kind not in BLOCK:raise ValueError("unsupported tensor type for structural audit: "+str(kind))
            block,unit=BLOCK[kind];kinds.add(kind)
            if dims[0]%block or offset%alignment:raise ValueError("tensor block/alignment mismatch")
            length=(dims[0]//block)*unit
            for d in dims[1:]:
                length*=d
                if length>size:raise ValueError("tensor size exceeds file")
            if length>size or offset>size or offset+length>size:raise ValueError("tensor range exceeds file")
            ranges.append((offset,offset+length))
            payload_bytes+=length
            # Common llama.cpp GGUF block names; unknown/non-block names remain separate.
            # These are stored tensor bytes, not resident VRAM or offload predictions.
            match=re.match(r"^blk\.(0|[1-9][0-9]{0,3})\.",name)
            if match:
                block=int(match.group(1))
                block_weights[block]=block_weights.get(block,0)+length
            else:
                other_weights+=length
        data_start=(f.tell()+alignment-1)//alignment*alignment
        if data_start>size:raise ValueError("tensor data missing")
        end=0
        for start,stop in sorted(ranges):
            if start<end or data_start+stop>size:raise ValueError("overlapping or truncated tensor")
            end=stop
        result={"status":"SUPPORTED_TENSOR_LAYOUT_PASS","tensor_count":tensors,"alignment":alignment,
                "data_offset":data_start,"tensor_types":sorted(kinds),
                "stored_tensor_bytes":payload_bytes,
                "stored_block_tensor_bytes":{str(k):block_weights[k] for k in sorted(block_weights)},
                "stored_nonblock_tensor_bytes":other_weights,
                "scope":"structural stored tensor ranges only; not VRAM placement, model authenticity, decoded values, or inference"}
        if include_metadata:result["metadata"]=metadata
        return result

def inspect_encoder(path, lock):
    """Attest the exact disposable fixture, not an arbitrary encoder or runtime PASS."""
    result=inspect(path)
    if result["sha256"]!=lock["sha256"] or result["bytes"]!=lock["bytes"]:
        raise ValueError("encoder fixture identity mismatch")
    layout=inspect_layout(path,include_metadata=True)
    metadata=layout["metadata"]
    arch=metadata.get("general.architecture")
    if arch not in ("bert","xlm-roberta","nomic-bert") or arch!=lock["architecture"]:
        raise ValueError("encoder architecture not admitted")
    if result["bytes"]>512*1024*1024 or metadata.get(arch+".embedding_length")!=384 or lock["dimension"]!=384:
        raise ValueError("encoder size or dimension not admitted")
    context=metadata.get(arch+".context_length")
    if context is None or context<512:
        raise ValueError(f"encoder native context {context} below 512")
    if context!=lock["native_context"] or metadata.get(arch+".block_count")!=lock["block_count"] or metadata.get(arch+".attention.head_count")!=lock["attention_heads"] or metadata.get(arch+".pooling_type")!=lock["pooling_type"] or metadata.get("tokenizer.ggml.token_type_count")!=lock["token_type_count"]:
        raise ValueError("encoder fixture geometry mismatch")
    return {**result,"layout":layout,"scope":"exact fixture identity and structural metadata; not runtime or ranking quality"}

if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("path");parser.add_argument("--expected-sha256");parser.add_argument("--tensor-layout",action="store_true");parser.add_argument("--encoder-lock",type=pathlib.Path)
    a=parser.parse_args();r=inspect_encoder(a.path,json.loads(a.encoder_lock.read_text(encoding="utf-8"))) if a.encoder_lock else inspect(a.path)
    if a.expected_sha256 and r["sha256"]!=a.expected_sha256.lower(): raise SystemExit("SHA256 mismatch")
    if a.tensor_layout:r["layout"]=inspect_layout(a.path)
    print(json.dumps(r,indent=2))
