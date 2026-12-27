# MiniMax H3 影片實測｜RTX 3080 20 GiB 上的 ComfyUI 與 Tela

**新增靶場畫質調整。** [5070 Ti 的兩個種子比較](docs/rtx5070ti-range-quality.md)顯示影像 shift 12 的抽查畫面重影較少。

**新增 RTX 5070 Ti 16 GB 實測。** [九個題材的兩張顯卡耗時比較](docs/rtx5070ti.md)。

**四步生成有殘影，先查 Turbo LoRA 和掛載強度。** ComfyUI 的 15 秒人物片仍有雙影時，可先試影像 shift 12、音訊 3。<br>
**快速試片我選 Tela，逐節點排查與分享工作流我選 ComfyUI。** 這台機器的九組配對都是 Tela 較快，畫質則要看題材與設定。

<a id="observations"></a>
## 01　影響影片品質的關鍵因素

- **步數、LoRA 格式與強度。** 街拍固定四步，掛上 Turbo v1.3 後背包殘影減少。用 Tela 0.5.24 跑狐狸時，本次 PEFT 檔設 `1.0` 只產生彩色雜訊。這份檔案用 `0.0625`、轉換版用 `1.0`，兩支片的影音串流相同。[街拍](media/pairs/P01.png) · [錯誤強度](media/pairs/P30.jpg) · [兩種格式](media/pairs/P09.jpg)
- **片長與影像 shift。** ComfyUI 靶場用 6/3 時，124 幀短片沒有持續雙影，362 幀長片卻有。長片固定四步、Euler、Turbo v1.3，把影像 shift 從 6 調到 12、音訊維持 3，兩個種子的手臂重影都減少。[片長](media/pairs/P18.jpg) · [兩個種子](media/range-timeline.jpg)
- **採樣器。** 狐狸毛色分塊時，固定 shift 比較 `res_multistep` 和 Euler。兩組都是 Euler 的毛髮與水面紋理較連續。[6/3 對照](media/pairs/P14.jpg) · [12/3 對照](media/pairs/P15.jpg)
- **提示詞的焦點與運鏡。** 螢幕清楚、遠景失焦，先查對焦目標。車身清楚、岩壁沿移動方向拉長，先查跟拍方式。這兩組也改了構圖或場景，無法拆出單一因素的效果。[街拍螢幕](media/pairs/P05.jpg) · [飛車跟拍](media/pairs/P06.jpg)

<a id="comparison"></a>
## 02　ComfyUI 和 Tela 怎麼選

| 比較項目 | ComfyUI 0.46.0 | Tela 0.5.24 |
|---|---|---|
| 我會用在 | 檢查 LoRA 開關、追蹤 shift 接線、分享[節點圖](workflows/comfyui/) | 用[固定參數](workflows/tela.json)換提示詞、批次試片、查分階段耗時 |
| 5.17 秒成片，4 題 | 中位耗時 **209.8 秒** | 中位耗時 **105.0 秒** |
| 15.08 秒成片，5 題 | 中位耗時 **1,379.4 秒** | 中位耗時 **394.1 秒** |
| 字母教學，第 336 幀 | C05 把 D 配成星星 | T05 把 D 配成鴨子 |
| 茶歇台詞，自動轉錄 | C08 辨識到末句 1 次，符合腳本 | T08 辨識到末句 2 次，需回聽確認 |

**本次 ComfyUI 的中位耗時，短片約為 Tela 的 2.0 倍，長片約 3.5 倍。** 兩邊的模型量化、快取、部分 shift 和計時方式不同。個別片段的錯誤也不足以判斷哪套工具的整體畫質較好。[第 5 列配圖](media/engines-2.jpg) · [台詞時間點](docs/experiments.md) · [九題耗時](#timings) · [兩套工作流設定](#machine)

### 狐狸與靶場的實測畫面

2026 年 12 月 19 日，我用一張 RTX 3080，在 Windows 11 上重跑 [ikum 的 LCZ 3650 首篇](https://lcz.me/topic/3650/1)裡的狐狸和靶場。狐狸 124 幀，Tela 回報 **97.16 秒**。靶場 362 幀，回報 **375.11 秒**。兩次都命中文字快取。若把程式啟動到退出一起計入，分別是 **100.07 和 380.97 秒**。

[狐狸原片 5.17 秒](media/video/T01.mp4) · [靶場原片 15.08 秒](media/video/T02.mp4) · [25 秒故障對照](media/video/guide.mp4) · [全部 30 組前後圖](docs/runs.md) · [模型下載與復現](docs/reproduce.md)

[![上排為狐狸第 93 幀，下排為靶場第 152 幀。左欄 Tela，右欄 ComfyUI，皆為本機生成。](media/engines-1.jpg)](media/engines-1.jpg)

左欄是本機 Tela，右欄是本機 ComfyUI。狐狸取第 93 幀，靶場取第 152 幀。兩邊使用同一份提示詞檔與種子，採用不同量化和載入方式。靶場的影像 shift 也不同。

下載專案並解壓後，雙擊 [index.html](index.html) 即可離線閱讀。選「狐狸與靶場」可跳幀看原片、查看計時行或下載單筆 JSON。選「對照圖」可用拉桿比對同一幀。

[畫質因素](#observations) · [ComfyUI 與 Tela](#comparison) · [平台](#machine) · [計時總表](#timings) · [狐狸](#fox) · [靶場](#range) · [調參](#tuning) · [社群數字](#community) · [顯存](#memory) · [重跑](#replay) · [限制](#limits) · [證據索引](#evidence)

<a id="machine"></a>
### 測試機與兩套工作流

| 項目 | 本機紀錄 |
|---|---|
| 顯示卡 | GeForce RTX 3080，20,480 MiB，sm_86，驅動 610.88 |
| CPU 與記憶體 | 單顆 Xeon E5-2666 v3，10 核 20 執行緒，可見約 127.8 GiB |
| 系統 | Windows 11 Home 10.0.26300，台灣時間 UTC+8 |
| Tela | [0.5.24 Windows cu134](https://github.com/sfumato-ai/tela/releases/tag/v0.5.24)，以 `tela render` 逐支執行 |
| ComfyUI | [0.46.0](https://github.com/Comfy-Org/ComfyUI/releases/tag/v0.46.0)，Python 3.13.14、PyTorch 2.14.1+cu130，按工作流提交 |
| 共同輸出 | 1344×768，24 fps，原生音訊，H.264、CRF 16、AAC |

九個題材各取一對主測成片。以下列出 T01–T09、C01–C09，另有單項調整的實驗。

| 設定 | Tela | ComfyUI |
|---|---|---|
| 主模型 | MiniMax H3 FL2VA INT4，W4A8 | FL2VA pruned INT8 ConvRot |
| 文字編碼器 | Qwen3-VL 32B INT4，W4A8 | Qwen3-VL 32B NVFP4 AWQ |
| 影像解碼、音訊 | INT8 ConvRot、FP32 | INT8 ConvRot、FP32 |
| 四步 Turbo v1.3 | PEFT × 0.0625，`branch` | 轉換版 × 1.0，開關為真 |
| 採樣與引導 | Euler，CFG 1，6/3 | Euler，simple，BasicGuider，6/3 或 12/3 |
| 注意力 | Spark top-k 0.15，日誌記錄 1 步 Dense | PyTorch attention |

[10 個模型的檔名、大小、固定版本連結](docs/reproduce.md) · [安裝包與執行檔雜湊](data/evidence.json) · [所有模型 SHA-256](data/models.json)

<a id="timings"></a>
## 03　45 次完成紀錄，時間怎麼算

本輪 Tela 18 次、ComfyUI 27 次。另保留舊街拍 T00、錯誤強度 D01，這兩次不列入本輪統計。45 支片共 10,340 幀。T01 與 T17 的影像和聲音串流各自相同，合計 44 組不同的影音雜湊。

**排程時要用目標片長估算。** 同一個街拍提示詞 T03→T12，幀數變成 2.92 倍，整體時間變成 3.95 倍，DiT 去噪時間變成 4.88 倍。[同秒數的構圖變化](media/pairs/P04.jpg)

| 片長 | 每套主測樣本數 | Tela 中位秒數（範圍） | ComfyUI 中位秒數（範圍） |
|---|---:|---:|---:|
| 124 幀，5.17 秒 | 4 | 105.0（96.6–112.9） | 209.8（204.7–277.5） |
| 362 幀，15.08 秒 | 5 | 394.1（375.1–427.3） | 1,379.4（1,375.3–1,394.5） |

表中使用九題各一對，共 18 支。每個組合只選一次，範圍來自不同題材。若同一個長鏡頭預留三次生成，按中位數估算約需 **19.7 分鐘**或 **69.0 分鐘**，另加排隊、試錯和剪輯。

![九個題材的單次實測秒數，上下兩組刻度不同](media/times.svg)

<details>
<summary>展開 18 次 Tela 的快取、文字編碼、DiT、VAE、總耗時、命令用時與峰值顯存</summary>

| ID | 題材 | 幀 | 步 | 快取 | 文字 | DiT | VAE | 總計 | 命令 | GiB |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| [T01](docs/runs.md#t01) | 狐狸 | 124 | 4 | hit | 0.01 | 67.83 | 11.36 | 97.16 | 100.07 | 17.83 |
| [T02](docs/runs.md#t02) | 靶場 | 362 | 4 | hit | 0.01 | 323.46 | 32.80 | 375.11 | 380.97 | 18.21 |
| [T03](docs/runs.md#t03) | 街拍 | 124 | 4 | hit | 0.00 | 67.21 | 11.33 | 96.60 | 99.70 | 17.87 |
| [T04](docs/runs.md#t04) | 峽谷飛車 | 124 | 4 | miss | 15.66 | 67.86 | 11.42 | 112.88 | 116.55 | 17.94 |
| [T05](docs/runs.md#t05) | 字母教學 | 362 | 4 | miss | 17.20 | 356.31 | 32.87 | 427.29 | 433.17 | 19.40 |
| [T06](docs/runs.md#t06) | 音樂快剪 | 362 | 4 | miss | 16.26 | 323.90 | 32.98 | 393.30 | 399.58 | 20.00 |
| [T07](docs/runs.md#t07) | 工程師對話 | 124 | 4 | miss | 15.91 | 66.93 | 11.36 | 112.87 | 115.35 | 17.87 |
| [T08](docs/runs.md#t08) | 陶藝師茶歇 | 362 | 4 | miss | 16.30 | 324.90 | 33.25 | 394.09 | 401.44 | 20.00 |
| [T09](docs/runs.md#t09) | 攝影棚笑場 | 362 | 4 | miss | 16.21 | 328.75 | 33.60 | 398.09 | 403.59 | 20.00 |
| [T10](docs/runs.md#t10) | 街拍 | 124 | 4 | miss | 15.88 | 101.33 | 11.37 | 146.91 | 149.92 | 17.60 |
| [T11](docs/runs.md#t11) | 街拍 | 124 | 24 | hit | 0.01 | 572.61 | 11.25 | 599.54 | 603.05 | 18.12 |
| [T12](docs/runs.md#t12) | 街拍 | 362 | 4 | hit | 0.00 | 328.25 | 32.94 | 381.19 | 388.19 | 18.74 |
| [T13](docs/runs.md#t13) | 街拍肩後 | 124 | 4 | miss | 15.95 | 67.15 | 11.34 | 112.97 | 115.83 | 17.94 |
| [T14](docs/runs.md#t14) | 固定跟車 | 124 | 4 | miss | 15.96 | 85.16 | 14.30 | 134.28 | 139.03 | 19.82 |
| [T15](docs/runs.md#t15) | 狐狸 | 124 | 4 | hit | 0.00 | 62.05 | 11.42 | 89.06 | 92.30 | 18.00 |
| [T16](docs/runs.md#t16) | 狐狸 | 124 | 4 | hit | 0.00 | 68.48 | 11.35 | 99.48 | 102.31 | 18.12 |
| [T17](docs/runs.md#t17) | 狐狸 | 124 | 4 | hit | 0.00 | 68.92 | 11.51 | 99.23 | 102.11 | 18.22 |
| [T18](docs/runs.md#t18) | 狐狸 | 124 | 4 | hit | 0.00 | 69.76 | 11.42 | 99.24 | 102.35 | 17.86 |

`文字`、`DiT`、`VAE` 只涵蓋部分階段。`總計` 取 `[tela:perf] total`，`命令` 取啟動至退出的外部計時，時間單位都是秒。表中的 0.00 保留日誌精度。空白表示沒量到，不能當成零。

</details>

ComfyUI 計時從 `execution_start` 到 `execution_success`，不含前方排隊。不同引擎、快取、精度與工作流的數字只能用來估算這台機器的等待時間。[45 次逐筆明細](docs/runs.md) · [原始 CSV](data/runs.csv) · [重算中位數](docs/method.md)

<a id="fox"></a>
## 04　狐狸｜先處理整片雜訊，再看耳緣和溪水

[本機 T01 原片](media/video/T01.mp4) · [無 LoRA 的 T15](media/video/T15.mp4) · [論壇作者影片](https://www.youtube.com/watch?v=AW8ypMpGpOw) · [提示詞](prompts/fox.txt) · [C01 節點圖](workflows/comfyui/C01-fox-v13-euler6-124f.json)

[![同一份 PEFT 檔案在 Tela 0.5.24，左邊強度 1.0 是彩色雜訊，右邊 0.0625 有狐狸](media/pairs/P30.jpg)](media/pairs/P30.jpg)

這支片的參數為 124 幀、4 步、Euler、6/3、種子 20261128。查到這份 PEFT 檔頭的 `alpha=8`、rank 128，本版載入器讀取的欄位則是 `lora_alpha`。本次按 `8 ÷ 128 = 0.0625` 調整。換成檔名含 `comfyui` 的 v1.3 轉換版，仍在 Tela 用強度 1.0 執行 T17。T01 與 T17 的 H.264 和 AAC 各自雜湊相同。[縮放規則、證據與適用範圍](docs/experiments.md)

| 工作 | 文字編碼 | DiT | VAE | 總計 | 命令用時 | 峰值 |
|---|---:|---:|---:|---:|---:|---:|
| T01 狐狸 | 0.01 秒 | 67.83 秒 | 11.36 秒 | 97.16 秒 | 100.07 秒 | 17.83 GiB |

DiT 占回報總時間 69.8%。每產出一秒影片約花 18.81 秒。第 93 幀可看耳緣、鬍鬚與水面反光。[P07 四步有無 Turbo](media/pairs/P07.png) · [P14 固定 6/3 換採樣器](media/pairs/P14.jpg)

<a id="range"></a>
## 05　靶場｜15 秒長片，排查重疊手臂

[本機 T02 原片](media/video/T02.mp4) · [論壇作者影片](https://www.youtube.com/watch?v=N5rNLrOLp-Y) · [提示詞](prompts/range.txt) · [C02 節點圖](workflows/comfyui/C02-range-v13-euler12-362f.json)

| 工作 | 文字編碼 | DiT | VAE | 總計 | 命令用時 | 峰值 |
|---|---:|---:|---:|---:|---:|---:|
| T02 靶場 | 0.01 秒 | 323.46 秒 | 32.80 秒 | 375.11 秒 | 380.97 秒 | 18.21 GiB |

T02 實際為 362 幀、15.083 秒。DiT 占 86.2%，每產出一秒影片約花 24.87 秒。狐狸和靶場的內容不同，要隔離片長因素可回看同一題材的 T03、T12。

**另外做了兩個種子的 ComfyUI 對照。** 以下四支全部是 ComfyUI，維持四步、Euler、Turbo v1.3 和 362 幀。斜線前是影像 shift，後面是音訊 shift。

| 種子 | 6/3 | 12/3 | 同一幀 |
|---|---|---|---|
| 20261128 | C11，1,447.690 秒 | C02，1,379.396 秒 | [P16，f152](media/pairs/P16.png) |
| 20261129 | [C25，1,377.524 秒](media/video/C25.mp4) | [C26，1,419.434 秒](media/video/C26.mp4) | [P19，f152](media/pairs/P19.png) |

[![靶場兩種子與兩種 shift 在第 1、5、9、13 秒的同幀畫面](media/range-timeline.jpg)](media/range-timeline.jpg)

第 5、9、13 秒，兩個種子的 6/3 版本都出現第二層手臂或肩線。12/3 同時點的主要輪廓較單一。兩組的耗時一減一增，沒有一致的速度方向。短片[街拍 P23](media/pairs/P23.jpg) 和[狐狸 P13](media/pairs/P13.jpg) 看不出同等改善。

<a id="tuning"></a>
## 06　哪些參數值得先測

| 核對項 | 本機調整 | 量測或畫面 | 下次怎麼做 |
|---|---|---|---|
| 步數 | T00→T11，無 LoRA，4→24 步 | [背包重影減少](media/pairs/P02.jpg)，T11 用 599.54 秒，T00 無計時 | 比較時保留 CFG 1 的條件 |
| Turbo | T00→T10，四步 Dense | [外套與路面的殘影減少](media/pairs/P01.png)，T10 用 146.91 秒 | 先核對 LoRA 開關和強度 |
| Spark | T10→T03，Dense→0.15 | [DiT 101.33→67.21 秒](media/pairs/P03.jpg)，少 33.7% | 兩次快取狀態不同，分開看文字與去噪 |
| top-k | T01→T18，0.15→0.20 | [DiT 67.83→69.76 秒](media/pairs/P10.jpg)，楓葉位置改變 | 一次相差 1.93 秒，尚無重複測量 |
| 採樣器 | C21→C01，固定 6/3 | [res_multistep→Euler](media/pairs/P14.jpg)，毛色分塊減少 | 再看 [12/3 的同類對照](media/pairs/P15.jpg) |
| 機位 | T03→T13、T04→T14 | [螢幕對焦](media/pairs/P05.jpg)、[跟車](media/pairs/P06.jpg)改變了清楚的區域 | 場景與動作也改了，保留多重變因說明 |

[![舊街拍和增加 Turbo 的第 12 幀。左側背包與地面殘影明顯](media/pairs/P01.png)](media/pairs/P01.png)

[左片 T00](media/video/T00.mp4) · [右片 T10](media/video/T10.mp4) · [街拍提示詞](prompts/street.txt) · [30 組調整前後圖與 JSON](docs/runs.md)

### 對照原文的三個選項

| 項目 | [ikum 首篇第六節](https://lcz.me/topic/3650/1) 的紀錄 | 本機可核對的範圍 |
|---|---|---|
| 四步降到三步 | 640×1152 短片少花約 15 秒，作者觀察到人臉重疊 | 本機未跑三步，四步未掛 LoRA 就能出現重影，不能據症狀單獨推定原因 |
| top-k 0.15 搭配 INT4 解碼 | 640×1152 長片的兩項調整合計少 27.2 秒 | 本機固定 INT8 解碼，未測 INT4 畫質和速度 |
| CUDA Graph | 作者嘗試開啟，實際遭 Spark 重分塊停用 | 本機 18 次中只有 T11 顯示啟用。[逐類統計與原始欄位](docs/method.md#cuda) |

<a id="community"></a>
## 07　把論壇和本機數字分開讀

以下均以秒表示。論壇組引用 [LCZ 3650 首篇的實測表與第七節](https://lcz.me/topic/3650/1)，其他顯示卡是作者彙整的社群值。狐狸與靶場文字來自 [LCZ 3373 工作流](https://lcz.me/topic/3373) 的節點 7。[提示詞逐字核對與原始 JSON](SOURCES.md)

| 來源與環境 | 狐狸 | 靶場 | 解讀條件 |
|---|---:|---:|---|
| 本機 3080，Tela 0.5.24 | 97.16 | 375.11 | T01、T02，INT8 影像解碼，文字快取命中 |
| 本機 3080，ComfyUI 0.46.0 | 211.767 | 1,379.396 | C01、C02，模型與計時方式不同 |
| ikum 的 3080，Tela 0.5.1 | 112.9 | 464.5 | R10、R11 |
| ikum 的 3080，調整後 | 99.6 | 435.5 | R12、R13，包含 INT4 影像解碼 |
| 社群 4090D 48 GB | 108 | 644 | 轉引，以分秒換算 |
| 社群 5070 Ti | 126 | 863 | 轉引，以分秒換算 |
| 社群 7900 XTX | 415 | 2,803 | 轉引，以分秒換算 |

論壇主機是 Ubuntu 22.04.5、雙路 X99，與這裡的單 CPU Windows 主機不同。其他顯示卡沒有在本機交叉測試。同樣種子、解析度與步數仍無法排除量化、採樣器、快取與軟體版本的差別，因此不依此給顯示卡排名或採購結論。

<a id="memory"></a>
## 08　20 GiB 顯存如何分配

18 次 Tela 工作中，12 次短片都常駐 50 個 DiT 區塊。6 次長片在取樣時有 9–19 個區塊採用串流。下表的「常駐」取自 `tela:perf vram_plan`，峰值取自 `peak_vram`。

| 工作 | 幀數 | 常駐 / 總區塊 | 串流區塊 | 峰值 GiB |
|---|---:|---:|---:|---:|
| T01 狐狸 | 124 | 50 / 50 | 0 | 17.83 |
| T02 靶場 | 362 | 31 / 50 | 19 | 18.21 |
| T03 街拍 | 124 | 50 / 50 | 0 | 17.87 |
| T12 街拍 | 362 | 34 / 50 | 16 | 18.74 |
| T08 茶歇 | 362 | 41 / 50 | 9 | 20.00 |

T02 啟動畫面曾顯示 `50/50`。開始取樣後，`dit_stream` 和最終計時都記錄為 `31/50`。只截開機畫面會漏掉長片的調整。[完整記憶體紀錄與判讀](docs/method.md#memory)

**快取會影響第一次等待時間。** 9 次命中的文字編碼為 0.00–0.01 秒，另 9 次未命中為 15.66–17.20 秒，中位數 15.96 秒。這是不同工作的分布，不能直接把中位數加到每支影片當作冷啟動實測。

<a id="replay"></a>
## 09　重跑狐狸與靶場

先按[下載清單](docs/reproduce.md)放好模型。以下用 Windows 範例路徑，先看命令和檢查檔案。單獨執行以下三行不會產生影片。

```powershell
python scripts/verify.py
python scripts/replay.py T01 --models D:/models --tela D:/tela/bin/tela.exe --check-models
python scripts/replay.py T02 --models D:/models --tela D:/tela/bin/tela.exe
```

確認預覽後，再選需要的一行執行。輸出、日誌與退出狀態會寫入 `local/` 下的新資料夾。

```powershell
python scripts/replay.py T01 --models D:/models --tela D:/tela/bin/tela.exe --run
python scripts/replay.py T02 --models D:/models --tela D:/tela/bin/tela.exe --run
```

[完整 Tela 參數](workflows/tela.json) · [可直接載入的 ComfyUI 節點圖](workflows/comfyui/) · [API JSON](workflows/comfy-api.json) · [11 份提示詞](prompts/)

<a id="limits"></a>
## 10　還沒解決的問題

- **畫面能看清楚，內容仍會出錯。** [攝影棚](media/pairs/P22.jpg) 換 Turbo 版本後多出兩人。[字母教學](media/engines-2.jpg) 在 f252 拼成 DUH，f336 的 D 下方仍可能是星星。
- **要單獨驗收音軌。** 本機狐狸、靶場原音的 RMS 分別比作者示範低約 14.0 dB、11.3 dB。[量測與試調結果](docs/method.md#audio)保留原音與調整後的差別。茶歇還出現[重複台詞的轉錄紀錄](docs/experiments.md)。
- **檔案大小對，模型仍可能損壞。** 本輪有一個 20.97 GB 的權重，尾端約 19.83 GB 全為零，載入時報 JSONDecodeError。[修復前後 SHA-256 與重跑結果](docs/experiments.md#int8)
- **測試範圍。** 原文另測三步、INT4 影像解碼、其他解析度與常駐服務。本機本輪固定 1344×768、INT8 影像解碼，以 CLI 執行 Tela。沒有測三步、八步、Tela serve 吞吐量或多工作併發。未保留渲染當下逐秒功耗與溫度，無法計算耗電成本。

<a id="evidence"></a>
## 11　從結論查回原始紀錄

| 想確認的問題 | 對應檔案 |
|---|---|
| 何時開始、花多久、哪一組失敗 | [逐次索引](docs/runs.md) · [47 筆 CSV](data/runs.csv) · [計時行、事件、舊片與故障](data/evidence.json) |
| 具體改了哪個設定 | [30 組差異與影格 SHA-256](data/pairs.json) · [案例筆記](docs/experiments.md) |
| 核對安裝包、模型與成片 | [檔案核對](docs/method.md#proof) · [模型雜湊](data/models.json) · [整包清單](SHA256SUMS) |
| 比對畫面 | [狐狸與靶場](media/engines-1.jpg) · [街拍與字母](media/engines-2.jpg) · [飛車、快剪與三組對話](media/engines-3.jpg) |
| 下一輪製片 | [拍攝與交片檢查表](docs/experiments.md#checklist) · [實驗紀錄範本](docs/method.md#template) · [來源與授權](SOURCES.md) |

七支 MP4 維持原始 H.264 和 AAC 串流，移除電腦路徑和生成標籤。另有一支剪輯、縮放與音量調整過的 25 秒導覽。安裝 FFmpeg 後，`python scripts/verify.py --media` 可離線檢查八支片。專案不含模型權重與論壇作者的影片。

