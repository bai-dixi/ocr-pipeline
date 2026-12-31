# -*- coding: utf-8 -*-
import json, csv, os
from collections import defaultdict, Counter

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("OCR_CAP_DIR", os.path.join(BASE, "capture"))
allr = json.load(open(os.path.join(OUT, "parsed.json"), encoding="utf-8"))
rows = []
for rr in allr:
    for r in rr["rows"]:
        r = dict(r); r["round"] = rr["round"]; rows.append(r)

# 时间统一修正（经像素+目视确认）
TIMEFIX = {
    ("-123,736", "10-28 20:28"): "10-28 20:26",
    ("-329,020", "10-22 01:28"): "10-22 01:26",
    ("-530,180", "10-22 01:16"): "10-22 01:18",
}
KILLFIX = {"-2,835,009": "10"}   # 放大目视确认

groups = defaultdict(list)
for r in rows:
    if not r["gain"]: continue
    if r["time"]:
        r["time"] = TIMEFIX.get((r["gain"], r["time"]), r["time"])
    groups[r["gain"]].append(r)

# 无时间的行按 gain 唯一归属
for gain, v in groups.items():
    ts = set(x["time"] for x in v if x["time"])
    if len(ts) == 1:
        only = ts.pop()
        for x in v:
            if not x["time"]: x["time"] = only

def vote(vals):
    c = Counter([v for v in vals if v])
    return c.most_common(1)[0][0] if c else None

final = []
for gain, v in groups.items():
    v = [x for x in v if x["time"]]
    if not v: 
        print("!! 无时间:", gain); continue
    t = vote([x["time"] for x in v])
    rec = {
        "time": t, "gain": gain,
        "res": vote([x["res"] for x in v]),
        "map": vote([x["map"] for x in v]),
        "op": vote([x["op"] for x in v]),
        "kill": KILLFIX.get(gain, vote([x["kill"] for x in v])),
        "tag": vote([x["tag"] for x in v]),
        "n": len(v),
    }
    final.append(rec)

# 只保留 10-22 之后（主表末条 10-21 17:11）
def order_key(r):
    d, t = r["time"].split()
    mm, dd = d.split("-")
    return (int(mm), int(dd), t)

final.sort(key=order_key)
new = [r for r in final if order_key(r) > (10, 21, "17:11")]
print("合并总数", len(final), " 新增(10-21 17:11 之后)", len(new))
print("日期为空:", [r for r in final if not r["map"]])
for r in new:
    print(f'{r["time"]} {r["res"]} {r["gain"]:>12} k={r["kill"]} {r["map"]} | {r["op"]} | {r["tag"]}')
json.dump(new, open(os.path.join(OUT, "new.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
