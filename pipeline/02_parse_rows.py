# -*- coding: utf-8 -*-
"""② 解析：按界面坐标分带，从 OCR bbox 结果提取 时间 / 结果 / 净收益 / 击杀 / 地图 / 干员 / 标签
环境变量: OCR_CAP_DIR（默认 ./capture）、OCR_ROUNDS（默认 27）"""
import os, re, json

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("OCR_CAP_DIR", os.path.join(BASE, "capture"))
TIME_RE = re.compile(r"^(\d{2}-\d{2})\s*(\d{2}:\d{2})$")
NUM_RE = re.compile(r"^-?[\d,]+$")
GARBAGE = {"×","[","]",">","p","√","®","©","①","②","③","④","”","|","-","*","。","()","《",")","(","斤","带","次","2","9","39","0"}
NAV = {"爆破","工具","首页","攻略","我的"}

def load(i):
    p = os.path.join(OUT, f"r{i:02d}.txt")
    if not os.path.exists(p): return []
    toks = []
    for line in open(p, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line.strip(): continue
        for chunk in line.split("\t"):
            pass
        parts = line.split("\t")
        if len(parts) != 2: continue
        txt, box = parts[0].strip(), parts[1]
        try: x,y,w,h = [int(v) for v in box.split(",")]
        except Exception: continue
        toks.append({"t": txt, "x": x, "y": y, "w": w, "h": h})
    return toks

def parse_round(i):
    toks = load(i)
    heads = sorted([t for t in toks if "撤离" in t["t"] and ("成功" in t["t"] or "失败" in t["t"])], key=lambda t: t["y"])
    out = []
    for h in heads:
        y0, op_y = h["y"], h["y"]
        rec = {"res": "撤离成功" if "成功" in h["t"] else "撤离失败", "y0": y0,
               "time": None, "gain": None, "kill": None, "map": None, "op": None, "tags": []}
        for t in toks:
            dy = t["y"] - y0; txt = t["t"]; x = t["x"]
            if not (-35 <= dy <= 90): continue
            if txt in NAV: continue
            m = TIME_RE.match(txt.replace(" ", ""))
            if m and rec["time"] is None and 42 <= dy <= 90:
                rec["time"] = m.group(1)+" "+m.group(2); continue
            if rec["map"] is None and 20 <= dy <= 55 and x < 350 and ("地带" in txt or "AZ" in txt or "监狱" in txt or "大坝" in txt):
                rec["map"] = re.sub(r"^烽?火?地[带带]?\|?", "", txt).replace("|",""); continue
            if rec["gain"] is None and NUM_RE.match(txt) and 355 <= x < 545 and -35 <= dy <= 32:
                rec["gain"] = txt; continue
            if rec["kill"] is None and txt.lstrip("-").isdigit() and 545 <= x <= 625 and -35 <= dy <= 32:
                rec["kill"] = txt; continue
            if rec["op"] is None and 235 <= x <= 350 and -20 <= dy <= 30 and not NUM_RE.match(txt) and txt not in GARBAGE:
                rec["op"] = txt; continue
            if x > 350 and dy >= 40 and dy <= 90 and txt not in GARBAGE:
                rec["tags"].append((t["y"], txt))
        rec["tags"].sort()
        rec["tag"] = " ".join([v for _, v in rec["tags"]])
        out.append(rec)
    return out

allr = []
for i in range(0, int(os.environ.get("OCR_ROUNDS", "27"))):
    rs = parse_round(i)
    allr.append({"round": i, "rows": [{k:v for k,v in r.items() if k!="tags"} for r in rs]})
json.dump(allr, open(os.path.join(OUT, "parsed.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

for rr in allr:
    print(f"--- r{rr['round']:02d} : {len(rr['rows'])}")
    for r in rr["rows"]:
        print(f'   {r["time"]} {r["res"]} {r["gain"]} k={r["kill"]} {r["map"]} | {r["op"]} | {r["tag"]}')
