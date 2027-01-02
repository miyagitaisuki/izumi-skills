"""Hinh trung gian giua hai tu the de doi mat, doi tay muot, khong lo hai khuon mat.
chuyen.py <so hinh> <tu>:<den> ...   doc public/<ten>.png (RGBA cung khung), ghi public/<tu>__<den>_<i>.png
Dong quang hoc lo phan dich nho. Mat nham->mo, doi dang: khai diem neo trong neo.json
  diem [x,y -> x,y] (lay o anh tu, anh den); tam [x,y,ban kinh] gioi han vung; khoa = diem dung yen;
  tay {hop, khop, tu (do), ngan} = canh tay chi co o anh den, xoay len quanh khop thay vi hien mo."""
import sys,json,os,cv2,numpy as np
from scipy.interpolate import RBFInterpolator
N=int(sys.argv[1]); cv2.setNumThreads(6); NEO=json.load(open("neo.json",encoding="utf-8")) if os.path.exists("neo.json") else {}
doc=lambda t:cv2.imread(f"public/{t}.png",-1).astype(np.float32)
def nhan(x): a=x[...,3:]/255; return np.dstack([x[...,:3]*a,x[...,3]])
def xam(x,k): y=cv2.resize(x,k,interpolation=cv2.INTER_AREA); return cv2.cvtColor((y[...,:3]+110*(1-y[...,3:]/255)).clip(0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY)
def luong(a,b): d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(1); return cv2.GaussianBlur(d.calc(a,b,None),(0,0),5)
def keo(x,dx,dy): return cv2.remap(x,GX+dx,GY+dy,cv2.INTER_LINEAR)
def truong(tu,den,v):                 # do dich tai moi diem cua anh "tu"
    p,q=np.array(tu,float),np.array(den,float); bien=[[x,y] for x in np.linspace(0,W,7) for y in(0,H)]+[[x,y] for y in np.linspace(0,H,5)[1:-1] for x in(0,W)]
    if "tam" in v: x,y,r=v["tam"]; bien=[[x+r*np.cos(a),y+r*np.sin(a)] for a in np.linspace(0,2*np.pi,24,endpoint=False)]
    bien+=v.get("khoa",[]); p=np.vstack([p,bien]); d=np.vstack([q-p[:len(q)],np.zeros((len(bien),2))]); b=16
    yy,xx=np.mgrid[0:H:b,0:W:b]; f=RBFInterpolator(p,d,kernel="thin_plate_spline",smoothing=1)(np.c_[xx.ravel(),yy.ravel()]).reshape(*xx.shape,2).astype(np.float32)
    f=cv2.resize(f,(W,H),interpolation=cv2.INTER_CUBIC)
    if "tam" in v: x,y,r=v["tam"]; f*=np.clip((r-np.hypot(GX-x,GY-y))/(r*.25),0,1)[...,None]
    return f
for c in sys.argv[2:]:
    ta,tb=c.split(":"); A,B=nhan(doc(ta)),nhan(doc(tb)); H,W=A.shape[:2]; assert B.shape==A.shape,(A.shape,B.shape); GY,GX=np.mgrid[0:H,0:W].astype(np.float32); k=(W//3,H//3); v=NEO.get(c,{}); tay=v.get("tay"); cuoi=B
    if tay:
        x0,y0,x1,y1=tay["hop"]; m=np.zeros((H,W),np.float32); m[y0:y1,x0:x1]=1; sang=B[...,:3].max(-1)/np.maximum(B[...,3]/255,1e-3); toc=cv2.morphologyEx(((sang<70)&(B[...,3]>60)).astype(np.uint8),cv2.MORPH_OPEN,np.ones((21,21)))
        n,L,st,_=cv2.connectedComponentsWithStats((toc*(GX<1540)).astype(np.uint8)); to=1+st[1:,4].argmax(); m*=1-cv2.dilate((L==to).astype(np.uint8),np.ones((7,7))); T=B*m[...,None]; B=B*(1-m[...,None])
    if v.get("diem"):
        d=np.array(v["diem"],float); fab,fba=truong(d[:,:2],d[:,2:],v),truong(d[:,2:],d[:,:2],v)
    else: ga,gb=xam(A,k),xam(B,k); fab,fba=(cv2.resize(f,(W,H))*(W/k[0]) for f in(luong(ga,gb),luong(gb,ga)))
    for i in range(1,N+1):
        t=i/(N+1); t=t*t*(3-2*t); w=np.clip((t-.5)*1.8+.5,0,1)       # hinh di chuyen deu, tron nhanh o giua
        r=keo(A,-t*fab[...,0],-t*fab[...,1])*(1-w)+keo(B,-(1-t)*fba[...,0],-(1-t)*fba[...,1])*w
        if tay:
            x,y=tay["khop"]; s=tay["ngan"]+(1-tay["ngan"])*t; dai=np.hypot(*np.subtract(tay["khop"],[(x0+x1)/2,np.flatnonzero(T[...,3].max(1)>9)[0]])); s=min(s,(W-25-x)/max(dai*np.sin(np.radians(min(tay["tu"]*(1-t),90)))+dai*.06,1)); M=cv2.getRotationMatrix2D((x,y),-tay["tu"]*(1-t),s); q=cv2.warpAffine(T,M,(W,H))*min(1,i/(N*.25)); r=r+q*(1-r[...,3:]/255)
        al=r[...,3:]; cv2.imwrite(f"public/{ta}__{tb}_{i}.png",np.dstack([r[...,:3]/np.maximum(al/255,1e-3),al]).clip(0,255).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,3])
    print(c,"dich",round(float(np.abs(fab).max())),"px",flush=True)
