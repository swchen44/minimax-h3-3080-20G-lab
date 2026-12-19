# 來源、版本與分享範圍

[首頁](README.md) · [本機實測](docs/experiments.md) · [工作流](docs/runs.md) · [模型清單](docs/reproduce.md)

## 01　論壇的兩組資料

[ikum 在 LCZ 3650 的 Tela 測試](https://lcz.me/topic/3650/1) 使用 Ubuntu 22.04.5、雙路平台、RTX 3080 20 GB 與 Tela 0.5.1。本文參考其題材、種子 20261128、四步、Euler、6/3 與量化設定。作者的[狐狸示範](https://www.youtube.com/watch?v=AW8ypMpGpOw)和[靶場示範](https://www.youtube.com/watch?v=N5rNLrOLp-Y)只列連結。

| 題材 | LCZ 3650 表中數字 | 本機 Win11，Tela 0.5.24 | 本機圖 |
|---|---|---|---|
| 狐狸 124 幀 | R10 112.9 秒，R12 99.6 秒 | [T01](media/video/T01.mp4) 97.16 秒 | [P07](media/pairs/P07.png) |
| 靶場 362 幀 | R11 464.5 秒，R13 435.5 秒 | [T02](media/video/T02.mp4) 375.11 秒 | [第二列](media/engines-1.jpg) |

首頁跨卡比較的 4090D、5070 Ti 與 7900 XTX 數字，來自[首篇第七節](https://lcz.me/topic/3650/1)，依「分鐘 × 60 ＋ 秒」換算。它們沒有加入本機的 CSV 或統計。作者的優化組包含 INT4 VAE。本機 T01、T02 用 INT8 影像解碼，文字快取均命中。首篇命令與本機的 PEFT 檔名相同，沒有取得作者 LoRA 的 SHA-256，無法驗證二者是否為同一組位元。兩台電腦、軟體版本與工作條件不同，這張表只交代參考來源。曾以本機保存的示範檔量測[整段音訊 RMS](docs/method.md#audio)。未作跨主機的像素重現驗證。

[LCZ 3373 的跨卡討論](https://lcz.me/topic/3373) 提供另一組 ComfyUI 參考。原始提示詞取自下列兩份 JSON 的節點 7。保存的文字檔已與來源節點逐字核對，雜湊見 [source_checks](data/evidence.json)。

| 題材 | 來源工作流 | 本輪提示詞 | 來源節點 7 長度欄 | 本機主要長度 |
|---|---|---|---:|---:|
| 狐狸 | [原始 API JSON](https://upload.lcz.me/uploads/56c91b36-44fb-4702-a1a2-4b278377c040.json) | [fox.txt](prompts/fox.txt) | 124 | 124 |
| 靶場 | [原始封裝 JSON](https://upload.lcz.me/uploads/196c7a45-e319-49c1-a470-f484e2d61a50.json) | [range.txt](prompts/range.txt) | 360 | 362 |

這兩份參考圖使用 `res_multistep`、v1.0 四步 LoRA。靶場的節點圖在 `comfyui_api_workflow` 欄位內。本專案另存本機實際用過的 API 參數，並整理成有固定種子與接線的編輯器 JSON。主要組 C01–C09 改用 v1.3 和 Euler。保留[對照設定](docs/runs.md#comfy)供檢查。

## 02　其他題材從哪裡來

七個題材參考 [ZeroLu 的 awesome-minimax-h3](https://github.com/ZeroLu/awesome-minimax-h3/blob/main/README.md)。原作者連結按該清單所列。本次實際送入的文字以 `prompts/` 及其 SHA-256 為準。

| 題材 | 原帖 | 本輪用法 |
|---|---|---|
| 街拍 | [@aiwithaly](https://x.com/aiwithaly/status/2087102541146522089) | [原提示詞](prompts/street.txt)與[本機肩後版](prompts/street-lcd.txt) |
| 峽谷飛車 | [@umesh_ai](https://x.com/umesh_ai/status/2082499539735588916) | [原提示詞](prompts/speeder.txt)與[本機跟車版](prompts/speeder-steady.txt) |
| 字母教學 | [@umesh_ai](https://x.com/umesh_ai/status/2084227244533411987) | [原提示詞](prompts/abc.txt) |
| 音樂快剪 | [@aimikoda](https://x.com/aimikoda/status/2086553240448241802) | [原文字](prompts/beat.txt)，未附角色與音樂素材 |
| 工程師對話 | [@venturetwins](https://x.com/venturetwins/status/2084353489061499021) | [新角色與腳本](prompts/coding.txt) |
| 陶藝師茶歇 | [@TechieBySA](https://x.com/TechieBySA/status/2084600512180113820) | [新角色與腳本](prompts/tea.txt) |
| 攝影棚笑場 | [@techhalla](https://x.com/techhalla/status/2084838553943449908) | [新角色與腳本](prompts/studio.txt) |

## 03　軟體和模型

- [Tela 0.5.24](https://github.com/sfumato-ai/tela/releases/tag/v0.5.24) 的[命令參數](https://github.com/sfumato-ai/tela/blob/v0.5.24/docs/cli.md)、[LoRA 讀取](https://github.com/sfumato-ai/tela/blob/v0.5.24/native/src/lora/keys.cpp#L25-L33)與[權重縮放](https://github.com/sfumato-ai/tela/blob/v0.5.24/native/src/lora/stack.cpp#L284-L296)。
- [ComfyUI 0.46.0](https://github.com/Comfy-Org/ComfyUI/releases/tag/v0.46.0) 的[預設 shift](https://github.com/Comfy-Org/ComfyUI/blob/v0.46.0/comfy/supported_models.py#L987-L1000) 與 [MiniMax H3 節點實作](https://github.com/Comfy-Org/ComfyUI/blob/v0.46.0/comfy_extras/nodes_minimax_h3.py#L383-L429)。
- [sfumato-ai INT4](https://huggingface.co/sfumato-ai/MiniMax-H3-INT4)、[Comfy-Org MiniMax-H3](https://huggingface.co/Comfy-Org/MiniMax-H3)、[LightX2V Turbo](https://huggingface.co/lightx2v/Minimax-h3-Turbo)。[完整檔名和雜湊](data/models.json)均指向固定提交。
- 畫面擷取與串流驗證用 [FFmpeg](https://ffmpeg.org/)。部分英文台詞輔助定位使用 [faster-whisper small](https://huggingface.co/Systran/faster-whisper-small)。這個語音辨識模型未參與影片生成。

## 04　分享與授權

本資料夾收錄本機生成的影片與截圖、整理後的工作流、提示詞、測量數據與工具。未附模型權重、他人示範影片、安裝程式、私有日誌或原資料夾。原始提示詞與外部內容的權利歸各自權利人。公開再發布前，請核對論壇文字、原作者內容及所用模型的條款。本資料夾未另行指定整體授權。

若要建立獨立 GitHub 專案，請把本資料夾複製到其他儲存庫之外，保留 `.gitignore` 與 `.gitattributes`，從該副本建立儲存庫。避免把 `local/`、模型、個人設定或工作區其他資料加入。[GitHub 檔案上傳說明](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository)列有瀏覽器單檔與單次檔數限制。本次打包共有 100 個檔案，最大單檔 17.31 MiB。ZIP 供下載與備份。建立可瀏覽的專案時，解壓後以資料夾內的檔案建立版本庫，納入根目錄 README 和各子目錄。

下列為 [ZeroLu 上游的 MIT 通知](https://github.com/ZeroLu/awesome-minimax-h3/blob/main/LICENSE)，適用於該來源授權範圍內的內容。

```text
MIT License

Copyright (c) 2026 ZeroLu

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
