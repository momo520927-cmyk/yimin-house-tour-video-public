import sys
from faster_whisper import WhisperModel
m = WhisperModel("medium", device="cpu", compute_type="int8")
for f in sys.argv[1:]:
    segs, _ = m.transcribe(f, language="zh", word_timestamps=True, initial_prompt="繁體中文。鹿港、福興、聖誕老公公、雙車位、別墅、小明。")
    print("==", f)
    for s in segs:
        print(f"{s.start:.2f}-{s.end:.2f} {s.text}")
        print("   ", " ".join(f"{w.word}@{w.start:.2f}-{w.end:.2f}" for w in s.words))
