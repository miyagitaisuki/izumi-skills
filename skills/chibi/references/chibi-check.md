# Script đo tỉ lệ và lớp

Chạy qua bộ chạy của blender-skills nên kết quả là một dòng JSON có `pass`, và `--require-pass` trả mã 3 khi rớt. Repo không nhận file `.py` mới, nên script nằm trong tài liệu này và được tách ra thư mục tạm khi dùng:

```bash
sed -n '/^```python$/,/^```$/p' .claude/skills/chibi/references/chibi-check.md | sed '1d;$d' > "$TMP_DIR/chibi_check.py"
python $BS/blender-core/scripts/run_in_blender.py --blend hana.blend --require-pass "$TMP_DIR/chibi_check.py" -- casual
```

Tham số cuối là tên trang phục (`Outfit_casual`). Mọi số dài chia cho `D` = đỉnh tóc − cằm.

```python
import bpy, json, sys

outfit = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "casual"
M = {o.name.lower(): o for o in bpy.data.objects if o.type == "MESH"}
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
fail, val = [], {}
ARM = ("arm", "hand", "index", "middle", "rest", "thumb", "shoulder")


def pts(o):  # toa do nghi (Basis), khong tinh morph
    return [o.matrix_world @ v.co for v in o.data.vertices]


def width(o, z, body_only=False):  # be ngang tai do cao z, cat theo canh
    P, G, w = pts(o), {g.index: g.name.lower() for g in o.vertex_groups}, 0
    arms = [sum(g.weight for g in v.groups if any(k in G[g.group] for k in ARM)) for v in o.data.vertices]
    for e in o.data.edges:
        a, b = e.vertices
        p, q = P[a], P[b]
        if p.z == q.z or (p.z - z) * (q.z - z) > 0 or (body_only and max(arms[a], arms[b]) > .35):
            continue
        w = max(w, abs(p.x + (q.x - p.x) * (z - p.z) / (q.z - p.z)))
    return 2 * w


def check(name, x, lo, hi):
    ok = x is not None and lo <= x <= hi
    val[name] = {"do": None if x is None else round(x, 3), "khoang": [lo, hi], "dat": ok}
    if not ok:
        fail.append(name)


face = M.get("face") or M.get("face_eyes_open")
hair, fit = M["hair"], M["outfit_" + outfit]
top, chin = max(p.z for p in pts(hair)), min(p.z for p in pts(face))
D = top - chin
eye = chin + .29 * D
bone = {b.name.lower(): arm.matrix_world @ b.head_local for b in arm.data.bones}
jaw = width(hair, chin)
hem = max(width(fit, bone["thigh_l"].z - k * .02 * D, True) for k in range(0, 26))

check("so_dau", top / D, 2.85, 3.05)
check("toc_ngang_mat", width(hair, eye) / D, 1.15, 1.40)
check("toc_ngang_cam", jaw / D, 1.45, 1.80)
check("mat_ngang", max(abs(p.x) for p in pts(face)) * 2 / D, .68, .80)
check("vai_tren_toc", width(fit, bone["upperarm_l"].z) / jaw, .30, .60)
check("gau_vay_tren_toc", hem / jaw, .30, .85)
check("hong_cao", bone["thigh_l"].z / top, .35, .39)
iris = M.get("iris")
if iris:
    X = [abs(p.x) for p in pts(iris)]
    check("khoang_cach_trong", (min(X) + max(X)) / D, .32, .39)
else:
    check("khoang_cach_trong", None, .32, .39)

NAMES = {o.name for o in bpy.data.objects if o.type == "MESH"}
CORE = ["Body", "Face", "Hair", "EyeWhite", "Iris", "EyeMouth", "Eyebrow"]
KEYS = {"Face": "blinkL blinkR smileL smileR wide a i u e o happy flat shy", "Eyebrow": "browUp browSad"}
KEYS["EyeMouth"] = KEYS["Face"]
layers = ["thieu lop " + n for n in CORE if n not in NAMES]
layers += ["ten la " + n for n in sorted(NAMES - set(CORE)) if not n.startswith(("Outfit_", "Accessory_"))]
for n, keys in KEYS.items():
    if n in NAMES:
        sk = bpy.data.objects[n].data.shape_keys
        have = {k.name: k.value for k in sk.key_blocks[1:]} if sk else {}
        layers += [f"{n} thieu morph {k}" for k in keys.split() if k not in have]
        on = [k for k, v in have.items() if v]
        layers += [f"{n}: morph dang bat khi nghi: {' '.join(on)}"] if on else []
need = "hips spine chest neck head bangs " + " ".join(
    f"{b}_{s}" for s in "lr" for b in "shoulder upperarm forearm hand thigh shin foot toe thumb1 index1 middle1 rest1".split())
layers += ["thieu xuong " + b for b in need.split() if b not in bone]
layers += ["chua gan xuong " + n for n in sorted(NAMES) if not any(m.type == "ARMATURE" for m in bpy.data.objects[n].modifiers)]
worn = [o for n, o in M.items() if not n.startswith("outfit_") or o is fit]
tris = sum(len(p.vertices) - 2 for o in worn for p in o.data.polygons)
check("tam_giac", tris, 8500, 20000)
print("@@JSON@@" + json.dumps({"ok": True, "pass": not fail and not layers, "rot": fail, "lop": layers, "D": round(D, 3), "so_do": val}))
```
