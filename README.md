# 小明賞屋短影音（聖誕版／Gemini 片段＋複製聲音）用到的程式

範例成品：伸港全新大面寬百坪別墅 2380萬（59 秒，1080x1920）。

## 一、這個 skill 裡的程式（scripts/）

| 檔案 | 做什麼 | 用哪個 Python |
|---|---|---|
| `render_template.py` | **主程式**。PIL 逐格畫面（照片運鏡、Gemini 片段、字幕、特效、主題條、飄雪、紫金橫幅、片尾名片）→ pipe 給 ffmpeg 出 `raw.mp4`；`EVENTS` 參數只算時間軸並寫 `sfx_events.json`；給時間點（例 `"1.2,15.0"`）只出預覽圖 | 全域 3.14 |
| `reel_fx.py` | 共用小工具：110px 字幕 `caption()`、徽章 `badge()`、金字 `gold()`、emoji、印章、撒彩帶 | 全域 3.14 |
| `fx64.py` | 「字會動 64 式」PIL 版，這裡用到坪數跳數 `odometer()` | 全域 3.14 |
| `pick_best.py` | 用小明複製聲音（Qwen3-TTS）每句念 N 次，Whisper 聽打評分後留最準的 `vo_XX.wav` | `D:\Qwen3-TTS\.venv` |
| `_score.py` | `pick_best.py` 呼叫的評分程式（faster-whisper small） | 全域 3.14 |
| `align.py` | 對 `vo_XX.wav` 做逐字時間戳 → `vo_words.json`（字幕切點） | 全域 3.14 |
| `tr.py` | 聽打檢查（faster-whisper medium、逐字時間），驗收念對沒、抓 Gemini 片段切點 | 全域 3.14 |
| `sfx_pack.py` | 讀 `sfx_events.json`，用桌面「音樂\音效包」排成 `sfx.wav` | 全域 3.14 |
| `cover.py` | 聳動封面（粗明體金字標題＋白副標條＋紅價格），讀 `cover.json` | 全域 3.14 |
| `mkcover.py` | 從影片抓一格做封面底圖的範例 | 全域 3.14 |

## 二、外部工具（要先裝好）

| 工具 | 用途 | 位置／備註 |
|---|---|---|
| ffmpeg / ffprobe | 讀寫影片、抓畫格、混音 | PATH |
| 全域 Python 3.14 | Pillow、numpy、faster-whisper | `C:\Users\User\AppData\Local\Python\pythoncore-3.14-64\python.exe`（PowerShell 打 `python` 找不到，要寫完整路徑） |
| Qwen3-TTS | 小明複製聲音 | `D:\Qwen3-TTS\.venv`，模型 1.7B-Base，參考音 `D:\Qwen3-TTS\ref\yimin_ref3.wav`（**聲音樣本不放進 repo**） |
| Node.js ＋ video-scrub skill | 清中繼資料（12 道門） | `~/.claude/skills/video-scrub/scripts/video-scrub.mjs` |
| Editkin MCP | T01–T81 動態文字（這支用 T12 斜帶字流） | `prepare_editkin_module`，輸出在 `D:\video-projects\.editkin-media-cache\motionlib\` |
| Word（COM） | 讀 .doc 資料表 → UTF-8 txt | PowerShell `Word.Application` `SaveAs2(...,7,...,65001)` |

環境變數：`PYTHONUTF8=1`、`HF_HUB_OFFLINE=1`（不設的話 faster-whisper 會連網路，曾出現 WinError 10054）。

## 三、素材

| 素材 | 位置 |
|---|---|
| 底部名片橫幅 | `assets/banner.png`（不附，請放自己的） |
| 片尾自介影片 10 秒 | `assets/end.mp4`（不附，請放自己的） |
| 字型 | 源泉圓體 `GenSenRounded2TW-H/B.otf`（使用者字型夾）、`NotoSerifTC-VF.ttf`、`NotoSansTC-VF.ttf`、`seguiemj.ttf`（emoji） |
| 配樂 | `C:\Users\User\Desktop\音樂\`（每支換不同首） |
| 音效 | `C:\Users\User\Desktop\音樂\音效包\`（CC0） |
