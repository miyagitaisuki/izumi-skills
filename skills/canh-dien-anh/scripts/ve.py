"""Ve tranh theo canh.json trong thu muc lam viec.  ve.py <viec> <seed>...   -> goc/<viec>-<seed>.png
kieu goc: ve tam goc du nguoi | sua: doi tu the, mat tu tam goc (anh tham chieu) | mat: ve lai rieng o mat hoac tay.
Chon duoc seed thi chep thanh goc/<viec>.png (tam "tu" doc ten nay)."""
import sys,json,time
from PIL import Image,ImageDraw,ImageFilter
from chung import *
J=json.load(open("canh.json",encoding="utf-8")); viec=sys.argv[1]; v=J["viec"][viec]; kieu=v["kieu"]; W,H=J.get("co",[1344,768])
im=None
if kieu!="goc": im=Image.open(f"goc/{v['tu']}.png").convert("RGB"); W,H=im.size
box=lambda b:[b[1]-H//2,b[0]-W//2,b[3]-H//2,b[2]-W//2]
ds=v.get("nguoi") or [{k:v[k] for k in("ai","ta","hop","do") if k in v}]; item=[]; ai=[]
for p in ds:
    if p.get("ai"): ai.append(p["ai"]); ta=NV[p["ai"]][1]+", "+p.get("do",J.get("do",{}).get(p["ai"],NV[p["ai"]][2]))+", "+p["ta"]
    else: ta=p["ta"]
    item.append({"label":"person","caption":ta,"bbox":box(p["hop"])})
item+=[{"label":"object","caption":o["ta"],"bbox":box(o["hop"])} for o in v.get("vat",[])]
cau=v.get("canh","")+NET
if kieu=="sua": cau="Edit the reference picture. Keep the background, the camera, the other person, the clothes, the hair, the light and the colours exactly the same. Change only the pose, the hands and the face of "+v.get("nguoi_sua","the woman in sharp focus")+": "+v["ta"]+"."
pr={"summary":{"meta":["anime illustration","image edit" if kieu=="sua" else "cinematic composition"],"canvas":"single","caption":cau},"items":item,"bbox_coord_space":"abs_centralized","bbox_format":"yxyx"}
g=nen_mau(); m=["1",0]; luc=.7 if len(set(ai))<2 else .5
for i,a in enumerate(dict.fromkeys(ai)): g[f"1{i}"]=n("LoraLoaderModelOnly",model=m,lora_name=NV[a][0],strength_model=luc); m=[f"1{i}",0]
g["4"]=n("CLIPTextEncode",clip=["2",0],text=json.dumps(pr,ensure_ascii=False)); g["5"]=n("CLIPTextEncode",clip=["2",0],text=v.get("am",XAU)); duong,am,lat,kh=["4",0],["5",0],["6",0],1.
g["6"]=n("EmptyFlux2LatentImage",width=W,height=H,batch_size=1)
if im: g["20"]=n("LoadImage",image=up(im,"cda_goc.png")); g["22"]=n("VAEEncode",pixels=["20",0],vae=["3",0])
if kieu=="sua": g["23"]=n("ReferenceLatent",conditioning=["4",0],latent=["22",0]); g["24"]=n("ReferenceLatent",conditioning=["5",0],latent=["22",0]); duong,am=["23",0],["24",0]
if kieu=="mat":
    M=Image.new("L",(W,H),0); d=ImageDraw.Draw(M); [d.ellipse(b,fill=255) for b in v.get("oval",[])]; [d.rectangle(b,fill=255) for b in v.get("o",[])]
    g["21"]=n("LoadImageMask",image=up(M.convert("RGB"),"cda_vung.png"),channel="red"); g["6"]=n("SetLatentNoiseMask",samples=["22",0],mask=["21",0]); kh=.92
for s in map(int,sys.argv[2:]):
    t=time.time(); g["7"]=n("KSampler",model=m,positive=duong,negative=am,latent_image=lat,seed=s,steps=30,cfg=4.,sampler_name="er_sde",scheduler="simple",denoise=kh); g["8"]=n("VAEDecode",samples=["7",0],vae=["3",0]); g["9"]=n("SaveImage",images=["8",0],filename_prefix="cda_"+kieu)
    r=chay(g); r=Image.composite(r,im,M.filter(ImageFilter.GaussianBlur(4))) if kieu=="mat" else r; r.save(f"goc/{viec}-{s}.png"); print(viec,s,round(time.time()-t),"s",flush=True)
