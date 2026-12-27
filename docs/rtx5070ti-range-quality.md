# 5070 Ti 靶場重影調整實驗

在這個 362 幀靶場題材中，影像 shift 從 6 調到 12、音訊維持 3，兩個種子的抽查畫面都較少手臂或槍支重影。只關閉 Spark 的那一支仍有明顯的手臂重影。這些是各一次的觀察，其他提示詞、動作與種子仍需個別檢查。

2026-12-27 使用 Windows、RTX 5070 Ti 16 GiB 和 Tela 0.5.24。固定同一份提示詞、1344×768、24 fps、362 幀、四步、Euler、CFG 1、Turbo v1.3 PEFT × 0.0625、INT4 主模型、INT8 影像解碼與 CRF 16。四支新片均驗證影像幀數、解析度及音訊軌。[提示詞](../prompts/range.txt) · [模型及雜湊](../data/models.json) · [逐筆資料](../data/rtx5070ti-range-quality.json) · [五份參數 JSON](../workflows/rtx5070ti-range-quality.json)

抽查第 24、120、152、216、312 幀，也就是 1、5、約 6.33、9、13 秒。每欄為一支影片，每列取相同幀號。生成內容與構圖可能隨參數改變。

## 種子 20261128

原 `6/3 + Spark` 在 5、6.33、9 秒的手臂與袖子有重疊輪廓。`12/3 + Spark` 的同時間手臂輪廓較單一。`6/3 + Dense` 在那些時間點仍有明顯重影。

![同一種子的原設定、shift 12 和 Dense 比較](../media/rtx5070ti-range-quality/seed1128.png)

## 種子 20261129

`6/3` 在 5 和 6.33 秒抽查畫面中，槍支呈現重疊輪廓。`12/3` 同時間的槍支與手臂輪廓較清楚。兩片的遮棚和構圖也不同。

![第二個種子的 shift 6 和 12 比較](../media/rtx5070ti-range-quality/seed1129.png)

## 與 3080 和 ComfyUI 對照

下圖取 5、6.33、9 秒。左起是 Tela 3080 6/3、Tela 5070 Ti 6/3、Tela 5070 Ti 12/3、ComfyUI 5070 Ti 12/3。最後一欄使用不同量化與工作流，適合觀察成片，不能將差異單獨歸因於 shift。

![兩張卡和兩套引擎的靶場畫面](../media/rtx5070ti-range-quality/across-engines.png)

## 時間與顯存

| 種子 | shift | 注意力 | 程式秒數 | 外部秒數 | 串流區塊 | 峰值 GiB | 影片 |
|---|---|---|---:|---:|---:|---:|---|
| 20261128 | 6/3 | Spark 0.15 | 225.66 | 231.27 | 24/50 | 15.66 | [MP4](../media/rtx5070ti/range.mp4) |
| 20261128 | 12/3 | Spark 0.15 | 222.80 | 229.14 | 27/50 | 15.30 | [MP4](../media/rtx5070ti-range-quality/shift12-1128.mp4) |
| 20261128 | 6/3 | Dense | 367.65 | 373.53 | 25/50 | 14.93 | [MP4](../media/rtx5070ti-range-quality/dense-1128.mp4) |
| 20261129 | 6/3 | Spark 0.15 | 224.83 | 232.08 | 26/50 | 15.14 | [MP4](../media/rtx5070ti-range-quality/base-1129.mp4) |
| 20261129 | 12/3 | Spark 0.15 | 223.83 | 231.28 | 25/50 | 15.59 | [MP4](../media/rtx5070ti-range-quality/shift12-1129.mp4) |

程式秒數取日誌 `tela:perf total`，外部秒數從程式啟動算到退出。五次文字快取都命中。顯存佔用和串流區塊有差異，每組只有一次，不能把秒數差異當作穩定的速度增減。公開影片移除容器中的本機路徑資訊，影音串流經雜湊核對保持相同。

## 重現

依[模型清單](reproduce.md)備妥 Tela 的模型。在專案根目錄執行以下 PowerShell，修改程式與模型路徑。可將 `shift12-1128` 換成[其他配方 ID](../workflows/rtx5070ti-range-quality.json)。輸出放在本機 `local` 目錄，檔名包含時間。

```powershell
$models = 'D:/models'
$tela = 'D:/tela/bin/tela.exe'
$recipeId = 'shift12-1128'
$allRecipes = Get-Content ./workflows/rtx5070ti-range-quality.json -Raw -Encoding UTF8 | ConvertFrom-Json
$recipe = $allRecipes.$recipeId
$promptFile = (Resolve-Path -LiteralPath $recipe.input).Path
$job = New-Item -ItemType Directory -Path ('./local/' + $recipeId + '-' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff'))
$outputFile = Join-Path $job.FullName 'video.mp4'
$renderArgs = foreach ($token in $recipe.argv) {
    $token.Replace('{models}', $models).Replace('{prompt}', $promptFile).Replace('{output}', $outputFile)
}
& $tela @renderArgs
```

本機工作區既有的包裝命令也可以使用。

```powershell
.\tela.cmd range --frames 362 --profile turbo13 --shift 12/3 --seed 20261128 --tag range-shift12-test
```

同樣設定在其他題材可能改變構圖或引入其他問題。先留住原設定，逐個調整並比較成片。

[5070 Ti 時間比較](rtx5070ti.md) · [原始調參紀錄](experiments.md) · [首頁](../README.md)
