# -*- coding: utf-8 -*-
# 依 sfx_events.json 把音效排成 sfx.wav（用桌面「音樂\音效包」，CC0；同一類有多個版本會輪流用，聽起來不會一直重複）
# 用法：在專案工作暫存夾執行  python "D:\自媒體\共用工具\sfx_pack.py"
# 事件格式：[種類, 秒數, 截長秒數或 None]；種類：whoosh pop ding cash shutter sparkle drumroll applause click success keys door
import glob, json, os, subprocess, wave
import numpy as np

SR = 48000
D = r"C:\Users\User\Desktop\音樂\音效包"
CAT = {"whoosh": "01轉場咻", "pop": "02字卡啵", "ding": "03重點叮", "cash": "04價格收銀", "shutter": "05拍照快門",
       "sparkle": "06閃亮", "drumroll": "07鼓聲揭曉", "applause": "08掌聲", "click": "09點擊", "success": "10成功",
       "keys": "11鑰匙", "door": "12開門"}
GAIN = {"whoosh": 0.42, "pop": 0.5, "ding": 0.35, "cash": 0.55, "shutter": 0.45, "sparkle": 0.3, "drumroll": 0.38,
        "applause": 0.4, "click": 0.5, "success": 0.35, "keys": 0.4, "door": 0.4}

def load(path):
    a = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"]), np.int16).astype(np.float32)
    nz = np.nonzero(np.abs(a) > 200)[0]
    if len(nz): a = a[max(0, nz[0] - 200):]  # 去掉開頭空白，聲音才會準時
    return a / max(1.0, np.abs(a).max())
BANK = {k: [load(p) for p in sorted(glob.glob(os.path.join(D, v + "_*.mp3")))] for k, v in CAT.items()}

ev = json.load(open("sfx_events.json", encoding="utf8"))
out = np.zeros(int(ev["T_ALL"] * SR) + SR, np.float32); used = {k: 0 for k in BANK}
for k, t, dur in ev["events"]:
    if k not in BANK or not BANK[k]: continue
    a = BANK[k][used[k] % len(BANK[k])].copy(); used[k] += 1
    if dur: a = a[:int(dur * SR)]
    f = min(len(a), int(0.12 * SR)); a[-f:] *= np.linspace(1, 0, f)  # 尾巴淡出
    s = max(0, int(t * SR)); e = min(len(out), s + len(a))
    out[s:e] += a[:e - s] * GAIN[k]
out = np.clip(out, -0.95, 0.95)
with wave.open("sfx.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print("sfx ok", len(ev["events"]), {k: v for k, v in used.items() if v})
