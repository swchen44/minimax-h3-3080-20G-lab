# 實驗筆記｜從症狀找下一個測試

[首頁](../README.md) · [30 組圖與工作流](runs.md) · [復現指令](reproduce.md) · [計量方法](method.md) · [交片檢查](#checklist)

以下的秒數指生成時間，影片內位置另標 `f` 或播放時間。圖片都擷取自本機成片。每次生成可能重新安排人物與背景，固定種子也不保證物件落在同一個像素。

## 01　同一個「糊」，先分清楚看到了什麼

| 觀察位置 | 可見現象 | 優先對照 |
|---|---|---|
| 人物外緣、背包、背景 | 整個物件外還有第二層輪廓 | 步數與 LoRA 是否匹配，再看 shift |
| 同一幀的近景和遠景 | 螢幕清楚，遠處的人失焦 | 對焦目標和景深 |
| 追車片邊緣 | 路面與岩壁沿運動方向拉長 | 鏡頭與主體的相對速度 |
| 狐狸耳朵、溪水 | 毛色呈大片明暗塊，水面紋理變少 | 固定 shift，改採樣器 |
| 全片幾乎只有彩色點 | 看不到可辨識的主體 | LoRA 檔案、數值與載入日誌 |

這次沒有單獨改變快門角、編碼品質或 H.264 壓縮率。沒有資料能據此給出這些項目的最佳值。

## 02　四步沒有掛 Turbo，街拍會怎樣

固定街拍提示詞、種子 20261128、Tela、Euler、CFG 1、6/3、Dense、124 幀。以同一支舊片 T00 為起點，分別做兩個測試。

| 成片 | 步數 | LoRA | 生成秒數 | DiT 秒數 | f12 觀察 |
|---|---:|---|---:|---:|---|
| [T00](../media/video/T00.mp4) | 4 | 無 | 未記錄 | 未記錄 | 背包外有第二層輪廓 |
| [T10](../media/video/T10.mp4) | 4 | v1.3 PEFT × 0.0625 | 146.91 | 101.33 | 外套、相機包與路面可分辨 |
| [T11](runs.md#t11) | 24 | 無 | 599.54 | 572.61 | 疊影減少，狗在老人腳邊 |

[![P01 街拍固定四步，只加 LoRA](../media/pairs/P01.png)](../media/pairs/P01.png)
[![P02 街拍固定無 LoRA，只加步數](../media/pairs/P02.jpg)](../media/pairs/P02.jpg)

T10 與 T11 相差 452.63 秒，兩者同時改了步數和 LoRA。比較單一因素要分別看 T00→T10、T00→T11。T00 只有容器設定可查，無法算時間改善率。

未蒸餾基礎模型另有 32 步、Euler、CFG 4.5–5.0 的[官方參考設定](https://github.com/sfumato-ai/tela/blob/v0.5.24/docs/cli.md#L815-L827)。這一輪沒有測該組，T11 只回答固定 CFG 1 時增加步數的效果。

### 狐狸也試一次

[P07 的兩支片](../media/pairs/P07.png)固定 Spark 0.15。從[無 LoRA 的 T15](../media/video/T15.mp4) 改到 [T01](../media/video/T01.mp4)，生成時間由 89.06 增至 97.16 秒。耳緣和溪水亮暗分離，落葉和頭部位置也不同。不能用背景位置當作逐像素的基準。

## 03　檔名只差一段，掛載數值卻不同

[![P30 同一個 PEFT 檔案，左邊輸出彩色雜訊，右邊可見狐狸](../media/pairs/P30.jpg)](../media/pairs/P30.jpg)

三次都用 **Tela 0.5.24**、狐狸、124 幀、種子 20261128、4 步、Euler、6/3、Spark 0.15 和 `branch`。下表的「轉換版」指檔名帶 `comfyui` 的 LoRA，這三筆使用同一個推理引擎。

| ID | Turbo v1.3 檔案尾碼 | 強度 | 秒數 | 結果 |
|---|---|---:|---:|---|
| [D01](runs.md#d01) | `768p_bf16` | 1.0 | 112.54 | 彩色雜訊，列入診斷 |
| [T01](runs.md#t01) | `768p_bf16` | 0.0625 | 97.16 | 狐狸、溪流與落葉可辨 |
| [T17](runs.md#t17) | `768p_comfyui_bf16` | 1.0 | 99.23 | 與 T01 的兩條串流分別相同 |

**0.0625 的依據。** 這份 PEFT 的檔頭有 `alpha=8`，沒有 `lora_alpha`。312 組矩陣的 rank 均為 128。這版 Tela [讀取 lora_alpha](https://github.com/sfumato-ai/tela/blob/v0.5.24/native/src/lora/keys.cpp#L25-L33)，[缺少可用 alpha 時以 rank 回填，再乘上強度](https://github.com/sfumato-ai/tela/blob/v0.5.24/native/src/lora/stack.cpp#L284-L296)。這次用 `8 ÷ 128 = 0.0625` 校正指定檔案。換檔案、載入器或版本，先查實際的縮放規則。

**校正後的證據。** [P09](../media/pairs/P09.jpg) 兩支片的 H.264 SHA-256 都以 `32f65e25baee` 開頭，AAC 都以 `81f0b8c94bd1` 開頭。完整值見 [CSV 的 T01 和 T17](../data/runs.csv)，檔頭在 [incidents.peft](../data/evidence.json)。這是同一題材與種子的一次核對。

## 04　靶場，換 shift 還是換種子

ComfyUI 0.46.0，INT8 ConvRot、Turbo v1.3 轉換版 × 1、Euler、4 步、simple、BasicGuider、362 幀。`6/3` 代表影像 shift 6、音訊 shift 3。只調影像那一項。

| 種子 | 6/3 | 12/3 | 配對 | B 減 A 耗時 |
|---|---:|---:|---|---:|
| 20261128 | [C11](runs.md#c11) 1,447.690 秒 | [C02](runs.md#c02) 1,379.396 秒 | [P16 原尺寸](../media/pairs/P16.png) | −68.294 秒 |
| 20261129 | [C25](../media/video/C25.mp4) 1,377.524 秒 | [C26](../media/video/C26.mp4) 1,419.434 秒 | [P19 原尺寸](../media/pairs/P19.png) | +41.910 秒 |

[![靶場四支影片在第 1、5、9、13 秒，分別比較兩個種子的 shift 6 和 12](../media/range-timeline.jpg)](../media/range-timeline.jpg)

從左到右為 C11、C02、C25、C26。取第 1、5、9、13 秒，共 16 格。第 5、9、13 秒，兩個種子在 6/3 都有第二層手臂或肩線。12/3 在相同時間點的主要輪廓較單一。兩組耗時差異方向相反，這批紀錄不足以推論 shift 和速度的關係。

- [P20 固定 6/3 只換種子](../media/pairs/P20.jpg) 時鏡頭遠近改變，重影仍可見。[P21 固定 12/3](../media/pairs/P21.jpg) 時兩片都可辨袖口與耳罩。
- [P18 固定 6/3 縮短至 124 幀](../media/pairs/P18.jpg) 時沒有同樣的大片重影。片長會改變動作時序與初始噪聲張量，5 秒試片不能替代 15 秒成片驗收。
- [P17 將靶場 LoRA 換成 v1.0](../media/pairs/P17.jpg) 時重影減少，卻多了遮棚。[P22 攝影棚同樣換版本](../media/pairs/P22.jpg) 時，預期兩人卻畫出四人。

### 哪些題材能沿用

[![P26 茶歇，同一幀左側兩位陶藝師和杯子有疊影](../media/pairs/P26.png)](../media/pairs/P26.png)

茶歇 C17→C08 與攝影棚 [C18→C09](../media/pairs/P27.jpg) 都在 f152 改善了大面積疊影。C09 約 9–12 秒，右側演員上臂仍多一隻手，可看[第五列 f270](../media/engines-3.jpg)。

短片也有反例。[街拍 P23](../media/pairs/P23.jpg) 兩版的老人和狗都接近焦點。[狐狸 P13](../media/pairs/P13.jpg) 兩版都有毛髮和水面紋理。[飛車 P25](../media/pairs/P25.jpg) 兩版邊緣都沿行進方向拉長。**這輪沒有測 Tela 362 幀的 12/3**，無法把上述 ComfyUI 結果直接套用到 Tela。

## 05　採樣器、注意力與機位

### 狐狸的採樣器

固定 ComfyUI、Turbo v1.3、相同種子。兩種 shift 分別比較一次。

| shift | res_multistep | Euler | 取樣畫面 |
|---|---|---|---|
| 6/3 | C21，239.004 秒 | C01，211.767 秒 | [P14，f100](../media/pairs/P14.jpg) |
| 12/3 | C20，233.583 秒 | C10，210.826 秒 | [P15，f100](../media/pairs/P15.jpg) |

[![固定 6/3 時比較兩種採樣器的狐狸毛色和溪水](../media/pairs/P14.jpg)](../media/pairs/P14.jpg)

兩組 Euler 都能看到較細的水面明暗變化。保持 `res_multistep` 只換 shift，[P12](../media/pairs/P12.jpg) 的兩邊仍可見毛色分塊。只換 Turbo 版本的圖在 [P11](../media/pairs/P11.jpg)。街拍 C22 和 C03 同時換了 shift 和採樣器，[這張圖第二列](../media/engines-2.jpg) 只能一起看。

### Tela 的 Spark

[P03 街拍](../media/pairs/P03.jpg) 中，T10 Dense 的 DiT 為 101.33 秒，T03 Spark 0.15 為 67.21 秒，少 34.12 秒（33.7%）。文字快取由 miss 變 hit。整體時間從 146.91 變為 96.60 秒，不能把相差的 50.31 秒全部歸因於 Spark。[P10 狐狸](../media/pairs/P10.jpg) 從 0.15 改到 0.20 時，DiT 分別為 67.83 與 69.76 秒。每組僅一次。

### 提示詞可控制焦點，也會改變內容

| 測試 | 看到的變化 | 限制 |
|---|---|---|
| [P04 街拍 124→362 幀](../media/pairs/P04.jpg) | f88，短片已轉身，長片仍在拍 | 同秒數未必是同一動作 |
| [P05 肩後取景](../media/pairs/P05.jpg) | 螢幕顯示老人和狗，遠處實景失焦 | 也改拍攝距離和動作 |
| [P06 固定跟車](../media/pairs/P06.jpg) | 車體可辨，近處石壁仍有速度模糊 | 場景和車型也改了 |

可逐字比較[原街拍](../prompts/street.txt)與[肩後版](../prompts/street-lcd.txt)、[原飛車](../prompts/speeder.txt)與[跟車版](../prompts/speeder-steady.txt)。下次若只測機位，應保留場景、車型和其他敘述。

## 06　輪廓清楚之後還要查什麼

| 項目 | 本次觀察 | 驗收動作 |
|---|---|---|
| 人數與手部 | [P22](../media/pairs/P22.jpg) 出現兩組主持人和來賓。[P24](../media/pairs/P24.jpg) 手指和物體仍有異常連接 | 按進場順序點人數，慢放接觸動作 |
| 文字與配圖 | [P28](../media/pairs/P28.jpg) f276 從 BUCK 改為 DUCK，但 f252 兩版都出現 DUH，C05 結尾 D 仍配星星 | 查字母出現、轉場和停留三個時點，見[補圖第四、五列](../media/engines-2.jpg) |
| 台詞 | [茶歇腳本](../prompts/tea.txt) 的末句只寫一次。T08 自動轉錄在 5.84–6.34 秒與 9.00–10.14 秒各出現一次，C08 在 9.44–9.98 秒出現一次 | 轉錄只定位候選段落，交片前聽回原聲並核對講者 |
| 角色與節拍 | [快剪提示詞](../prompts/beat.txt) 要求角色圖、音樂與 30 鏡。實際只傳文字，[P29](../media/pairs/P29.jpg) 的服裝、髮色不同 | 提交前確認素材已接入。此批無法驗證指定角色與節拍 |

<a id="int8"></a>
## 07　載入時就失敗的例子

2026-12-19 09:26:25（UTC+8），ComfyUI 在 7.498 秒後於節點 1 `UNETLoader` 報 `json.decoder.JSONDecodeError`。錯誤行是 `layer_conf = json.loads(layer_conf.numpy().tobytes())`，處理的是模型內的量化資訊。

| 核對項 | 異常檔 | 修復後 |
|---|---:|---:|
| 檔案大小 | 20,970,379,616 bytes | 20,970,379,616 bytes |
| SHA-256 前 16 碼 | `c7c10a413ee4f08a` | `e889202c41dafb67` |
| 結果 | 自偏移 1,140,850,688 起，尾端 19,829,528,928 bytes 為零 | 讀到 200 筆量化資料，[C20](runs.md#c20) 完成 |

用完整來源補回資料後重算整檔 SHA-256，符合[發布方檔案](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/4b53a35191437de05370da548e59aeabe2a5a09a/diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors)。遇到相同訊息，先確認錯誤位置和檔案雜湊。實際前後值見 [incidents.int8](../data/evidence.json)。

另外一次 Tela 靶場要求 362 幀，47.6 秒後結束，回傳碼 4294967295，沒有完成影片。只保留[退出紀錄](../data/evidence.json) `incidents.unfinished`，原因未確認。兩次未完成的工作都排除在 45 次統計之外。

<a id="checklist"></a>
## 08　下次製片檢查表

- [ ] 記下工具版本、模型完整檔名與 SHA-256。確認 LoRA 開關、強度、步數與 shift。
- [ ] 明確寫出要看的部位和時間。角色圖、音訊、起始圖有需要就查節點實際連線。
- [ ] 先試 124 幀檢查構圖與掛載，再用目標片長看完整動作。時間可查[實測表](method.md)。
- [ ] 鎖定提示詞和種子，一次改一個條件。看到改善時再換另一個種子核對。
- [ ] 原速看一次，逐幀看遮擋、手指、人數、文字和片尾。用原音檢查重複台詞與節拍。
- [ ] 留下原片、工作流、計時起訖和兩側相同幀號的截圖。記錄失敗案例與尚未排除的原因。
- [ ] 對外分享時檢查容器標籤、絕對路徑、素材來源與使用條款。[新實驗紀錄範本](method.md#template)

[回首頁](../README.md) · [查所有對照組](runs.md) · [重跑單一實驗](reproduce.md)

