# -*- coding: utf-8 -*-
# 複製聲音沒有逐字時間 → 用 Whisper 聽打抓時間，再按字數比例對回原稿每個字，寫成 vo_words.json（格式同 Edge TTS 版）
import json, re, sys
from faster_whisper import WhisperModel
lines = json.load(open("lines.json", encoding="utf8"))
only = [int(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else range(len(lines))
try: out = json.load(open("vo_words.json", encoding="utf8"))
except Exception: out = {}
m = WhisperModel("small", device="cpu", compute_type="int8")
log = []
for i in only:
    text = lines[i]
    segs, _ = m.transcribe(f"vo_{i:02d}.wav", language="zh", word_timestamps=True, initial_prompt="繁體中文。")
    rec = []  # 每個辨識出的字 (start, end)
    heard = ""
    for s in segs:
        for w in s.words:
            ch = [c for c in w.word.strip() if re.match(r"[一-鿿A-Za-z0-9]", c)]
            heard += w.word
            for k, c in enumerate(ch):
                d = (w.end - w.start) / max(1, len(ch)); rec.append((w.start + k * d, w.start + (k + 1) * d))
    chars = [c for c in text if c not in "，、！。？"]
    n_s, n_w = len(chars), len(rec)
    ws = []
    for k, c in enumerate(chars):
        j = min(n_w - 1, round(k * (n_w - 1) / max(1, n_s - 1)))
        ws.append((rec[j][0], rec[j][1] - rec[j][0], c))
    out[str(i)] = [text] + ws
    log.append(f"{i} 稿:{text}\n  聽:{heard.strip()}  ({n_s}字/{n_w}字, {rec[0][0]:.2f}-{rec[-1][1]:.2f}s)")
json.dump(out, open("vo_words.json", "w", encoding="utf8"), ensure_ascii=False)
open("align_log.txt", "w", encoding="utf8").write("\n".join(log))
print("align ok")
