# -*- coding: utf-8 -*-
"""⑨ 落库：备份原表 → 追加新记录 → 重算每日汇总 / 地图对比 → 双合计断言

环境变量: OCR_WORKBOOK / OCR_CSV / OCR_BACKUP_DIR"""
import shutil, os, csv
from datetime import datetime
from collections import defaultdict
import openpyxl
from openpyxl.styles import Font

SRC = os.environ.get("OCR_WORKBOOK", os.path.join(os.path.dirname(os.path.abspath(__file__)), "workbook.xlsx"))
BAK = os.environ.get("OCR_BACKUP_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "backup"))
CSV = os.environ.get("OCR_CSV", os.path.join(os.path.dirname(os.path.abspath(__file__)), "batch.csv"))
os.makedirs(BAK, exist_ok=True)
ts = datetime.now().strftime("%Y%m%d_%H%M%S")
bakp = os.path.join(BAK, f"workbook_before_append_{ts}.xlsx")
shutil.copy2(SRC, bakp)
print("备份:", bakp)

rows = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
print("待追加:", len(rows))

wb = openpyxl.load_workbook(SRC)
ws = wb["全部数据"]
old_max = ws.max_row
start = old_max + 1
EXPECTED_SEQ = 889
last_seq = ws.cell(old_max, 1).value
assert last_seq == EXPECTED_SEQ, f"末序号 {last_seq} != {EXPECTED_SEQ}"
assert str(ws.cell(old_max, 2).value) == "10-21", f"末日期 {ws.cell(old_max,2).value}"
print("原行数(含表头):", old_max, "-> start_row:", start)

green = Font(color="008000"); red = Font(color="C00000")
for i, r in enumerate(rows):
    rr = start + i
    ws.cell(rr, 1, EXPECTED_SEQ + 1 + i)
    ws.cell(rr, 2, r["日期"]); ws.cell(rr, 3, r["时间"]); ws.cell(rr, 4, r["结果"])
    gain = float(r["净收益(万)"])
    c = ws.cell(rr, 5, gain)
    c.font = green if gain > 0 else (red if gain < 0 else Font())
    ws.cell(rr, 6, r["地图"]); ws.cell(rr, 7, r["队伍"]); ws.cell(rr, 8, r["备注"])
    k = r["击杀"]
    ws.cell(rr, 9, int(k) if str(k).isdigit() else 0)
new_max = ws.max_row
print("已写入", start, "~", new_max, "| 新行数:", new_max, "(+%d)" % (new_max-old_max))
assert new_max - old_max == len(rows)
print("末序号:", ws.cell(new_max,1).value, "末日期:", ws.cell(new_max,2).value)

def mmdd_key(s):
    s = str(s)
    return (int(s[:2]), int(s[3:5]))

# === 每日汇总全量重算 ===
day = defaultdict(lambda: {"n":0, "w":0, "g":0.0, "maps":set()})
for r in range(2, new_max+1):
    d = ws.cell(r, 2).value
    if not d: continue
    d = str(d)
    day[d]["n"] += 1
    g = ws.cell(r, 5).value or 0
    if isinstance(g,(int,float)) and g > 0: day[d]["w"] += 1
    if isinstance(g,(int,float)): day[d]["g"] += g
    mp = ws.cell(r, 6).value
    if mp: day[d]["maps"].add(str(mp))
ws2 = wb["每日汇总"]
old_days = ws2.max_row - 1
ws2.delete_rows(2, ws2.max_row)
rr = 2
for d in sorted(day, key=mmdd_key):
    v = day[d]
    ws2.cell(rr,1,d); ws2.cell(rr,2,v["n"]); ws2.cell(rr,3,v["w"])
    ws2.cell(rr,4,f"{round(v['w']/v['n']*100)}%")
    ws2.cell(rr,5,round(v["g"],1)); ws2.cell(rr,6,round(v["g"]/v["n"],1))
    ws2.cell(rr,7,", ".join(sorted(v["maps"])))
    rr += 1
print(f"每日汇总: {old_days} 天 -> {rr-2} 天 (+{rr-2-old_days}) | 合计局数 {sum(v['n'] for v in day.values())}")
assert sum(v["n"] for v in day.values()) == new_max - 1, "每日汇总合计 != 主表局数"

# === 地图对比全量重算 ===
mp = defaultdict(lambda: {"n":0, "w":0, "g":0.0})
for r in range(2, new_max+1):
    m = ws.cell(r,6).value
    if not m: continue
    m = str(m)
    mp[m]["n"] += 1
    g = ws.cell(r,5).value or 0
    if isinstance(g,(int,float)) and g > 0: mp[m]["w"] += 1
    if isinstance(g,(int,float)): mp[m]["g"] += g
ws3 = wb["地图对比"]
old_maps = ws3.max_row - 1
ws3.delete_rows(2, ws3.max_row)
rr = 2
for m in sorted(mp, key=lambda x: -mp[x]["n"]):
    v = mp[m]
    ws3.cell(rr,1,m); ws3.cell(rr,2,v["n"]); ws3.cell(rr,3,v["w"])
    ws3.cell(rr,4,f"{round(v['w']/v['n']*100)}%")
    ws3.cell(rr,5,round(v["g"],1)); ws3.cell(rr,6,round(v["g"]/v["n"],1))
    rr += 1
print(f"地图对比: {old_maps} 张 -> {rr-2} 张 | 合计局数 {sum(v['n'] for v in mp.values())}")
assert sum(v["n"] for v in mp.values()) == new_max - 1, "地图对比合计 != 主表局数"

wb.save(SRC)
print("保存完成:", SRC)
print("校验 总局数:", new_max-1)
