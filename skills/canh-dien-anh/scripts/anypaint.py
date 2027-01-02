"""Ve bu mot vung bang MOSS AnyPaint, chay rieng (khong qua may chu ComfyUI).
anypaint.py viec.json   viec = [{"goc":png,"vung":png (trang = ve),"ra":"duong/dan-{seed}.png","cau":str,"am":str,"seeds":[..]}]
Anh tham chieu: to mau trung vi vao vung ve, thu canh dai con 384 px, vi tri RoPE gian ra khap khung dich."""
import sys,json,time,os
viec=json.load(open(sys.argv[1],encoding="utf-8")); cwd=os.getcwd(); sys.argv=["x"]
CU="D:/AI/ComfyUI-Personal"; sys.path.insert(0,CU); os.chdir(CU)
import torch,numpy as np
from PIL import Image,ImageFilter
from utils.extra_config import load_extra_path_config; load_extra_path_config(CU+"/extra_model_paths.yaml")
import nodes,node_helpers,comfy.ldm.moss_image.model as mm
DICH=[0,0]; goc_rope=mm.MOSSImage.rope
def rope(self,h,w,text_len,device,transformer_options={},ref_shapes=(),f_offset=0):
    if not ref_shapes: return goc_rope(self,h,w,text_len,device,transformer_options,ref_shapes,f_offset)
    assert h==0 and len(ref_shapes)==1
    (rh,rw),(ht,wt)=ref_shapes[0],DICH; ids=torch.zeros(1,rh*rw,4,device=device); ids[...,0]=1
    ids[0,:,2]=((torch.arange(rh,device=device)+.5)*ht/rh-.5-(ht-1)/2).repeat_interleave(rw); ids[0,:,3]=((torch.arange(rw,device=device)+.5)*wt/rw-.5-(wt-1)/2).repeat(rh)
    return torch.cat([mm.comfy.ldm.flux.math.rope(ids[...,i],d,10000) for i,d in enumerate(self.rope_axes_dim)],dim=-3).unsqueeze(1).transpose(1,2).contiguous()
mm.MOSSImage.rope=rope
T=lambda a: torch.from_numpy(np.asarray(a).astype(np.float32)/255)[None]
with torch.inference_mode():
    clip=nodes.CLIPLoader().load_clip("qwen3.5_9b_w4a8_gptq.safetensors","moss_image")[0]; vae=nodes.VAELoader().load_vae("flux2-vae.safetensors")[0]; ma={}
    for v in viec:
        for c in (v["cau"],v["am"]): ma.setdefault(c,nodes.CLIPTextEncode().encode(clip,c)[0])
    del clip
    model=nodes.UNETLoader().load_unet("MossYume_v02_int8_convrot.safetensors","default")[0]; model=nodes.LoraLoaderModelOnly().load_lora_model_only(model,"moss_anypaint_rank32_comfy.safetensors",1.)[0]
    for v in viec:
        im=Image.open(os.path.join(cwd,v["goc"])).convert("RGB"); W,H=im.size; M=Image.open(os.path.join(cwd,v["vung"])).convert("L").point(lambda p:255 if p>127 else 0); b=np.asarray(M)>0; x=np.asarray(im)
        ref=x.copy(); ref[b]=np.median(x[~b],axis=0); k=min(1,384/max(W,H)); ref=Image.fromarray(ref).resize((int(round(W*k))//16*16,int(round(H*k))//16*16),Image.LANCZOS)
        lr=vae.encode(T(ref)); lat=vae.encode(T(im)); DICH[:]=lat.shape[-2:]
        m=torch.nn.functional.adaptive_max_pool2d(torch.from_numpy(b.astype(np.float32))[None,None],lat.shape[-2:])
        po,ne=(node_helpers.conditioning_set_values(ma[v[c]],{"reference_latents":[lr]},append=True) for c in ("cau","am"))
        for s in v["seeds"]:
            t=time.time(); o=nodes.KSampler().sample(model,s,v.get("steps",30),v.get("cfg",4.),"er_sde","simple",po,ne,{"samples":lat,"noise_mask":m},1.)[0]
            r=Image.fromarray((vae.decode(o["samples"])[0].clamp(0,1).cpu().numpy()*255).round().astype(np.uint8)); e=np.abs(np.asarray(r,float)-x)[~b].mean()
            f=os.path.join(cwd,v["ra"].format(seed=s)); he=x[~b].mean(0)/np.asarray(r,float)[~b].mean(0); Image.fromarray((np.asarray(r,float)*he).clip(0,255).astype(np.uint8)).save(f)   # lay thang anh giai ma, chi can mau: ghep lai voi goc se lo duong vien; print(v["ra"].format(seed=s),round(time.time()-t),"s, lech ngoai vung",round(e,1),flush=True)
