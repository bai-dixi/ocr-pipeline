# -*- coding: utf-8 -*-
import os, json
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("OCR_CAP_DIR", os.path.join(BASE, "capture"))
allr = json.load(open(os.path.join(OUT, "parsed.json"), encoding="utf-8"))
seqs = []
for rr in allr:
    ts = [r["time"] for r in rr["rows"] if r["time"]]
    sel = [r for r in rr["rows"] if r["time"]]
    sel.sort(key=lambda r: (r["time"].split()[0], r["time"].split()[1]))
    seqs.append((rr["round"], [r["time"] for r in sel]))
print("轮次\t条数\t最早\t最新")
for i, ts in seqs:
    if not ts: print(f"r{i:02d}\t0\t-\t-"); continue
    print(f"r{i:02d}\t{len(ts)}\t{ts[0]}\t{ts[-1]}")
print("\n=== 相邻轮次重叠 ===")
for k in range(1, len(seqs)):
    a, b = set(seqs[k-1][1]), set(seqs[k][1])
    inter = a & b
    status = "OK" if inter else "!!! 断层"
    print(f"r{seqs[k-1][0]:02d}->r{seqs[k][0]:02d}  重叠 {len(inter)}  {status}")
    if not inter:
        print("   A尾:", seqs[k-1][1][-3:], " B头:", seqs[k][1][:3])
