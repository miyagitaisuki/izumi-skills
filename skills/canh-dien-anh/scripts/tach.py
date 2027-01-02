"""Tach tam goc thanh lop cung khung (phong 2x).
tach.py <goc> <x0,y0,x1,y1 o cua lung tien canh, hoac -> <x,y mot diem tren nguoi chinh> <tu the>...
Doc goc/<goc>.png, goc/<goc>-<tu the>.png -> public/<goc>-<tu the>.png, public/<goc>-lung.png, goc/vung-<goc>.png (vung can bu nen)"""
import sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
from chung import nguoi,phong
g,o,d=sys.argv[1:4]; cx,cy=map(int,d.split(",")); goc=Image.open(f"goc/{g}.png").convert("RGB"); W,H=goc.size; X=np.asarray(goc).astype(float)
def lon(m): L,_=nd.label(m>.3); z=np.bincount(L.ravel()); z[0]=0; return L==z.argmax()
def to(a): return np.asarray(Image.fromarray((a.clip(0,1)*255).astype(np.uint8)).resize((W*2,H*2),Image.LANCZOS))
lung=np.zeros((H,W)); tong=np.zeros((H,W),bool)
def lung_cua(im):
    m=np.zeros((H,W))
    if o!="-": b=tuple(map(int,o.split(","))); m[b[1]:b[3],b[0]:b[2]]=np.asarray(nguoi(im.crop(b))).astype(float)/255; m*=nd.binary_dilation(lon(m),iterations=8)
    return m
def chinh(im):
    m=np.asarray(nguoi(im)).astype(float)/255; L,_=nd.label(m>.4); i=L[cy,cx]
    if not i: z=np.bincount(L.ravel()); z[0]=0; i=z.argmax()
    k=nd.binary_dilation(L==i,iterations=5); return m*k,k
lung=lung_cua(goc); tong=(lung>.12)|chinh(goc)[1]
for k in sys.argv[4:]:
    im=Image.open(f"goc/{g}-{k}.png").convert("RGB"); x=np.asarray(im).astype(float); a,kn=chinh(im); ng=~nd.binary_dilation(kn|tong|(lung_cua(im)>.15),iterations=12); he=X[ng].mean(0)/x[ng].mean(0)
    Image.fromarray(np.dstack([(np.asarray(phong(im))*he).clip(0,255),to(a)]).astype(np.uint8),"RGBA").save(f"public/{g}-{k}.png"); print(g,k,"chinh mau",he.round(3),flush=True)
if o!="-":   # lung mo net: mau o vien lay tu ben trong toc de khong lo vien trang
    loi=nd.binary_erosion(np.pad(lung>.9,20,mode="edge"),iterations=7)[20:-20,20:-20]; ix=nd.distance_transform_edt(~loi,return_distances=False,return_indices=True); m=X[ix[0],ix[1]]; m=np.dstack([nd.gaussian_filter(m[...,i],3) for i in range(3)]); w=nd.gaussian_filter(loi.astype(float),2)[...,None]; c=X*w+m*(1-w)
    Image.fromarray(np.dstack([np.asarray(Image.fromarray(c.clip(0,255).astype(np.uint8)).resize((W*2,H*2),Image.LANCZOS)),to(nd.gaussian_filter(lung,1.5))]),"RGBA").save(f"public/{g}-lung.png")
b=nd.binary_dilation(nd.binary_fill_holes(tong),iterations=18); b=b|nd.binary_closing(np.pad(b,60,mode="edge"),iterations=30)[60:-60,60:-60]
for i in range(W):
    y=np.flatnonzero(b[:,i])
    if len(y) and y[-1]>H*.8: b[y[-1]:,i]=True
Image.fromarray((b*255).astype(np.uint8)).save(f"goc/vung-{g}.png"); print("vung can bu nen",round(b.mean(),2))
