# -*- coding: utf-8 -*-
import json, re, os
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("OCR_CAP_DIR", os.path.join(BASE, "capture"))
allr = json.load(open(os.path.join(OUT, "parsed.json"), encoding="utf-8"))
rows = []
for rr in allr:
    for r in rr["rows"]:
        r = dict(r); r["round"] = rr["round"]; rows.append(r)

def gkey(r): return (r["time"], r["gain"])
# 1) 有时间的先建库
known = {}
for r in rows:
    if r["time"] and r["gain"]:
        known.setdefault((r["time"], r["gain"]), []).append(r)
# 2) 无时间的尝试按 gain+map+op 匹配
for r in rows:
    if r["time"] is None and r["gain"]:
        cands = [k for k,v in known.items() if k[1] == r["gain"] and any(x["map"]==r["map"] and x["op"]==r["op"] for x in v)]
        if len(cands) == 1:
            r["time"] = cands[0][0]

# 3) 按 (time,gain) 聚合，字段取"多数票"，击杀取非空众数
groups = defaultdict(list)
for r in rows:
    if not r["time"] or not r["gain"]: continue
    groups[(r["time"], r["gain"])].append(r)

def vote(vals):
    c = defaultdict(int)
    for v in vals:
        if v: c[v] += 1
    if not c: return None
    return max(c.items(), key=lambda kv: kv[1])[0]

merged = []
for k, v in groups.items():
    rec = {
        "time": k[0], "gain": k[1],
        "res": vote([x["res"] for x in v]),
        "map": vote([x["map"] for x in v]),
        "op": vote([x["op"] for x in v]),
        "kill": vote([x["kill"] for x in v]),
        "tag": vote([x["tag"] for x in v]),
        "n": len(v), "rounds": sorted(set(x["round"] for x in v)),
    }
    merged.append(rec)

# 4) 排序：日期(月-日 倒序) + 时间倒序
def skey(r):
    d, t = r["time"].split()
    return (d, t)
merged.sort(key=skey, reverse=True)
print("total merged", len(merged))
miss = [m for m in merged if not m["map"] or not m["kill"]]
print("缺字段", len(miss))
for m in merged:
    print(f'{m["time"]} {m["res"]} {m["gain"]:>12} k={m["kill"]} {m["map"]} | {m["op"]} | {m["tag"]}  (n={m["n"]})')
json.dump(merged, open(os.path.join(OUT, "merged.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
