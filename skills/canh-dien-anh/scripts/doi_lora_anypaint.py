"""Doi ten khoa LoRA AnyPaint goc (yijunwang2/moss-anypaint) sang kieu ComfyUI doc duoc.
doi_lora_anypaint.py moss_anypaint_rank32.safetensors <ComfyUI>/models/loras/moss_anypaint_rank32_comfy.safetensors"""
import sys
from safetensors.torch import load_file,save_file
save_file({"diffusion_model."+k.replace(".default.weight",".weight"):v.contiguous() for k,v in load_file(sys.argv[1]).items()},sys.argv[2],metadata={"source":"yijunwang2/moss-anypaint","license":"apache-2.0"})
