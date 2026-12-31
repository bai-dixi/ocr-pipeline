# -*- coding: utf-8 -*-
import json, csv, os
CAP_DIR = os.environ.get("OCR_CAP_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "capture"))
new = json.load(open(os.path.join(CAP_DIR, "new.json"), encoding="utf-8"))
# 剔除 OCR 碎片（gain=0 且与同刻同干员的正记录重合）
frag = [r for r in new if r["gain"] == "0"]
clean = [r for r in new if r["gain"] != "0"]
print("剔除碎片", len(frag), [ (r["time"], r["op"]) for r in frag ])
print("实际新增", len(clean))

OUT = os.environ.get("OCR_CSV", os.path.join(os.path.dirname(os.path.abspath(__file__)), "batch.csv"))
with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["日期","时间","结果","净收益(万)","地图","队伍","备注","击杀"])
    for r in clean:
        d, t = r["time"].split()
        gain = round(int(r["gain"].replace(",","")) / 10000, 2)
        note = r["op"] or ""
        if r["tag"]:
            note = (note + " " + r["tag"]).strip()
        w.writerow([d, t, r["res"], gain, r["map"], "未知", note, r["kill"] or 0])
print("写入", OUT)

tot = sum(round(int(r["gain"].replace(",",""))/10000, 2) for r in clean)
win = sum(1 for r in clean if int(r["gain"].replace(",","")) > 0)
succ = sum(1 for r in clean if r["res"] == "撤离成功")
print(f"合计净收益 {tot:.2f} 万 | 盈利局 {win}/{len(clean)} = {win/len(clean)*100:.1f}% | 撤离成功 {succ}/{len(clean)}")
from collections import Counter
print("日期分布:", dict(Counter(r["time"].split()[0] for r in clean)))
print("地图分布:", dict(Counter(r["map"] for r in clean)))
print("干员分布:", dict(Counter(r["op"] for r in clean)))
