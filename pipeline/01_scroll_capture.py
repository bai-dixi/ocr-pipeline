# -*- coding: utf-8 -*-
"""① 采集：DPI-aware 滚动截图 + 百度 OCR（bbox）+ 重复帧检测

用法:
  python 01_scroll_capture.py <起始轮> <轮数> [每轮滚动格数，默认 2]

环境变量:
  CAPTURE_WINDOW   目标窗口标题（必填）
  OCR_CAP_DIR      截图 / OCR 输出目录（默认 ./capture）
  BAIDU_OCR_CLI    baidu_ocr.py 路径（默认 ./baidu_ocr.py）
"""
import ctypes, time, re, os, subprocess, hashlib, sys
ctypes.windll.shcore.SetProcessDpiAwareness(2)
from PIL import ImageGrab
import win32gui, win32con, win32api

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("OCR_CAP_DIR", os.path.join(BASE, "capture"))
TARGET_WINDOW = os.environ.get("CAPTURE_WINDOW", "")
OCR_CLI = os.environ.get("BAIDU_OCR_CLI", os.path.join(BASE, "baidu_ocr.py"))
os.makedirs(OUT, exist_ok=True)
start = int(sys.argv[1]); rounds = int(sys.argv[2]); step = int(sys.argv[3]) if len(sys.argv)>3 else 2

if not TARGET_WINDOW:
    sys.exit("请设置环境变量 CAPTURE_WINDOW（目标窗口标题）")
res = []
win32gui.EnumWindows(lambda h,o: o.append(h) if win32gui.IsWindowVisible(h) and win32gui.GetWindowText(h)==TARGET_WINDOW else None, res)
if not res:
    sys.exit("未找到目标窗口: " + TARGET_WINDOW)
H = res[0]
R = win32gui.GetWindowRect(H)
print("hwnd", H, "rect", R, flush=True)
cx = (R[0]+R[2])//2; cy = (R[1]+R[3])//2

seen = {}
for i in range(start, start+rounds):
    try:
        win32gui.SetForegroundWindow(H)
    except Exception: pass
    time.sleep(0.25)
    if i > 0 or start > 0:
        win32api.SetCursorPos((cx, cy))
        win32api.mouse_event(win32con.MOUSEEVENTF_WHEEL, 0, 0, -120*step, 0)
        time.sleep(0.9)
    img = ImageGrab.grab()
    p = os.path.join(OUT, f"r{i:02d}.png")
    img.crop(R).save(p)
    h = hashlib.md5(open(p,'rb').read()).hexdigest()
    txt = os.path.splitext(p)[0] + ".txt"
    subprocess.run(["python", OCR_CLI, p, "--bbox", "--high", "--out", txt], capture_output=True)
    t = open(txt, encoding="utf-8").read() if os.path.exists(txt) else ""
    times = re.findall(r"\d{2}-\d{2}\s*\d{2}:\d{2}", t)
    print(f"r{i:02d} {h[:8]} n={len(times)} first={times[0] if times else '-'} last={times[-1] if times else '-'}", flush=True)
    if h in seen:
        print("!! duplicate frame", seen[h], "- stop", flush=True); break
    seen[h] = i
print("DONE")
