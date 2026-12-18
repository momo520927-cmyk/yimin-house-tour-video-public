# -*- coding: utf-8 -*-
# 指定句子各念 N 次，用 Whisper 聽打跟原稿比對字元相同率，留最準的一版存成 vo_XX.wav
import json, os, sys, difflib, subprocess
import soundfile as sf, torch
sys.path.insert(0, r"D:\Qwen3-TTS")
from qwen_tts import Qwen3TTSModel
REF_AUDIO = r"D:\Qwen3-TTS\ref\yimin_ref3.wav"
REF_TEXT = "小敏帶大家來花壇看全新別墅。這棟全新別墅外觀設計非常現代，而且這裡的環境優美，生活機能便利，快跟著我一起進去看看吧！"
lines = json.load(open("lines.json", encoding="utf8"))
idx = [int(x) for x in sys.argv[1].split(",")]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 4
model = Qwen3TTSModel.from_pretrained(r"D:\Qwen3-TTS\models\Qwen3-TTS-12Hz-1.7B-Base", device_map="cuda:0", dtype=torch.bfloat16, attn_implementation="sdpa")
for i in idx:
    n = sum(1 for c in lines[i] if c not in "，、！。？"); cap = int(12 * (n * 0.42 + 2.5))
    for k in range(N):
        w, sr = model.generate_voice_clone(text=lines[i], language="Chinese", ref_audio=REF_AUDIO, ref_text=REF_TEXT, max_new_tokens=cap)
        sf.write(f"cand_{i:02d}_{k}.wav", w[0], sr)
    print("gen", i, flush=True)
del model; torch.cuda.empty_cache()
# 聽打評分（全域 Python 的 faster-whisper）
code = r'''
import json, sys, difflib
from faster_whisper import WhisperModel
lines = json.load(open("lines.json", encoding="utf8")); idx = [int(x) for x in sys.argv[1].split(",")]; N = int(sys.argv[2])
m = WhisperModel("small", device="cpu", compute_type="int8"); res = {}
norm = lambda s: "".join(c for c in s if c not in "，、！。？,.!? ")
for i in idx:
    best = None
    for k in range(N):
        t = "".join(x.text for x in m.transcribe(f"cand_{i:02d}_{k}.wav", language="zh", initial_prompt="繁體中文。")[0])
        r = difflib.SequenceMatcher(None, norm(lines[i]), norm(t)).ratio()
        if best is None or r > best[0]: best = (r, k, t)
    res[i] = best
json.dump(res, open("pick.json", "w", encoding="utf8"), ensure_ascii=False)
'''
open("_score.py", "w", encoding="utf8").write(code)
subprocess.run([r"C:\Users\User\AppData\Local\Python\pythoncore-3.14-64\python.exe", "_score.py", sys.argv[1], str(N)], check=True, env=dict(os.environ, PYTHONUTF8="1"))
res = json.load(open("pick.json", encoding="utf8"))
import shutil
for i, (r, k, t) in res.items():
    shutil.copy(f"cand_{int(i):02d}_{k}.wav", f"vo_{int(i):02d}.wav"); print(i, f"{r:.2f}", t)

