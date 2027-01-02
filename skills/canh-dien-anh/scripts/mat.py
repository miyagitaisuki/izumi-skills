"""Ve cac nac mat va mieng tren CUNG mot khuon mat (toc, da, vien mat giu nguyen) de doi net mat khong bi chong hinh.
mat.py <ten public> <nac.json> <nac> <seed>...   -> goc/<ten>-<nac>-<seed>.png (o can mat 1024x1024)
mat.py <ten public> <nac.json> <nac> --dan <seed>  -> public/<ten>-<nac>.png
nac.json: {"ai":"izumi","o":[x0,y0,x1,y1] o vuong quanh mat tren anh public, "vung":{"mat":[[oval]..],"mieng":[[oval]..]} toa do anh public,
 "nac":{"tit":{"ve":["mat","mieng"],"ta":"..."}}}"""
import sys,json,time,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from chung import *
ten,f,nac=sys.argv[1:4]; J=json.load(open(f,encoding="utf-8")); o=J["o"]; N=J["nac"][nac]; co=o[2]-o[0]; k=1024/co
goc=Image.open(f"public/{ten}.png").convert("RGBA"); nen=Image.new("RGBA",goc.size,(214,190,140,255)); nen.alpha_composite(goc); im=nen.convert("RGB").crop(o).resize((1024,1024),Image.LANCZOS)
M=Image.new("L",(1024,1024),0); d=ImageDraw.Draw(M); [d.ellipse([(b[0]-o[0])*k,(b[1]-o[1])*k,(b[2]-o[0])*k,(b[3]-o[1])*k],fill=255) for v in N["ve"] for b in J["vung"][v]]
if sys.argv[4]=="--dan":
    r=Image.open(f"goc/{ten}-{nac}-{sys.argv[5]}.png"); x=np.asarray(im,float); y=np.asarray(r,float); m=np.asarray(M)>0
    r=Image.composite(r,im,M.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(7))).resize((co,co),Image.LANCZOS); g=np.asarray(goc).copy(); m=np.asarray(M.resize((co,co)).filter(ImageFilter.MaxFilter(9)))>0
    c=g[o[1]:o[3],o[0]:o[2]]; c[m,:3]=np.asarray(r)[m]; Image.fromarray(g,"RGBA").save(f"public/{ten}-{nac}.png"); sys.exit()
pr={"summary":{"meta":["anime illustration","close-up portrait"],"canvas":"single","caption":"Close-up of a young woman's face, three-quarter view, warm afternoon light."+NET},"items":[{"label":"person","caption":", ".join([NV[J["ai"]][1],NV[J["ai"]][2],N["ta"]]),"bbox":[-512,-512,512,512]}],"bbox_coord_space":"abs_centralized","bbox_format":"yxyx"}
g=nen_mau(); g["10"]=n("LoraLoaderModelOnly",model=["1",0],lora_name=NV[J["ai"]][0],strength_model=.7); g["4"]=n("CLIPTextEncode",clip=["2",0],text=json.dumps(pr)); g["5"]=n("CLIPTextEncode",clip=["2",0],text=XAU+", "+N.get("am",""))
g["20"]=n("LoadImage",image=up(im,"cda_goc.png")); g["21"]=n("LoadImageMask",image=up(M.convert("RGB"),"cda_vung.png"),channel="red"); g["22"]=n("VAEEncode",pixels=["20",0],vae=["3",0]); g["6"]=n("SetLatentNoiseMask",samples=["22",0],mask=["21",0])
for s in map(int,sys.argv[4:]):
    t=time.time(); g["7"]=n("KSampler",model=["10",0],positive=["4",0],negative=["5",0],latent_image=["6",0],seed=s,steps=30,cfg=4.,sampler_name="er_sde",scheduler="simple",denoise=N.get("kh",.95)); g["8"]=n("VAEDecode",samples=["7",0],vae=["3",0]); g["9"]=n("SaveImage",images=["8",0],filename_prefix="cda_mat")
    r=chay(g); Image.composite(r,im,M.filter(ImageFilter.GaussianBlur(6))).save(f"goc/{ten}-{nac}-{s}.png"); print(nac,s,round(time.time()-t),"s",flush=True)
