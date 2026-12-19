# 對照索引與逐次紀錄

[回首頁](../README.md) · [解讀實驗](experiments.md) · [復現方法](reproduce.md) · [原始欄位](../data/runs.csv)

選 P 編號放大截圖。選 T、C 或 D 編號跳到下方紀錄，從該列開提示詞與工作流。播放器時間以秒表示，幀號從 0 開始。A 在左、B 在右。最後一欄是兩次生成耗時。

[街拍、運鏡與狐狸](#p1) · [靶場與其他人物](#p2) · [Tela](#tela) · [ComfyUI](#comfy) · [歷史片](#legacy)

<a id="p1"></a>
## 01　街拍、運鏡與狐狸

差異依已存的生成參數分類。快取及 GPU 工作狀態可能不同。提示詞對照一次改了多個語意條件。P09 同時換格式和強度。P30 是錯誤案例。所有差值在 [pairs.json](../data/pairs.json) 的 `diff`。


| 圖 | 題材與變項 | A | B | 幀 · 秒 | 耗時 A / B（秒） |
|---|---|---|---|---:|---:|
| [P01](../media/pairs/P01.png) | 街拍 · 四步加上 Turbo | [T00](#t00) 4 步，無 LoRA | [T10](#t10) 4 步，Turbo v1.3 | 12 · 0.500 | — / 146.91 |
| [P02](../media/pairs/P02.jpg) | 街拍 · 單獨增加步數 | [T00](#t00) 4 步，無 LoRA | [T11](#t11) 24 步，無 LoRA | 12 · 0.500 | — / 599.54 |
| [P03](../media/pairs/P03.jpg) | 街拍 · 注意力計算 | [T10](#t10) Dense | [T03](#t03) Spark 15%，首步 Dense | 89 · 3.708 | 146.91 / 96.6 |
| [P04](../media/pairs/P04.jpg) | 街拍 · 延長片長 | [T03](#t03) 124 幀 | [T12](#t12) 362 幀 | 88 · 3.667 | 96.6 / 381.19 |
| [P05](../media/pairs/P05.jpg) | 街拍 · 對焦位置 | [T03](#t03) 原提示詞 | [T13](#t13) 肩後機位，對焦 LCD | 80 · 3.333 | 96.6 / 112.97 |
| [P06](../media/pairs/P06.jpg) | 飛車 · 改寫運鏡 | [T04](#t04) 高速甩鏡與城市 | [T14](#t14) 固定距離跟拍，簡化場景 | 62 · 2.583 | 112.88 / 134.28 |
| [P07](../media/pairs/P07.png) | 狐狸 · 四步加上 Turbo | [T15](#t15) 4 步，無 LoRA | [T01](#t01) 4 步，Turbo v1.3 | 93 · 3.875 | 89.06 / 97.16 |
| [P08](../media/pairs/P08.jpg) | 狐狸 · Tela 換 Turbo 版本 | [T16](#t16) Turbo v1.0，ComfyUI 格式 | [T17](#t17) Turbo v1.3，ComfyUI 格式 | 93 · 3.875 | 99.48 / 99.23 |
| [P09](../media/pairs/P09.jpg) | 狐狸 · LoRA 格式校正 | [T01](#t01) v1.3 PEFT，強度 0.0625 | [T17](#t17) v1.3 ComfyUI，強度 1.0 | 93 · 3.875 | 97.16 / 99.23 |
| [P10](../media/pairs/P10.jpg) | 狐狸 · Spark 取樣比例 | [T01](#t01) Spark 15% | [T18](#t18) Spark 20% | 93 · 3.875 | 97.16 / 99.24 |
| [P11](../media/pairs/P11.jpg) | 狐狸 · ComfyUI 換 Turbo 版本 | [C19](#c19) Turbo v1.0 | [C20](#c20) Turbo v1.3 | 100 · 4.167 | 213.827 / 233.583 |
| [P12](../media/pairs/P12.jpg) | 狐狸 · 固定 res_multistep | [C21](#c21) 影像 shift 6 | [C20](#c20) 影像 shift 12 | 100 · 4.167 | 239.004 / 233.583 |
| [P13](../media/pairs/P13.jpg) | 狐狸 · 固定 Euler | [C01](#c01) 影像 shift 6 | [C10](#c10) 影像 shift 12 | 100 · 4.167 | 211.767 / 210.826 |
| [P14](../media/pairs/P14.jpg) | 狐狸 · 固定 6/3 換採樣器 | [C21](#c21) res_multistep | [C01](#c01) Euler | 100 · 4.167 | 239.004 / 211.767 |
| [P15](../media/pairs/P15.jpg) | 狐狸 · 固定 12/3 換採樣器 | [C20](#c20) res_multistep | [C10](#c10) Euler | 100 · 4.167 | 233.583 / 210.826 |

<a id="p2"></a>
## 02　靶場、其他人物、文字與錯誤案例

[靶場 4 支影片、4 個時間點](../media/range-timeline.jpg) · [街拍與字母細節](../media/engines-2.jpg)


| 圖 | 題材與變項 | A | B | 幀 · 秒 | 耗時 A / B（秒） |
|---|---|---|---|---:|---:|
| [P16](../media/pairs/P16.png) | 靶場 · 種子 20261128 | [C11](#c11) 影像 shift 6 | [C02](#c02) 影像 shift 12 | 152 · 6.333 | 1447.69 / 1379.396 |
| [P17](../media/pairs/P17.jpg) | 靶場 · 固定 6/3 換 LoRA | [C11](#c11) Turbo v1.3 | [C23](#c23) Turbo v1.0 | 152 · 6.333 | 1447.69 / 1390.021 |
| [P18](../media/pairs/P18.jpg) | 靶場 · 固定 6/3 改片長 | [C11](#c11) 362 幀 | [C24](#c24) 124 幀 | 86 · 3.583 | 1447.69 / 206.795 |
| [P19](../media/pairs/P19.png) | 靶場 · 種子 20261129 | [C25](#c25) 影像 shift 6 | [C26](#c26) 影像 shift 12 | 152 · 6.333 | 1377.524 / 1419.434 |
| [P20](../media/pairs/P20.jpg) | 靶場 · 固定 6/3 改種子 | [C11](#c11) 種子 20261128 | [C25](#c25) 種子 20261129 | 152 · 6.333 | 1447.69 / 1377.524 |
| [P21](../media/pairs/P21.jpg) | 靶場 · 固定 12/3 改種子 | [C02](#c02) 種子 20261128 | [C26](#c26) 種子 20261129 | 152 · 6.333 | 1379.396 / 1419.434 |
| [P22](../media/pairs/P22.jpg) | 攝影棚 · 固定 6/3 換 LoRA | [C18](#c18) Turbo v1.3 | [C27](#c27) Turbo v1.0 | 152 · 6.333 | 1377.792 / 1376.501 |
| [P23](../media/pairs/P23.jpg) | 街拍 · ComfyUI 短片 | [C03](#c03) 影像 shift 6 | [C12](#c12) 影像 shift 12 | 62 · 2.583 | 277.519 / 206.2 |
| [P24](../media/pairs/P24.jpg) | 工程師 · 桌面與手指 | [C16](#c16) 影像 shift 6 | [C07](#c07) 影像 shift 12 | 62 · 2.583 | 204.916 / 204.673 |
| [P25](../media/pairs/P25.jpg) | 飛車 · 速度模糊 | [C04](#c04) 影像 shift 6 | [C13](#c13) 影像 shift 12 | 62 · 2.583 | 207.807 / 208.026 |
| [P26](../media/pairs/P26.png) | 茶歇 · 人物靜坐時的雙影 | [C17](#c17) 影像 shift 6 | [C08](#c08) 影像 shift 12 | 152 · 6.333 | 1385.726 / 1375.458 |
| [P27](../media/pairs/P27.jpg) | 攝影棚 · 進場時的雙影 | [C18](#c18) 影像 shift 6 | [C09](#c09) 影像 shift 12 | 152 · 6.333 | 1377.792 / 1375.311 |
| [P28](../media/pairs/P28.jpg) | 字母教學 · 字母與配圖 | [C14](#c14) 影像 shift 6 | [C05](#c05) 影像 shift 12 | 276 · 11.500 | 1395.663 / 1394.498 |
| [P29](../media/pairs/P29.jpg) | 音樂快剪 · 角色一致性 | [C15](#c15) 影像 shift 6 | [C06](#c06) 影像 shift 12 | 276 · 11.500 | 1382.062 / 1383.85 |
| [P30](../media/pairs/P30.jpg) | 狐狸 · 同一份 PEFT 的掛載強度 | [D01](#d01) PEFT 1.0，錯誤案例 | [T01](#t01) PEFT 0.0625，校正後 | 93 · 3.875 | 112.54 / 97.16 |

<a id="tela"></a>
## 03　Tela 0.5.24

T01–T18 計入本輪，T00 為舊街拍，D01 為錯誤 PEFT 強度。時間皆為 2026-12-19 台灣時間（UTC+8），此表開始時間顯示至秒。秒數取 `tela:perf total`。共用 1344×768、24 fps、種子 20261128、Euler、CFG 1、shift 6/3、CRF 16。轉換版表示同一引擎載入檔名帶 `comfyui` 的 LoRA。

所有 Tela 連結都指向同一個 [tela.json](../workflows/tela.json)，依 ID 取值。`python scripts/replay.py T01 --export` 可拆出單筆。T00 由 MP4 標籤重建，未記錄的耗時保留空白。峰值是程式報告的 GiB。

| ID | 提示詞 | 開始 | 秒數 | 幀 / 步 | LoRA × 強度 | 注意力 | 峰值 | 設定 | 影片 |
|---|---|---:|---:|---:|---|---|---:|---|---|
| <a id="t00"></a>**T00** | [街拍](../prompts/street.txt) | — | — | 124 / 4 | 無 | Dense | — | [T00 參數](../workflows/tela.json) | [MP4](../media/video/T00.mp4) |
| <a id="t01"></a>**T01** | [狐狸](../prompts/fox.txt) | 09:09:15 | 97.16 | 124 / 4 | v1.3 PEFT × 0.0625 | Spark 0.15 | 17.83 | [T01 參數](../workflows/tela.json) | [MP4](../media/video/T01.mp4) |
| <a id="t02"></a>**T02** | [靶場](../prompts/range.txt) | 09:12:38 | 375.11 | 362 / 4 | v1.3 PEFT × 0.0625 | Spark 0.15 | 18.21 | [T02 參數](../workflows/tela.json) | [MP4](../media/video/T02.mp4) |
| <a id="t03"></a>**T03** | [街拍](../prompts/street.txt) | 09:24:44 | 96.6 | 124 / 4 | v1.3 PEFT × 0.0625 | Spark 0.15 | 17.87 | [T03 參數](../workflows/tela.json) | — |
| <a id="t04"></a>**T04** | [峽谷飛車](../prompts/speeder.txt) | 09:29:40 | 112.88 | 124 / 4 | v1.3 PEFT × 0.0625 | Spark 0.15 | 17.94 | [T04 參數](../workflows/tela.json) | — |
| <a id="t05"></a>**T05** | [字母教學](../prompts/abc.txt) | 10:09:40 | 427.29 | 362 / 4 | v1.3 PEFT × 0.0625 | Spark 0.15 | 19.4 | [T05 參數](../workflows/tela.json) | — |
| <a id="t06"></a>**T06** | [音樂快剪](../prompts/beat.txt) | 10:16:54 | 393.3 | 362 / 4 | v1.3 PEFT × 0.0625 | Spark 0.15 | 20.0 | [T06 參數](../workflows/tela.json) | — |
| <a id="t07"></a>**T07** | [工程師對話](../prompts/coding.txt) | 09:31:37 | 112.87 | 124 / 4 | v1.3 PEFT × 0.0625 | Spark 0.15 | 17.87 | [T07 參數](../workflows/tela.json) | — |
| <a id="t08"></a>**T08** | [陶藝師茶歇](../prompts/tea.txt) | 10:23:34 | 394.09 | 362 / 4 | v1.3 PEFT × 0.0625 | Spark 0.15 | 20.0 | [T08 參數](../workflows/tela.json) | — |
| <a id="t09"></a>**T09** | [攝影棚笑場](../prompts/studio.txt) | 10:30:15 | 398.09 | 362 / 4 | v1.3 PEFT × 0.0625 | Spark 0.15 | 20.0 | [T09 參數](../workflows/tela.json) | — |
| <a id="t10"></a>**T10** | [街拍](../prompts/street.txt) | 09:22:14 | 146.91 | 124 / 4 | v1.3 PEFT × 0.0625 | Dense | 17.6 | [T10 參數](../workflows/tela.json) | [MP4](../media/video/T10.mp4) |
| <a id="t11"></a>**T11** | [街拍](../prompts/street.txt) | 10:36:59 | 599.54 | 124 / 24 | 無 | Dense | 18.12 | [T11 參數](../workflows/tela.json) | — |
| <a id="t12"></a>**T12** | [街拍](../prompts/street.txt) | 09:33:32 | 381.19 | 362 / 4 | v1.3 PEFT × 0.0625 | Spark 0.15 | 18.74 | [T12 參數](../workflows/tela.json) | — |
| <a id="t13"></a>**T13** | [街拍肩後](../prompts/street-lcd.txt) | 09:27:44 | 112.97 | 124 / 4 | v1.3 PEFT × 0.0625 | Spark 0.15 | 17.94 | [T13 參數](../workflows/tela.json) | — |
| <a id="t14"></a>**T14** | [固定跟車](../prompts/speeder-steady.txt) | 10:07:21 | 134.28 | 124 / 4 | v1.3 PEFT × 0.0625 | Spark 0.15 | 19.82 | [T14 參數](../workflows/tela.json) | — |
| <a id="t15"></a>**T15** | [狐狸](../prompts/fox.txt) | 09:18:59 | 89.06 | 124 / 4 | 無 | Spark 0.15 | 18.0 | [T15 參數](../workflows/tela.json) | [MP4](../media/video/T15.mp4) |
| <a id="t16"></a>**T16** | [狐狸](../prompts/fox.txt) | 09:07:33 | 99.48 | 124 / 4 | v1.0 轉換版 × 1.0 | Spark 0.15 | 18.12 | [T16 參數](../workflows/tela.json) | — |
| <a id="t17"></a>**T17** | [狐狸](../prompts/fox.txt) | 09:10:56 | 99.23 | 124 / 4 | v1.3 轉換版 × 1.0 | Spark 0.15 | 18.22 | [T17 參數](../workflows/tela.json) | — |
| <a id="t18"></a>**T18** | [狐狸](../prompts/fox.txt) | 09:20:32 | 99.24 | 124 / 4 | v1.3 PEFT × 0.0625 | Spark 0.20 | 17.86 | [T18 參數](../workflows/tela.json) | — |
| <a id="d01"></a>**D01** | [狐狸](../prompts/fox.txt) | 09:04:48 | 112.54 | 124 / 4 | v1.3 PEFT × 1.0 | Spark 0.15 | 17.63 | [D01 參數](../workflows/tela.json) | — |

<a id="comfy"></a>
## 04　ComfyUI 0.46.0

C01–C27 都有獨立的編輯器 JSON。API 版依 ID 收在 [comfy-api.json](../workflows/comfy-api.json)。共同設定為 1344×768、24 fps、4 步、simple、denoise 1、BasicGuider、Turbo 轉換版強度 1、CRF 16。秒數取 `execution_start` 到 `execution_success`，含毫秒，不含排隊。完整開始與結束時間在 [evidence.json](../data/evidence.json) 的 `runs → ID → event`。

| ID | 提示詞 | 開始 | 秒數 | 幀 | 種子 | Turbo | 採樣器 | shift | 工作流 | 影片 |
|---|---|---:|---:|---:|---:|---|---|---|---|---|
| <a id="c01"></a>**C01** | [狐狸](../prompts/fox.txt) | 09:51:18 | 211.767 | 124 | 20261128 | v1.3 | euler | 6/3 | [節點圖](../workflows/comfyui/C01-fox-v13-euler6-124f.json) | — |
| <a id="c02"></a>**C02** | [靶場](../prompts/range.txt) | 11:14:50 | 1379.396 | 362 | 20261128 | v1.3 | euler | 12/3 | [節點圖](../workflows/comfyui/C02-range-v13-euler12-362f.json) | — |
| <a id="c03"></a>**C03** | [街拍](../prompts/street.txt) | 10:02:21 | 277.519 | 124 | 20261128 | v1.3 | euler | 6/3 | [節點圖](../workflows/comfyui/C03-street-photographer-candid-moment-v13-euler6-124f.json) | — |
| <a id="c04"></a>**C04** | [峽谷飛車](../prompts/speeder.txt) | 11:11:22 | 207.807 | 124 | 20261128 | v1.3 | euler | 6/3 | [節點圖](../workflows/comfyui/C04-speeder-chase-across-a-cliff-city-v13-euler6-124f.json) | — |
| <a id="c05"></a>**C05** | [字母教學](../prompts/abc.txt) | 14:36:30 | 1394.498 | 362 | 20261128 | v1.3 | euler | 12/3 | [節點圖](../workflows/comfyui/C05-abc-learning-explainer-v13-euler12-362f.json) | — |
| <a id="c06"></a>**C06** | [音樂快剪](../prompts/beat.txt) | 15:22:42 | 1383.85 | 362 | 20261128 | v1.3 | euler | 12/3 | [節點圖](../workflows/comfyui/C06-beat-synced-character-showcase-v13-euler12-362f.json) | — |
| <a id="c07"></a>**C07** | [工程師對話](../prompts/coding.txt) | 12:57:40 | 204.673 | 124 | 20261128 | v1.3 | euler | 12/3 | [節點圖](../workflows/comfyui/C07-coding-agents-v13-euler12-124f.json) | — |
| <a id="c08"></a>**C08** | [陶藝師茶歇](../prompts/tea.txt) | 13:50:36 | 1375.458 | 362 | 20261128 | v1.3 | euler | 12/3 | [節點圖](../workflows/comfyui/C08-tea-break-ai-v13-euler12-362f.json) | — |
| <a id="c09"></a>**C09** | [攝影棚笑場](../prompts/studio.txt) | 14:13:34 | 1375.311 | 362 | 20261128 | v1.3 | euler | 12/3 | [節點圖](../workflows/comfyui/C09-studio-blooper-v13-euler12-362f.json) | — |
| <a id="c10"></a>**C10** | [狐狸](../prompts/fox.txt) | 09:54:50 | 210.826 | 124 | 20261128 | v1.3 | euler | 12/3 | [節點圖](../workflows/comfyui/C10-fox-v13-euler12-124f.json) | — |
| <a id="c11"></a>**C11** | [靶場](../prompts/range.txt) | 10:47:09 | 1447.69 | 362 | 20261128 | v1.3 | euler | 6/3 | [節點圖](../workflows/comfyui/C11-range-v13-euler6-362f.json) | — |
| <a id="c12"></a>**C12** | [街拍](../prompts/street.txt) | 13:24:11 | 206.2 | 124 | 20261128 | v1.3 | euler | 12/3 | [節點圖](../workflows/comfyui/C12-street-photographer-candid-moment-v13-euler12-124f.json) | — |
| <a id="c13"></a>**C13** | [峽谷飛車](../prompts/speeder.txt) | 12:31:09 | 208.026 | 124 | 20261128 | v1.3 | euler | 12/3 | [節點圖](../workflows/comfyui/C13-speeder-chase-across-a-cliff-city-v13-euler12-124f.json) | — |
| <a id="c14"></a>**C14** | [字母教學](../prompts/abc.txt) | 12:07:53 | 1395.663 | 362 | 20261128 | v1.3 | euler | 6/3 | [節點圖](../workflows/comfyui/C14-abc-learning-explainer-v13-euler6-362f.json) | — |
| <a id="c15"></a>**C15** | [音樂快剪](../prompts/beat.txt) | 12:34:38 | 1382.062 | 362 | 20261128 | v1.3 | euler | 6/3 | [節點圖](../workflows/comfyui/C15-beat-synced-character-showcase-v13-euler6-362f.json) | — |
| <a id="c16"></a>**C16** | [工程師對話](../prompts/coding.txt) | 11:37:50 | 204.916 | 124 | 20261128 | v1.3 | euler | 6/3 | [節點圖](../workflows/comfyui/C16-coding-agents-v13-euler6-124f.json) | — |
| <a id="c17"></a>**C17** | [陶藝師茶歇](../prompts/tea.txt) | 13:01:05 | 1385.726 | 362 | 20261128 | v1.3 | euler | 6/3 | [節點圖](../workflows/comfyui/C17-tea-break-ai-v13-euler6-362f.json) | — |
| <a id="c18"></a>**C18** | [攝影棚笑場](../prompts/studio.txt) | 13:27:38 | 1377.792 | 362 | 20261128 | v1.3 | euler | 6/3 | [節點圖](../workflows/comfyui/C18-studio-blooper-v13-euler6-362f.json) | — |
| <a id="c19"></a>**C19** | [狐狸](../prompts/fox.txt) | 09:47:43 | 213.827 | 124 | 20261128 | v1.0 | res_multistep | 12/3 | [節點圖](../workflows/comfyui/C19-fox-v10-124f.json) | — |
| <a id="c20"></a>**C20** | [狐狸](../prompts/fox.txt) | 09:40:01 | 233.583 | 124 | 20261128 | v1.3 | res_multistep | 12/3 | [節點圖](../workflows/comfyui/C20-fox-v13-124f.json) | — |
| <a id="c21"></a>**C21** | [狐狸](../prompts/fox.txt) | 09:58:21 | 239.004 | 124 | 20261128 | v1.3 | res_multistep | 6/3 | [節點圖](../workflows/comfyui/C21-fox-v13-res6-124f.json) | — |
| <a id="c22"></a>**C22** | [街拍](../prompts/street.txt) | 09:44:12 | 211.184 | 124 | 20261128 | v1.3 | res_multistep | 12/3 | [節點圖](../workflows/comfyui/C22-street-photographer-candid-moment-v13-124f.json) | — |
| <a id="c23"></a>**C23** | [靶場](../prompts/range.txt) | 11:44:43 | 1390.021 | 362 | 20261128 | v1.0 | euler | 6/3 | [節點圖](../workflows/comfyui/C23-range-v10-euler6-362f.json) | — |
| <a id="c24"></a>**C24** | [靶場](../prompts/range.txt) | 11:41:15 | 206.795 | 124 | 20261128 | v1.3 | euler | 6/3 | [節點圖](../workflows/comfyui/C24-range-v13-euler6-124f.json) | — |
| <a id="c25"></a>**C25** | [靶場](../prompts/range.txt) | 15:45:46 | 1377.524 | 362 | 20261129 | v1.3 | euler | 6/3 | [節點圖](../workflows/comfyui/C25-range-v13-euler6-s20261129-362f.json) | [MP4](../media/video/C25.mp4) |
| <a id="c26"></a>**C26** | [靶場](../prompts/range.txt) | 16:08:47 | 1419.434 | 362 | 20261129 | v1.3 | euler | 12/3 | [節點圖](../workflows/comfyui/C26-range-v13-euler12-s20261129-362f.json) | [MP4](../media/video/C26.mp4) |
| <a id="c27"></a>**C27** | [攝影棚笑場](../prompts/studio.txt) | 14:59:45 | 1376.501 | 362 | 20261128 | v1.0 | euler | 6/3 | [節點圖](../workflows/comfyui/C27-studio-blooper-v10-euler6-362f.json) | — |

<a id="legacy"></a>
## 05　先前八支成片

含上表的 T00，共八支。影片皆為 124 幀、4 步、CFG 1、6/3、種子 20261128、無 LoRA。兩次街拍沒有可對應的計時紀錄。三個對話題材這輪換了角色與台詞，原片只留題材、參數與雜湊，無法用新提示詞重建。保留的計時行在 [evidence.json](../data/evidence.json) 的 `legacy`。

| 編號 | 題材 | 秒數 | 影像串流 SHA-256 前 12 碼 |
|---|---|---:|---|
| T00 | 街拍 | — | `f384e2bf8b45` |
| L01 | 街拍第二次 | — | `e97dcd1e15bb` |
| L02 | 峽谷飛車 | 136.92 | `951830802947` |
| L03 | 字母教學 | 141.25 | `58a08884076d` |
| L04 | 音樂快剪 | 137.53 | `b64cf1eea0e0` |
| L05 | 舊對話 | 137.05 | `3497a719adc9` |
| L06 | 舊茶歇 | 139.18 | `78b2a53b249d` |
| L07 | 舊攝影棚 | 137.64 | `b4e183e82ae5` |

## 06　工作流與補充細節圖

編號 X1.1 表示第一張圖的第一列。下表每列可連回兩次的參數、相同幀號及當次的提示詞。跨工作流比較含多項差異，[計時方法](method.md)另列。

| 圖與列 | 提示詞 | 左欄 A | 右欄 B | 幀號 | 秒數 |
|---|---|---|---|---:|---:|
| [X1.1](../media/engines-1.jpg) | [狐狸](../prompts/fox.txt) | [T01](#t01) | [C01](#c01) | 93 | 3.875 |
| [X1.2](../media/engines-1.jpg) | [靶場](../prompts/range.txt) | [T02](#t02) | [C02](#c02) | 152 | 6.333 |
| [X2.1](../media/engines-2.jpg) | [街拍](../prompts/street.txt) | [T03](#t03) | [C03](#c03) | 62 | 2.583 |
| [X2.2](../media/engines-2.jpg) | [街拍](../prompts/street.txt) | [C22](#c22) | [C03](#c03) | 89 | 3.708 |
| [X2.3](../media/engines-2.jpg) | [字母教學](../prompts/abc.txt) | [T05](#t05) | [C05](#c05) | 276 | 11.500 |
| [X2.4](../media/engines-2.jpg) | [字母教學](../prompts/abc.txt) | [C14](#c14) | [C05](#c05) | 252 | 10.500 |
| [X2.5](../media/engines-2.jpg) | [字母教學](../prompts/abc.txt) | [T05](#t05) | [C05](#c05) | 336 | 14.000 |
| [X3.1](../media/engines-3.jpg) | [峽谷飛車](../prompts/speeder.txt) | [T04](#t04) | [C04](#c04) | 62 | 2.583 |
| [X3.2](../media/engines-3.jpg) | [音樂快剪](../prompts/beat.txt) | [T06](#t06) | [C06](#c06) | 276 | 11.500 |
| [X3.3](../media/engines-3.jpg) | [工程師對話](../prompts/coding.txt) | [T07](#t07) | [C07](#c07) | 62 | 2.583 |
| [X3.4](../media/engines-3.jpg) | [陶藝師茶歇](../prompts/tea.txt) | [T08](#t08) | [C08](#c08) | 152 | 6.333 |
| [X3.5](../media/engines-3.jpg) | [攝影棚笑場](../prompts/studio.txt) | [T09](#t09) | [C09](#c09) | 270 | 11.250 |

[回首頁](../README.md) · [18 次顯存與分段計時](method.md#memory) · [下載清單與復現](reproduce.md)
