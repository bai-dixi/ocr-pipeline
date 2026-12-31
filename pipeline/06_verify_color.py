# -*- coding: utf-8 -*-
import os, json, re
import numpy as np
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("OCR_CAP_DIR", os.path.join(BASE, "capture"))
new = json.load(open(os.path.join(OUT, "new.json"), encoding="utf-8"))

def toks_of(i):
    p = os.path.join(OUT, f"r{i:02d}.txt")
    out = []
    for line in open(p, encoding="utf-8"):
        parts = line.rstrip("\n").split("\t")
        if len(parts) != 2: continue
        try: x,y,w,h = [int(v) for v in parts[1].split(",")]
        except Exception: continue
        out.append({"t": parts[0].strip(), "x": x, "y": y, "w": w, "h": h})
    return out

def check(gain, rounds):
    best = None
    for i in rounds:
        tk = toks_of(i)
        for t in tk:
            if t["t"].replace(" ","") == gain and 350 <= t["x"] < 545:
                img = Image.open(os.path.join(OUT, f"r{i:02d}.png")).convert("RGB")
                crop = np.asarray(img.crop((t["x"], t["y"], t["x"]+t["w"], t["y"]+t["h"])), dtype=np.float32)
                r, g, b = crop[:,:,0], crop[:,:,1], crop[:,:,2]
                # 只统计"有色像素"（非灰白背景）
                mask = (np.abs(r-g) > 25) | (np.abs(g-b) > 25) | (r < 120) | (g < 120) | (b < 120)
                if mask.sum() < 20: continue
                rr = r[mask].mean(); gg = g[mask].mean(); bb = b[mask].mean()
                if rr > gg + 15 and rr > bb + 15: return "RED", i, (rr,gg,bb)
                return "DARK", i, (rr,gg,bb)
    return None, None, None

bad = []
for rec in new:
    gain = rec["gain"]
    if gain in ("0",): continue
    import math
    sign_expect = "RED" if gain.startswith("-") else "DARK"
    got, rd, rgb = check(gain, range(0, 27))
    ok = (got == sign_expect)
    if not ok:
        bad.append((gain, rec["time"], got, sign_expect, rd, rgb))
print("校验", len(new), "条，异常", len(bad))
for b in bad: print("  !!!", b)
