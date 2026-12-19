# 復現一組實驗

[首頁](../README.md) · [逐次設定](runs.md) · [故障案例](experiments.md) · [計時和檔案格式](method.md)

## 01　先用現成影片，無須 GPU

下載完整專案後解壓縮。在檔案總管直接開 `index.html`，選 P01 街拍、P07 狐狸或 P19 靶場。這三組都附兩支 MP4。網頁不會對本機生成服務發出請求。

在專案根目錄開終端機。腳本使用 Python 3.10 以上的標準函式庫。下列前兩條只讀檔案。

```shell
python scripts/verify.py
python scripts/replay.py --list
python scripts/replay.py C26 --export
```

第三條把單一 API 工作流存為 `local/C26.api.json`，遇到同名檔案會停止。匯出不會生成影片。`--run` 才會執行 Tela 或向本機 ComfyUI 送出一筆工作。

下載的影片可直接看[狐狸 T01](../media/video/T01.mp4)和[靶場 T02](../media/video/T02.mp4)。`python scripts/verify.py --report` 只讀已保存紀錄並重算表格。詳見[核對方式](method.md#proof)。

### 自己截同一幀

準備含 `drawtext` 的 [FFmpeg 與 ffprobe](https://ffmpeg.org/download.html)，放在 PATH。擷取工具自動找 Windows 微軟正黑體、Linux Noto Sans CJK 或 macOS 蘋方，亦可用 `--font` 指定字型。

```shell
python scripts/verify.py --report
python scripts/verify.py --media
python scripts/frames.py P01
python scripts/frames.py P07
python scripts/frames.py P19
```

`--media` 逐支解碼八個 MP4，核對影音雜湊、幀數及已收錄的三組 PNG 與來源影格。`frames.py` 將新圖放進 `local/`，保留舊檔。例 P19 讀兩支影片的 f152，畫面各維持 1344×768。

其他對照可在重跑後傳入自己的 A、B 原片。下例請先放入 C11 和 C02，順序見[索引](runs.md)。圖上的參數、時間標籤來自存檔，若更換實驗條件須自行更新標籤。

```shell
python scripts/frames.py P16 local/C11.mp4 local/C02.mp4 --out local/recheck.png
```

## 02　實際環境

| 項目 | 已記錄值 |
|---|---|
| 系統 | Windows 11 Home 10.0.26300，Asia/Taipei |
| CPU、RAM | Xeon E5-2666 v3，10 核 20 執行緒，系統可見約 127.8 GiB |
| GPU | 1 張 GeForce RTX 3080，20,480 MiB，sm_86，驅動 610.88 |
| [Tela 0.5.24](https://github.com/sfumato-ai/tela/releases/tag/v0.5.24) | `tela-windows-x86_64-cu134.zip`，執行檔與封裝內 `bin/tela.exe` 的 SHA-256 相符 |
| [ComfyUI 0.46.0](https://github.com/Comfy-Org/ComfyUI/releases/tag/v0.46.0) | Windows portable，前端 1.59.6，Python 3.13.14，PyTorch 2.14.1+cu130，PyTorch attention |
| 其餘 | comfy-kitchen 0.2.41，comfy-aimdo 0.6.0，量測與截圖 FFmpeg 9.1 |

[環境紀錄](../data/evidence.json) 保留版本對應的提交與本機檔案雜湊。步驟用相同設定重跑，硬體、套件、預設值與編碼版本改變，仍可能得到不同像素和耗時。安裝時請依該版本的官方說明。

## 03　只下載要跑的模型

表內連結指向固定版本的檔案頁。將下載的檔案依表放到同一個模型根目錄下，維持英文檔名。檔案大小用十進位 GB，單一資料夾可以共用重複的 VAE 和 LoRA。請先閱讀各發布方條款。

| 編號 | 用途 | 目錄 | 原檔名與版本連結 | GB |
|---|---|---|---|---:|
| 01 | Tela 主模型 | `diffusion_models/` | [minimax-h3-fl2va-int4.safetensors](https://huggingface.co/sfumato-ai/MiniMax-H3-INT4/blob/8d84e5ea06fcb341efb78478c2f5a947452f34d9/dit/minimax-h3-fl2va-int4.safetensors) | 11.774 |
| 02 | Tela 文字編碼器 | `text_encoders/` | [qwen3vl_32b_minimax_h3_int4.safetensors](https://huggingface.co/sfumato-ai/MiniMax-H3-INT4/blob/8d84e5ea06fcb341efb78478c2f5a947452f34d9/text_encoders/qwen3vl_32b_minimax_h3_int4.safetensors) | 14.725 |
| 03 | Tela 清單中的影像 VAE | `vae/` | [minimax_h3_video_vae_fp16.safetensors](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/4b53a35191437de05370da548e59aeabe2a5a09a/vae/minimax_h3_video_vae_fp16.safetensors) | 5.208 |
| 04 | 共用影像解碼 | `vae/` | [minimax_h3_video_vae_int8_convrot.safetensors](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/4b53a35191437de05370da548e59aeabe2a5a09a/vae/minimax_h3_video_vae_int8_convrot.safetensors) | 2.811 |
| 05 | 共用音訊 VAE | `vae/` | [minimax_h3_audio_vae_fp32.safetensors](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/4b53a35191437de05370da548e59aeabe2a5a09a/vae/minimax_h3_audio_vae_fp32.safetensors) | 0.605 |
| 06 | Turbo v1.3 PEFT | `loras/` | [minimax_h3_fl2v_turbo_4step_v1.3_768p_bf16.safetensors](https://huggingface.co/lightx2v/Minimax-h3-Turbo/blob/ff0edf44b7a96e1b1b4a0c84287dfe9f6a7d133e/minimax_h3_fl2v_turbo_4step_v1.3_768p_bf16.safetensors) | 1.384 |
| 07 | ComfyUI 主模型 | `diffusion_models/` | [minimax_h3_fl2va_pruned_int8_convrot.safetensors](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/4b53a35191437de05370da548e59aeabe2a5a09a/diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors) | 20.970 |
| 08 | ComfyUI 文字編碼器 | `text_encoders/` | [qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/4b53a35191437de05370da548e59aeabe2a5a09a/text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors) | 15.687 |
| 09 | Turbo v1.3 轉換版 | `loras/` | [minimax_h3_fl2v_turbo_4step_v1.3_768p_comfyui_bf16.safetensors](https://huggingface.co/lightx2v/Minimax-h3-Turbo/blob/ff0edf44b7a96e1b1b4a0c84287dfe9f6a7d133e/minimax_h3_fl2v_turbo_4step_v1.3_768p_comfyui_bf16.safetensors) | 1.956 |
| 10 | Turbo v1.0 轉換版 | `loras/` | [minimax_h3_fl2v_turbo_4step_v1.0_768p_comfyui_bf16.safetensors](https://huggingface.co/lightx2v/Minimax-h3-Turbo/blob/ff0edf44b7a96e1b1b4a0c84287dfe9f6a7d133e/minimax_h3_fl2v_turbo_4step_v1.0_768p_comfyui_bf16.safetensors) | 1.956 |

| 目的 | 代表 ID | 檔案編號 | GB |
|---|---|---|---:|
| Tela，v1.3 PEFT | [T01](runs.md#t01) | 01、02、03、04、05、06 | 36.507 |
| Tela，v1.3 轉換版 | [T17](runs.md#t17) | 01、02、03、04、05、09 | 37.079 |
| ComfyUI，v1.3 | [C01](runs.md#c01) | 07、08、04、05、09 | 42.030 |
| ComfyUI，v1.0 | [C19](runs.md#c19) | 07、08、04、05、10 | 42.030 |

T01 與 C01 去重後共 75.120 GB。十個模型合計 77.076 GB。這是本機曾用的檔案庫大小，沒有包括程式、快取、磁碟暫存及輸出。只重跑 C25、C26 時，下載 C01 那一列即可。

Tela 的清單含 FP16 影像 VAE，這輪純文字輸入實際解碼為 `vae-video-dec=int8`。未測移除 FP16 檔後能否啟動，腳本按原始檔案庫檢查。所有模型的位元組數及 SHA-256 已與發布方紀錄逐檔核對，見 [models.json](../data/models.json)。權重沒有收進本專案。

### 先驗證一組

以下假設模型根為 `D:/models`，內有 `diffusion_models/`、`text_encoders/`、`vae/` 和 `loras/`。請換成自己的路徑。只用 `--check-models` 會讀取該筆所有模型完整內容並列出執行預覽。

```shell
python scripts/replay.py T01 --models D:/models --check-models
python scripts/replay.py C26 --models D:/models --check-models
```

## 04　ComfyUI 重跑靶場

1. 在 ComfyUI 設定相同模型根目錄，確認重啟後能選到這五個檔案。`--models` 在本專案只負責預覽與檢查，已啟動的伺服器有自己的模型設定。
2. 將 [C25 影像 shift 6](../workflows/comfyui/C25-range-v13-euler6-s20261129-362f.json) 拖進 ComfyUI。確認節點 5 強度 1、節點 6 開關為真、節點 7 長度 362、節點 8 種子 20261129 且生成後固定。按一次執行。
3. 再開 [C26 影像 shift 12](../workflows/comfyui/C26-range-v13-euler12-s20261129-362f.json)。保留同一個種子、LoRA、步數和採樣器。按一次執行。
4. 檢查第 152 幀與第 1、5、9、13 秒的耳罩和手臂。對照 [P19](../media/pairs/P19.png) 與[靶場時間表](../media/range-timeline.jpg)。兩支都完成後，再評估是否要測另一個種子。

**接線要點。** C25 讓節點 6 接到 `MiniMaxH3SigmaShift`（17），再將 17 的輸出同時接到 `BasicScheduler`（10）與 `BasicGuider`（11）。C26 直接從 6 連到這兩個節點。本版 [MiniMaxH3 的預設值](https://github.com/Comfy-Org/ComfyUI/blob/v0.46.0/comfy/supported_models.py#L987-L1000) 是 12/3，因此 12/3 版本沒有 17。若改用其他版本，先核對預設值，再決定是否需要[明設兩個 shift](https://github.com/Comfy-Org/ComfyUI/blob/v0.46.0/comfy_extras/nodes_minimax_h3.py#L383-L429)。

- 27 份[編輯器 JSON](../workflows/comfyui/) 是本輪 API 圖的可編輯版本，保留固定種子。`Node 7` 名為 `MiniMaxH3ImageToVideo`，本輪沒有連參考圖片。
- [comfy-api.json](../workflows/comfy-api.json) 是以 ID 為鍵的多份 API 圖，不能把整包當一個節點圖拖入。匯出單一 ID 或直接用本專案的腳本。
- 共用設定有 `simple`、denoise 1.0、BasicGuider、原生音訊、H.264、CRF 16。CSV 的 CFG 欄位留白，這批工作流沒有單獨可調的 CFG。

### 用 API 送出單一工作，可略過

若已用介面跑完，無須再送。腳本預設連到 `127.0.0.1:8188`。本次工作站實際用 8190，以下以此示範。先在 ComfyUI 設好輸出目錄，例如使用啟動參數 `--output-directory` 指向專案下的 `local/comfy-output`。

```shell
python scripts/replay.py C26 --port 8190 --models D:/models --check-models --run
```

`--run` 發出一次請求後會存下 `local/C26-時間戳/request.json` 和 `submission.json`。有 prompt ID 只代表伺服器已接收。依終端機印出的 history 位置和 ComfyUI 佇列確認完成，影片由服務端寫入其輸出目錄。連線逾時先查佇列，避免重送。

## 05　Tela 重跑狐狸、靶場或街拍

本次的 Windows 版執行檔來自 0.5.24 發行包。下載對應程式後，先預覽展開的命令。以下第一行只檢查與預覽，第二行才真正執行 T01。路徑可含空白，請在命令列為這類路徑加上引號。

```shell
python scripts/replay.py T01 --models D:/models --tela D:/tela/bin/tela.exe --check-models
python scripts/replay.py T01 --models D:/models --tela D:/tela/bin/tela.exe --run
```

[Tela 配方](../workflows/tela.json) 包含 18 筆本輪設定、T00 和 D01。腳本替換 `{models}`、`{prompt}` 和 `{output}`，保留 `@` 讀取提示詞檔，以參數陣列呼叫執行檔。使用 `--offline`，不自動抓取模型。新片、命令、日誌和退出狀態寫入 `local/ID-時間戳/`。快取與暫存在 `local/`。`--run` 預設檢查模型檔案大小，可再加 `--check-models` 驗完整雜湊。

| 選擇 | 適合核對的變化 |
|---|---|
| T15 → T01 | 狐狸 124 幀，Spark 0.15，無 LoRA → PEFT v1.3 × 0.0625 |
| T01 → T17 | 相同狐狸，換 v1.3 轉換版 × 1.0，仍由 Tela 執行 |
| T00 → T10 | 街拍 124 幀，Dense，無 LoRA → PEFT v1.3 × 0.0625 |
| T10 → T03 | 固定街拍、4 步與 LoRA，Dense → Spark 0.15 |

T01–T09 使用 `dit=w4a8`、`text=w4a8`、INT8 影像解碼、Euler、CFG 1、4 步、6/3、Spark 0.15、`branch`。D01、T00、T11、T15 會先提示診斷用途。D01 曾產生整片雜訊，無須為了檢查此問題重新耗時生成。[直接看截圖](../media/pairs/P30.jpg)

### 對照論壇命令

[首篇原始參考](https://lcz.me/topic/3650/1)的執行環境是 Linux 與 Tela 0.5.1。這裡重建本機 0.5.24 的命令，保留量化、LoRA 完整檔名、強度、步數、shift、種子和音訊。下方 PowerShell 示範直接執行兩筆中的一筆，預設為 T02。若已跑過 `replay.py --run`，不用再跑這一段。

```powershell
$models = 'D:/models'
$tela = 'D:/tela/bin/tela.exe'
$caseId = 'T02'
$recipe = (Get-Content -LiteralPath ./workflows/tela.json -Raw -Encoding utf8 | ConvertFrom-Json).$caseId
$promptFile = (Resolve-Path -LiteralPath $recipe.input).Path
$jobName = $caseId + '-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff')
$job = (New-Item -ItemType Directory -Path (Join-Path ./local $jobName) -Force).FullName
$movie = Join-Path $job ($caseId + '.mp4')
$renderArgs = foreach ($token in $recipe.argv) {
    $token.Replace('{models}', $models).Replace('{prompt}', $promptFile).Replace('{output}', $movie)
}
& $tela @renderArgs
```

上段從 JSON 展開相同參數，沒有替換全域環境變數。需要保留快取位置、日誌和外部計時時，使用前述 `replay.py`。T01 與 T02 的命令只有提示詞、幀數和輸出檔不同。命令列重跑前先核對 `--lora` 末端為 `:0.0625:branch`。此值對應這批 PEFT 權重。[錯誤強度實測](../media/pairs/P30.jpg)

## 06　復現的邊界

- 兩個論壇提示詞保留原文。靶場來源 JSON 的長度欄為 360，本資料直接設 362。這版[節點的幀數規則](https://github.com/Comfy-Org/ComfyUI/blob/v0.46.0/comfy_extras/nodes_minimax_h3.py#L115-L151) 為 `17k + 5`，124 與 362 分別對應 k=7、21。未取得來源作者的本地執行歷史，不能單憑欄位斷定其輸出幀數。
- 三個對話題材重寫為原創角色，快剪只提交文字，沒有角色圖與參考音樂。請按本次實際的 [11 個提示詞](../prompts/) 復現。
- 本輪已核對原片內的參數、節點連線與固定種子。公開版工具做過離線核對與匯出測試，整理專案時未另跑一輪 GPU 生成。

[回首頁](../README.md) · [來源和授權範圍](../SOURCES.md) · [判斷生成是否改善](experiments.md)
