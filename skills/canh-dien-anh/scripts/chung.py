"""Ham dung chung: goi ComfyUI :8188, mo ta nhan vat, tach nguoi, phong 2x."""
import io,json,sys,time,uuid,urllib.request as u,urllib.parse as q
from PIL import Image
B="http://127.0.0.1:8188"
NV={ # fumi: ban epoch 2/4
"fumi":("fumi_mossyume_v02-000002.safetensors","fumi_char, a young Japanese man, short black messy layered hair, warm brown eyes, slim build","wearing an unbuttoned olive green jacket over a white t-shirt"),
# ma -> (file LoRA, mo ta; quan ao co the thay bang khoa "do" trong canh.json)
"hana":("hana_mossyume_v02.safetensors","hana_char, a young Japanese woman with very long straight dark brown-black hair, soft bangs over the forehead, long sidelocks, warm brown eyes, light pink blush, a pink cherry blossom hair ornament with small green leaves on the right side of the picture, a soft round face with a small rounded chin","wearing a cream collared blouse with a dusty pink ribbon bow"),
"izumi":("izumi_mossyume_v02.safetensors","izumi_char, a young Japanese woman with short wavy chestnut-brown hair to the chin, soft airy bangs over the forehead, amber-brown eyes, light pink blush, a soft round face with a small rounded chin, fair peach-pink skin","wearing a navy suit jacket, a white shirt and a blue striped tie")}
NET=" Even soft neutral light, soft painterly shading, fine hair strands, luminous eyes, clean delicate lineart, natural colours."
XAU="nsfw, chibi, text, letters, extra people, duplicate character, bad hands, extra fingers, third arm, distorted face, looking out of the window, violet, jpeg artifact, watermark"
def n(c,**i): return {"class_type":c,"inputs":i}
def up(im,name):
    b=io.BytesIO(); im.save(b,"PNG"); bd=uuid.uuid4().hex
    d=(f'--{bd}\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n--{bd}\r\nContent-Disposition: form-data; name="image"; filename="{name}"\r\nContent-Type: image/png\r\n\r\n').encode()+b.getvalue()+f"\r\n--{bd}--\r\n".encode()
    return json.load(u.urlopen(u.Request(B+"/upload/image",d,{"Content-Type":"multipart/form-data; boundary="+bd})))["name"]
def chay(g,out="9"):
    r=json.load(u.urlopen(u.Request(B+"/prompt",json.dumps({"prompt":g}).encode(),{"Content-Type":"application/json"})))["prompt_id"]
    while True:
        h=json.load(u.urlopen(B+"/history/"+r))
        if r in h: break
        time.sleep(.5)
    o=h[r]["outputs"].get(out)
    if not o: sys.exit("ComfyUI loi: "+json.dumps(h[r]["status"])[:1500])
    return Image.open(io.BytesIO(u.urlopen(B+"/view?"+q.urlencode(o["images"][0])).read())).convert("RGB")
def nguoi(im):   # mat na nguoi (BiRefNet), trang = nguoi
    return chay({"1":n("LoadBackgroundRemovalModel",bg_removal_name="birefnet.safetensors"),"2":n("LoadImage",image=up(im,"cda_tach.png")),"3":n("RemoveBackground",bg_removal_model=["1",0],image=["2",0]),"4":n("MaskToImage",mask=["3",0]),"9":n("SaveImage",images=["4",0],filename_prefix="cda_mask")}).convert("L")
def phong(im):   # 2x, Real-ESRGAN anime
    return chay({"1":n("LoadImage",image=up(im,"cda_phong.png")),"2":n("UpscaleModelLoader",model_name="RealESRGAN_x4plus_anime_6B.pth"),"3":n("ImageUpscaleWithModel",upscale_model=["2",0],image=["1",0]),"4":n("ImageScaleBy",image=["3",0],upscale_method="area",scale_by=.5),"9":n("SaveImage",images=["4",0],filename_prefix="cda_phong")})
def nen_mau():   # model, clip, vae
    return {"1":n("UNETLoader",unet_name="MossYume_v02_int8_convrot.safetensors",weight_dtype="default"),"2":n("CLIPLoader",clip_name="qwen3.5_9b_w4a8_gptq.safetensors",type="moss_image",device="default"),"3":n("VAELoader",vae_name="flux2-vae.safetensors")}
