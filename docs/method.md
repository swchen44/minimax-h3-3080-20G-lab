# 如何讀耗時、截圖和量測數字

[首頁](../README.md) · [實驗筆記](experiments.md) · [逐次紀錄](runs.md) · [復現](reproduce.md)

## 01　計數和時間邊界

| 範圍 | 筆數 | 如何使用 |
|---|---:|---|
| T01–T18 | 18 | 本輪 Tela，12 個 124 幀、6 個 362 幀 |
| C01–C27 | 27 | 本輪 ComfyUI，13 個 124 幀、14 個 362 幀 |
| T00 | 1 | 舊街拍，只有 MP4 設定，生成秒數未知 |
| D01 | 1 | 錯誤 PEFT 強度，保留診斷影格和耗時 |
| T00 與 L01–L07 | 8 | 歷史清單，T00 與上列重疊，另有 6 個舊耗時 |
| 載入失敗、提早結束 | 2 | 沒有完整成片，放在 `incidents` |

[CSV](../data/runs.csv) 有 47 筆，篩選 `group=experiment` 後剩 45 筆。共 10,340 幀，按 24 fps 合計 430.83 秒。45 次都解碼到預期幀數，每支片內的解碼畫面雜湊各不相同。跨影片比較，T01 和 T17 的影音串流相同，因此有 44 組相異的影音雜湊。A/B 圖會重複用到同一次生成，30 組圖不能當作 60 次獨立實驗。

- **Tela** 取 `[tela:perf] total`，18 次相加 4,169.29 秒。`wall_s` 另計啟動命令到退出，包含程式開銷。例 T01 的報告值 97.16 秒，外部計時 100.07 秒。`load / enc / dit / vae` 只覆蓋部分階段。
- **ComfyUI** 取歷史事件 `(execution_success − execution_start) / 1000`，27 次相加 22,297.053 秒。已排除前方佇列等待。節點命中快取會改變實際執行內容。
- **時區** 為 UTC+8。第一筆本輪工作 T16 於 09:07:33 啟動，最後 C26 於 16:32:27.188 完成。兩套計時總和 26,466.343 秒，可能有重疊、空檔、快取和其他工作負載。不能把總和當成工作階段的牆鐘時間。

## 02　九個題材的時間預算

每一題各選 Tela 與 ComfyUI 一筆，ID 尾碼 01–09。這是看片後選定的對照組。每對使用相同提示詞檔、種子 20261128、幀數、24 fps、1344×768、4 步、Euler、Turbo v1.3。Tela 讀入文字後會去掉檔尾空白。兩邊的量化、文字編碼器、LoRA 格式、注意力計算、計時方式與部分 shift 有差異。

| 題材 | 幀 | Tela ID | 秒數 | 峰值 GiB | ComfyUI ID | 秒數 | ComfyUI shift |
|---|---:|---|---:|---:|---|---:|---|
| 狐狸 | 124 | [T01](runs.md#t01) | 97.16 | 17.83 | [C01](runs.md#c01) | 211.767 | 6/3 |
| 靶場 | 362 | [T02](runs.md#t02) | 375.11 | 18.21 | [C02](runs.md#c02) | 1379.396 | 12/3 |
| 街拍 | 124 | [T03](runs.md#t03) | 96.60 | 17.87 | [C03](runs.md#c03) | 277.519 | 6/3 |
| 峽谷飛車 | 124 | [T04](runs.md#t04) | 112.88 | 17.94 | [C04](runs.md#c04) | 207.807 | 6/3 |
| 字母教學 | 362 | [T05](runs.md#t05) | 427.29 | 19.40 | [C05](runs.md#c05) | 1394.498 | 12/3 |
| 音樂快剪 | 362 | [T06](runs.md#t06) | 393.30 | 20.00 | [C06](runs.md#c06) | 1383.850 | 12/3 |
| 工程師對話 | 124 | [T07](runs.md#t07) | 112.87 | 17.87 | [C07](runs.md#c07) | 204.673 | 12/3 |
| 陶藝師茶歇 | 362 | [T08](runs.md#t08) | 394.09 | 20.00 | [C08](runs.md#c08) | 1375.458 | 12/3 |
| 攝影棚笑場 | 362 | [T09](runs.md#t09) | 398.09 | 20.00 | [C09](runs.md#c09) | 1375.311 | 12/3 |

[![分片長和題材列出兩套工作流耗時](../media/times.svg)](../media/times.svg)

**估算一次製片的等待時間。** 對同一個 362 幀鏡頭預留三次生成，用三倍中位數粗估，Tela 約 19.7 分鐘，ComfyUI 約 69.0 分鐘。這是推算值，未包含排隊、選片、失敗重跑或剪輯。每個設定只有一次，沒有測量同一設定重複執行的變異。

**顯存。** 這九支 Tela 報告峰值 17.83–20.00 GiB。五支長片的 `streamed_blocks` 為 9–19 個，分母 50。ComfyUI 沒有同等峰值資料，CSV 保留空白。不能用這個表保證其他容量、驅動或系統負載都能執行。

### 自行重算首頁的中位數

在專案根目錄用 Python 執行。更改選樣 ID 時，也要在報告中寫明理由。

```python
import csv
from statistics import median

with open("data/runs.csv", encoding="utf-8-sig", newline="") as f:
    rows = {r["id"]: r for r in csv.DictReader(f) if r["group"] == "experiment"}

for prefix in ("T", "C"):
    selected = [rows[f"{prefix}{i:02d}"] for i in range(1, 10)]
    for n in ("124", "362"):
        times = [float(r["elapsed_s"]) for r in selected if r["frames"] == n]
        print(prefix, n, len(times), min(times), median(times), max(times))
```

## 03　截圖和影片能核對到哪裡

- 幀號從 0 起算，`播放秒數 = 幀號 / 24`。兩片在相同時間擷取。人物動作、物件位置和景深可能已經不同。
- [pairs.json](../data/pairs.json) 逐組列出 A、B、標籤、影格、觀察、設定差異和未壓縮 RGB24 影格的 SHA-256。`diff` 只涵蓋 `settings` 中的生成參數。P03 將 Spark 開關和 top-k 視為同一個配方變化。
- 30 張對照圖均為 2720×928。左、右原片區塊各 1344×768，左上角為 (12,146) 與 (1364,146)，標籤在畫面外。P01、P07、P16、P19、P26 是 PNG。其餘為等尺寸 JPEG，編碼會改變像素。跨引擎總圖與靶場時間表均經縮放。
- T00、T10、T15、T01、T02、C25、C26 是公開版的七支原始串流。以 FFmpeg 重封裝，移除生成標籤。容器位元組會改變。`source_file_sha256` 對應原始 MP4，[SHA256SUMS](../SHA256SUMS) 對應本資料夾檔案。兩版 H.264 與 AAC 分別以 `-map 0:v:0 -c copy -f hash -hash sha256 -` 和 `-map 0:a:0` 核對。
- [25 秒導覽](../media/video/guide.mp4) 為 1440×606、24 fps、600 幀。每段並排五秒，聲音取 B，經響度調整、淡入淡出及重編碼。請用七支獨立影片檢查原音與細節。

| 導覽時間 | 題材 | A / B | 原片起點 |
|---|---|---|---:|
| 0–5 秒 | 街拍 LoRA | T00 / T10 | 0 秒 |
| 5–10 秒 | 靶場 shift | C11 / C02 | 4 秒 |
| 10–15 秒 | 茶歇 shift | C17 / C08 | 4 秒 |
| 15–20 秒 | 飛車運鏡 | T04 / T14 | 0 秒 |
| 20–25 秒 | 街拍焦點 | T03 / T13 | 0 秒 |

## 04　有哪些指標，不能回答什麼

[詳細資料](../data/evidence.json) 依 `runs → ID` 查詢。`settings` 為成片設定，`event` 為計時與快取，`metrics` 為量測。`prompt_file_sha256` 對應 UTF-8 文字檔。CSV 的 `prompt_sha256` 對應引擎實際記錄的文字，Tela 會去掉檔尾空白，因此雜湊可能不同。

影像分析先用 FFmpeg area 縮放為 1260×720 的 8 位元灰階。相鄰差值用全部幀。邊緣、拉普拉斯與對比取 f0、f4、f8… 再求中位數。全畫面紋理會隨景深、構圖、雜訊、背景和運動改變。

| 欄位 | 計法 | 注意事項 |
|---|---|---|
| `distinct_frames` | FFmpeg 解碼後的相異影格雜湊數 | 每幀不同仍可能看到重影 |
| `approx_static_pairs` / `frozen_pairs` | 相鄰灰階平均絕對差小於 0.05 的次數 | C17 有 20 對接近靜止，仍有 362 張相異影格 |
| `change_median` | 相鄰幀灰階平均絕對差的中位數 | 攝影機運動也算進去 |
| `edge_median` | 內部像素向右、向下的平均絕對灰階差，兩方向取平均 | 邊緣多不代表人臉清楚 |
| `laplacian_median` | 內部像素四鄰域之和減四倍中心值，取該幀的變異數 | 會受細紋和噪點影響 |
| `contrast_median` | 每幀灰階標準差的中位數 | 光線與場景占比也會改變 |
| `audio_rms_dbfs` / `audio_peak_dbfs` | 解碼至 16 kHz 單聲道浮點數，對均方根或絕對峰值取 20 log₁₀ | 無法單獨判定人聲清楚度 |

**同一指標有相反方向。** 街拍 T00→T10 的拉普拉斯變異數中位數從 94.464 增至 180.742。[靶場 C25→C26](../media/pairs/P19.png) 的手臂重影減少，數值卻由 62.531 降到 59.707。這裡用圖和時間點描述雙影，不把指標轉成主觀分數。

`asr` 是 faster-whisper small、CPU INT8、英文轉錄的片段。`scdet` 是將快剪縮放到 448×256 後用 FFmpeg 偵測的候選切點。門檻從 8 提到 10，T06 的候選數從 28 變 19，C06 從 19 變 17。這些數字不足以證明鏡頭總數或對拍精度。

<a id="memory"></a>
## 05　取樣時的顯存與時間

從 18 次本機 Tela 的 `[tela:perf]` 行抽出 `streamed_blocks` 和 `vram_plan`。取樣前的畫面、取樣計畫、整次工作的顯存峰值各有不同用途。T02 日誌可見載入後還會依當次工作重新分配。

```text
weights    minimax-h3-fl2va-int4 | 12.4 GiB resident (50/50)
dit_stream resident=31/50 streamed=19 ring=block ring_mib=388.5 arena_mib=6459.5 heap_mib=7602.0 branch_mib=1352.0
```

以上節錄已移除路徑與裝飾字元。T02 在取樣時 31 個區塊常駐、19 個串流，合計 50 個。`ring_mib` 為串流環形緩衝區大小。`peak_mib` 屬於計畫值。文章的顯存峰值使用單獨回報的 `peak_vram`。緩衝區用途與生命週期不同，不直接相加估算峰值。

| 主題與 ID | 顯存峰值 | 常駐 / 串流 | QKV chunk | DiT 占比 | 每秒成片所需秒數 |
|---|---:|---:|---:|---:|---:|
| [T01](runs.md#t01) 狐狸 | 17.83 GiB | 50 / 0 | 4096 | 69.8% | 18.81 |
| [T02](runs.md#t02) 靶場 | 18.21 GiB | 31 / 19 | 4096 | 86.2% | 24.87 |
| [T03](runs.md#t03) 街拍 | 17.87 GiB | 50 / 0 | 4096 | 69.6% | 18.70 |
| [T04](runs.md#t04) 峽谷飛車 | 17.94 GiB | 50 / 0 | 4096 | 60.1% | 21.85 |
| [T05](runs.md#t05) 字母教學 | 19.40 GiB | 37 / 13 | 2048 | 83.4% | 28.33 |
| [T06](runs.md#t06) 音樂快剪 | 20.00 GiB | 40 / 10 | 4096 | 82.4% | 26.08 |
| [T07](runs.md#t07) 工程師對話 | 17.87 GiB | 50 / 0 | 4096 | 59.3% | 21.85 |
| [T08](runs.md#t08) 陶藝師茶歇 | 20.00 GiB | 41 / 9 | 4096 | 82.4% | 26.13 |
| [T09](runs.md#t09) 攝影棚笑場 | 20.00 GiB | 41 / 9 | 4096 | 82.6% | 26.39 |
| [T10](runs.md#t10) 街拍 | 17.60 GiB | 50 / 0 | 4096 | 69.0% | 28.43 |
| [T11](runs.md#t11) 街拍 | 18.12 GiB | 50 / 0 | 4096 | 95.5% | 116.04 |
| [T12](runs.md#t12) 街拍 | 18.74 GiB | 34 / 16 | 2048 | 86.1% | 25.27 |
| [T13](runs.md#t13) 街拍肩後 | 17.94 GiB | 50 / 0 | 4096 | 59.4% | 21.87 |
| [T14](runs.md#t14) 固定跟車 | 19.82 GiB | 50 / 0 | 4096 | 63.4% | 25.99 |
| [T15](runs.md#t15) 狐狸 | 18.00 GiB | 50 / 0 | 4096 | 69.7% | 17.24 |
| [T16](runs.md#t16) 狐狸 | 18.12 GiB | 50 / 0 | 4096 | 68.8% | 19.25 |
| [T17](runs.md#t17) 狐狸 | 18.22 GiB | 50 / 0 | 4096 | 69.5% | 19.21 |
| [T18](runs.md#t18) 狐狸 | 17.86 GiB | 50 / 0 | 4096 | 70.3% | 19.21 |

`DiT 占比 = dit_s ÷ elapsed_s`。`每秒成片所需秒數 = elapsed_s × 24 ÷ frames`。本輪沒有量到 ComfyUI 對等的分區資料。某支片峰值較低，也可能同時把更多區塊放到串流路徑。

### 控制提示詞後再比較片長

T03 和 T12 的提示詞、種子、步數、CFG、shift、Spark、LoRA 與長寬相同。兩支都命中文字快取。[P04 的第 88 幀](../media/pairs/P04.jpg)可核對動作時序。

| 量測 | T03 街拍短片 | T12 街拍長片 | 長 / 短 |
|---|---:|---:|---:|
| 幀數 | 124 | 362 | 2.92 |
| DiT 去噪 | 67.21 秒 | 328.25 秒 | 4.88 |
| 影像、音訊解碼階段 | 11.33 秒 | 32.94 秒 | 2.91 |
| 回報總計 | 96.60 秒 | 381.19 秒 | 3.95 |
| 程式啟動至退出 | 99.70 秒 | 388.19 秒 | 3.89 |

這一對同時觀察到取樣計畫從 50 個區塊常駐改為 34 個，QKV chunk 從 4096 變成 2048。無法從一對實驗切出每個調度項各占幾秒。其他解析度也沒有測量。

### 編碼、快取與讀取日誌

| 18 次 Tela 的文字快取 | 次數 | `enc` 最小值 | 中位數 | 最大值 |
|---|---:|---:|---:|---:|
| hit | 9 | 0.00 | 0.00 | 0.01 |
| miss | 9 | 15.66 | 15.96 | 17.20 |

`enc` 單位為秒，顯示至小數兩位。T01 的 `prompt_ms=7.7`，T02 的 `prompt_ms=6.1`，所以兩者 `enc` 都顯示 0.01 秒。前端日誌的模型載入時間和 `perf` 中的 `load` 屬於不同階段。不可直接把 `load` 當作整個程式冷啟動時間。

<a id="cuda"></a>
### CUDA Graph 實際狀態

在 18 次 Tela 的 `raw_perf` 中查 `cuda_graph=`。四種結果加總為 18。這是每次執行最後回報的狀態，沒有額外送出開關對照測試。

| 回報值 | 次數 | 對應工作 |
|---|---:|---|
| `OFF(spark_reblock)` | 10 | Spark 短片，例如 T01 |
| `OFF(streamed_blocks)` | 6 | 六支 362 幀長片，例如 T02 |
| `OFF(short_run)` | 1 | T10，Dense，4 步 |
| `ON(nodes=4800,replays=23)` | 1 | T11，Dense，24 步 |

T10、T11 同時改變步數與 LoRA。不能靠這兩筆估計啟用 CUDA Graph 能省幾秒。下面的 `--report` 會從日誌重新統計各類次數。

<a id="audio"></a>
## 06　兩支影片的原音與觀賞版

原始音訊皆為 32 kHz、立體聲、AAC。本機用同一方法量測本機原片與論壇所連結的示範影片。先解碼成 16 kHz 單聲道 float32，再對整段音訊取 RMS。各片都量完整片長，保留安靜段。

| 片段 | 本機原音 RMS | 示範檔 RMS | 試加固定增益 | 重編 AAC 後 RMS |
|---|---:|---:|---:|---:|
| 狐狸 T01 | -42.645 | -28.620 | +14.025 | -28.622 |
| 靶場 T02 | -43.975 | -32.650 | +11.325 | -32.703 |

三個 RMS 欄位均用 dBFS，固定增益用 dB。示範檔可能經過平台轉碼，無法倒推出作者的原始輸出音量。RMS 也無法取代聽感或 LUFS 量測。增益只用來做本機試聽。試聽版複製視訊串流並重編聲音，確認視訊雜湊沒變。公開資料夾保留[狐狸 T01](../media/video/T01.mp4)和[靶場 T02](../media/video/T02.mp4)的原始音軌。

可在專案根目錄重做試聽檔。先確認 `local/` 存在。`-n` 避免覆寫，`-c:v copy` 保留影像。以下增益只針對這兩個檔案。

```powershell
New-Item -ItemType Directory -Force -Path ./local | Out-Null
ffmpeg -n -i media/video/T01.mp4 -map 0:v:0 -map 0:a:0 -c:v copy -c:a aac -b:a 192k -af volume=14.025dB local/T01-listen.mp4
ffmpeg -n -i media/video/T02.mp4 -map 0:v:0 -map 0:a:0 -c:v copy -c:a aac -b:a 192k -af volume=11.325dB local/T02-listen.mp4
```

原始 RMS、峰值、調整量與試聽結果見 [evidence.json](../data/evidence.json) 的 `runs.T01.audio_comparison` 和 `runs.T02.audio_comparison`。該表的峰值取原取樣率與聲道。第 04 節 `metrics.audio_peak_dbfs` 的峰值則取單聲道 16 kHz。

<a id="proof"></a>
## 07　安裝、量測、成片的核對方式

### A　安裝包與模型

對照 [Tela v0.5.24 發行頁](https://github.com/sfumato-ai/tela/releases/tag/v0.5.24)的 [GitHub 發行檔紀錄](https://api.github.com/repos/sfumato-ai/tela/releases/tags/v0.5.24)，Windows cu134 壓縮檔的位元組數和 SHA-256 均符合。解壓後的 `bin/tela.exe` 也和實際執行檔相符。自編譯的除錯版本沒有列入表內。

| 檔案 | 核對值 |
|---|---|
| 發行包 | `tela-windows-x86_64-cu134.zip`，482,147,891 bytes |
| 發行包 SHA-256 | `8c8008e7267b978d956362c5cfcb4966105e156c35b4635bcc6db49d7a5ca5ba` |
| 執行檔 SHA-256 | `9bfaa5c689179b97c5fd6b8698adc741f7976af7e8ba8f803baa86a624c5f6c1` |
| 工作流模型 | [10 個固定版本和完整 SHA-256](../data/models.json)，本機逐檔與發布方核對 |

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath D:/downloads/tela-windows-x86_64-cu134.zip
Get-FileHash -Algorithm SHA256 -LiteralPath D:/tela/bin/tela.exe
python scripts/replay.py T02 --models D:/models --check-models
```

### B　性能日誌與統計重算

下列為兩筆實際計時行。完整紀錄在 `runs → ID → event → raw_perf`。同一筆 `event` 亦保留快取、命令用時和階段秒數。

```text
T01
[tela:perf] qkv_chunk=ON quant_norm=ON attn_gate=ON mlp_gate=ON swiglu_quant=ON cuda_graph=OFF(spark_reblock) pdl=OFF(sm<90) streamed_blocks=0/50 load=0.02s enc=0.01s dit=67.83s vae=11.36s total=97.16s peak_vram=17.83GiB vram_plan=resident=50/50,ring=none,qkv_chunk=4096,head_groups=1,branch_stream=off,peak_mib=15329

T02
[tela:perf] qkv_chunk=ON quant_norm=ON attn_gate=ON mlp_gate=ON swiglu_quant=ON cuda_graph=OFF(streamed_blocks) pdl=OFF(sm<90) streamed_blocks=19/50 load=0.72s enc=0.01s dit=323.46s vae=32.80s total=375.11s peak_vram=18.21GiB vram_plan=resident=31/50,ring=block,qkv_chunk=4096,head_groups=1,branch_stream=off,peak_mib=15863
```

執行 `python scripts/verify.py --report` 從專案的 18 筆 Tela 紀錄重算各階段、快取分布、常駐與串流區塊，以及街拍片長比。這項檢查不會啟動引擎或連到 ComfyUI。

### C　影片容器與實際解碼

```powershell
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames,duration -of json media/video/T01.mp4
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames,duration -of json media/video/T02.mp4
python scripts/verify.py --media
```

| 成片 | 公開 MP4 位元組數 | 視訊幀數 | 視訊秒數 | 音訊秒數 | 影像串流 SHA-256 前 16 碼 |
|---|---:|---:|---:|---:|---|
| T01 | 7,131,090 | 124 | 5.166667 | 5.166656 | `32f65e25baee30d6` |
| T02 | 16,272,362 | 362 | 15.083333 | 15.075000 | `35e29e045bcf83b8` |

容器欄位可用 ffprobe 檢查。`--media` 另做完整解碼與影音雜湊核對。這批資料沒有渲染時的逐秒功率、溫度和風扇紀錄，沒有把其他主機的讀值當成本機資料。

<a id="template"></a>
## 08　新實驗紀錄範本

把下表複製到自己的新筆記。先寫下判斷準則，留下沒改善、執行失敗和時間缺漏的欄位。新增檔案可放 `local/`，避免改動已驗證的樣本。

| 欄位 | A 原設定 | B 調整後 |
|---|---|---|
| 日期、時區、ID、想確認的問題 | | |
| 軟硬體版本、模型檔名與 SHA-256 | | |
| 提示詞檔、參考圖、音訊、種子 | | |
| 寬高、fps、幀數、步數、採樣器、scheduler | | |
| CFG 或 guider、shift、LoRA 格式與強度、Spark | | |
| 快取、同時執行的工作、計時起訖與秒數 | | |
| 峰值顯存、分階段時間、錯誤訊息 | | |
| 原片、工作流 JSON、幀號、同幀截圖 | | |
| 預定檢查部位、實際觀察、其他副作用 | | |
| 第二個種子結果、未控制因素、採用理由 | | |

[回首頁](../README.md) · [實驗筆記](experiments.md) · [模型和設定](reproduce.md)

