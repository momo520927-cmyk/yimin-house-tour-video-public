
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
