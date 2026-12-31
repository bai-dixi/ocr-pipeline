# -*- coding: utf-8 -*-
import os, re, sys
import numpy as np
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("OCR_CAP_DIR", os.path.join(BASE, "capture"))
TIME_RE = re.compile(r"^(\d{2}-\d{2})\s*(\d{2}:\d{2})$")

def toks_of(i):
    p = os.path.join(OUT, f"r{i:02d}.txt")
    if not os.path.exists(p): return []
    out = []
    for line in open(p, encoding="utf-8"):
        parts = line.rstrip("\n").split("\t")
        if len(parts) != 2: continue
        try: x,y,w,h = [int(v) for v in parts[1].split(",")]
        except Exception: continue
        out.append({"t": parts[0].strip(), "x": x, "y": y, "w": w, "h": h})
    return out

def find_time_crop(target_gain, rounds):
    """返回 [(round, time_txt, np_gray_img)]"""
    res = []
    for i in rounds:
        img = Image.open(os.path.join(OUT, f"r{i:02d}.png")).convert("RGB")
        tk = toks_of(i)
        heads = sorted([t for t in tk if "撤离" in t["t"] and ("成功" in t["t"] or "失败" in t["t"])], key=lambda t: t["y"])
        for t in tk:
            if target_gain in t["t"] and 350 <= t["x"] < 545:
                cand = [h for h in heads if -35 <= t["y"]-h["y"] <= 40]
                if not cand: continue
                y0 = cand[0]["y"]
                tmt = [x for x in tk if TIME_RE.match(x["t"].replace(" ","")) and -35 <= x["y"]-y0 <= 90]
                if not tmt: continue
                tt = min(tmt, key=lambda x: abs(x["y"]-y0-57))
                crop = img.crop((tt["x"], tt["y"], tt["x"]+tt["w"], tt["y"]+tt["h"])).convert("L")
                res.append((i, tt["t"], np.asarray(crop.resize((160,24), Image.LANCZOS), dtype=np.float32)))
                break
    return res

pairs = [
    ("-123,736", [4,5,6]),
    ("16,095", [9,10,11]),
    ("-329,020", [21,22,23,24]),
    ("-530,180", [22,23,24]),
    ("-2,329", []),
]
for gain, rounds in pairs:
    if not rounds: continue
    if gain == "-2,329": continue
    items = find_time_crop(gain, rounds)
    print(f"\n=== {gain} ===")
    for i,t,_ in items: print(f"  r{i:02d} {t}")
    for a in range(len(items)):
        for b in range(a+1, len(items)):
            d = np.abs(items[a][2]-items[b][2]).mean()
            print(f"  r{items[a][0]:02d} vs r{items[b][0]:02d}: {d:.3f}")
