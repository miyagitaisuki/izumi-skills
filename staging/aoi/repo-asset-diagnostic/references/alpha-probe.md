# Alpha softness probe (read-only)

Reusable PIL snippet to classify sprite alpha as hard binary vs soft anti-aliased.

```python
from PIL import Image
import os

def alpha_stats(path):
    with Image.open(path) as im:
        if "A" not in im.getbands():
            return {"mode": im.mode, "size": im.size, "soft": 0, "a0": 0.0, "a255": 0.0, "has_alpha": False}
        h = im.getchannel("A").histogram()
        total = im.width * im.height
        soft = sum(h[1:255])
        return {
            "mode": im.mode,
            "size": f"{im.width}x{im.height}",
            "soft": soft,
            "soft_pct": soft / total,
            "a0": h[0] / total,
            "a255": h[255] / total,
            "has_alpha": True,
        }

root = r"<TARGET_DIR>"
for dp, _, fns in os.walk(root):
    for f in sorted(fns):
        if f.lower().endswith((".png", ".webp")):
            p = os.path.join(dp, f)
            try:
                s = alpha_stats(p)
                print(f"{p} {s['size']} {s['mode']} soft={s['soft']} ({s['soft_pct']:.3%}) a0={s['a0']:.1%} a255={s['a255']:.1%}")
            except Exception as e:
                print(f"{p} ERR {e}")
```

Run from the repo scratch dir, pointing `root` at `public/izumi-vn/` or any sprite folder. Compare `.png` vs `.webp` of the same base name to confirm whether WebP preserved alpha softness.

