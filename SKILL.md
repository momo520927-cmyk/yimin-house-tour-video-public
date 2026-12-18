---
name: yimin-house-tour-video
description: 幫王小明（某房仲店）做 9:16 賞屋短影音：AI 示意圖／實拍照＋Gemini 片段原聲＋小明複製聲音旁白、Editkin T 系列動態文字或蔡小姐式疑問開頭、頂部主題條、110px 字幕、特效音效、紫金橫幅、片尾會動的名片、封面、清中繼資料。使用者丟物件資料夾、AI 圖、Gemini 影片、資料表說「幫我剪一支影片」時使用。
---

# 小明賞屋短影音

程式清單與安裝位置看 `README.md`。範例設定在 `examples/伸港百坪別墅/`。

## 固定規則（每支都要）

- 字幕 110px，關鍵字用 `{}` 標成黃色；每段 ≤8 字左右。
- 底部名片橫幅 `assets/banner.png`，片尾接 `assets/end.mp4` 自介影片（這兩個檔 repo 不附，請放自己的）。
- 開頭：預設蔡小姐式（第 0 格粉紅圓體大字疑問句 → 0.35 秒起頂部主題條一直留著 → 畫外發問字幕＋粉紅圈黃箭頭 → 2 秒內開始回答）。使用者指定 Editkin T 編號時，開頭改用那個動態文字，主題條照樣加。
- AI 圖全程掛「AI示意圖」，Gemini 片段掛「AI生成畫面僅供參考」。原圖自帶的小標用 `clean_ai()` 蓋掉，改用統一標籤。
- 不出現門牌、住址號碼、業主姓名、鑰匙／密碼。車牌要模糊（照片直接改圖，影片用 `BLUR` 關鍵格）。
- 坪數講權狀；有增建要標出增建處，沒有就掛「坪數為權狀・無增建」。
- 每支換不同配樂；音效用 `sfx_pack.py`。
- 承辦不是小明時，品牌照樣用小明，交片時提醒使用者。
- 交片前一定跑 video-scrub，12 道門全過才算完成。

## 流程

1. **建資料夾** `D:\自媒體\<案名>_賞屋片\工作暫存\`，把貼上的圖片（session images 暫存夾）、Gemini 影片、資料表複製進來；圖片轉成 `img/*.jpg`。把 `scripts/` 裡的 `pick_best.py _score.py align.py tr.py fx64.py` 和 `assets/` 的 `banner.png end.mp4` 也複製進來。
2. **讀資料表**：.doc 用 Word COM 轉 UTF-8 txt。抓總價、地坪、建坪（主建＋附屬＋公設）、格局、完工年、增建、車位、面寬、路寬、環境特點、承辦。使用者給的數字和資料表不一樣時，照使用者的字做，但交片時要提出來。
3. **看素材**：Gemini 片段用 `tr.py` 拿逐字時間，決定剪點（Gemini 常在結尾多講半句或「害羞」，要剪掉）；用 ffmpeg 抓畫格檢查車牌、門牌。
4. **寫旁白** `lines.json`（一句一個字串，用 `，、！。？` 斷句，斷出的段數要等於畫面字幕段數）。
   - 複製聲音念不好的字要換說法或同音字：主臥→主人房、飯店→換說法、賠錢→虧本賣、小明→寫「小敏」、彰濱→寫「彰賓」。
   - 跑 `D:\Qwen3-TTS\.venv\Scripts\python.exe pick_best.py 0,1,2,... 4`，再用 `tr.py vo_*.wav` 聽打檢查；同音字（伸/深、附/復、衛/位、肚/度）不用管。
5. **Editkin 開頭**（有指定 T 編號時）：`prepare_editkin_module`，projectPath `D:/video-projects/quanyu798/quanyu.editkin.json`，moduleId `graphic.text_motion`，variantId `T12` 等，inputs `{startFrame:0,durationFrames:90,lines:[...],font:"display",energy:"hype",palette:{bg,ink,paper,accent,accent2}}`。把產生的 `.mov` 複製成專案裡的 `t12.mov`。ink 不能跟 paper 同色，不然字會看不見。
6. **改 `render_template.py`**（複製成專案的 `xx.py`）：
   - `SEGS`：`("clip", 檔名, 起, 迄, [(相對起, 相對迄, "字幕"), ...])` 或 `("tts", 句號, ["字幕段", ...])`
   - `SHOTS`：每個 tts 段要用的照片，`AI_IMG`／`BAKED` 標哪些是 AI 圖、哪些有原本的小標
   - `fx()`：每段的徽章、跳數、印章、價格砸下、生活圈卡 `LIFE`
   - `mk_bar()` 主題條文字、`pre_frame()` 開頭、`BGM` 配樂、`sfx_events()` 音效時間
   - 字幕被跳過的段（價格用金字代替）寫在 `frame()` 的 skip 條件
7. **跑**：
   ```
   python xx.py EVENTS                       # 算時間軸、寫 sfx_events.json
   python sfx_pack.py                        # 排音效
   python xx.py "0.0,1.2,15.0,29.2"          # 預覽圖，拼成一張看
   python xx.py                              # 正式出 raw.mp4
   ```
8. **封面**：`cover_bg.jpg`（主角照片或影片畫格）＋`cover.json` → `python cover.py cover.json cover.jpg`。價格不能蓋到小明的臉。
9. **清中繼資料**：`node ~/.claude/skills/video-scrub/scripts/video-scrub.mjs run raw.mp4 -o "../<成品>.mp4" --profile bare`。如果 copy 模式紅燈（碼流裡剛好出現 Xvid 之類字串），加 `--mode encode` 重壓。
10. **交片**：成品、封面放在 `<案名>_賞屋片\`，回報開頭、段落順序、改過的字、模糊了什麼、要使用者確認的事。
