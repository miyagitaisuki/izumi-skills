import numpy as np,subprocess,sys
from PIL import Image,ImageFilter
P=lambda t:Image.open(f"public/{t}.png").convert("RGBA")
O=(560,1215,990,1536); m=Image.new("L",P("B-d").size,0); m.paste(255,O); m=m.filter(ImageFilter.GaussianBlur(14)); tron=lambda a,b:Image.composite(b,a,m)
tron(P("B-d"),P("B-c")).save("public/B-tay.png")
subprocess.run([sys.executable,"chuyen.py","2","B-d-tit:B-d-he","B-d-he:B-d"],check=True); subprocess.run([sys.executable,"chuyen.py","5","B-tay:B-d"],check=True)
for i,t in enumerate(["B-d-tit__B-d-he_1","B-d-tit__B-d-he_2","B-d-he","B-d-he__B-d_1","B-d-he__B-d_2"],1): tron(P(t),P(f"B-tay__B-d_{i}")).save(f"public/B-t__B-d_{i}.png",compress_level=3)
tron(P("B-d-tit"),P("B-c")).save("public/B-t.png")
