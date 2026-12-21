# Argus 0.9.1 獨立評估

[English](README.md) · **繁體中文**

這是對 Windows 開源工作管理員 [Argus](https://github.com/Ray-lea/Argus) 的獨立安全、效能與相容性研究。2026 年 12 月 21 日（UTC+8）在一台日常使用的筆電上完成測試，與 Argus 作者無關。

## 結論

Argus 在這台電腦的背景負擔很低，也沒有發現惡意行為。安裝後則發現一個實際問題：使用預設渲染時，只要開過視窗再收回托盤，程式仍會占用約 233 MiB 顯示記憶體。關閉硬體加速後占用消失，代價是多用一些 RAM。

| 項目 | 判定 | 依據 |
|---|---|---|
| 安全與隱私 | **CONDITIONAL PASS** | 未確認任何惡意操作或可利用的缺陷。檔案沒有 Windows 發行者簽章，未重現建置過程，選用的服務具有 SYSTEM 權限。 |
| 背景資源，預設渲染 | 顯示記憶體 **FAIL** | 開過視窗再收回托盤後，專用顯示記憶體約 233 MiB。CPU 與 RAM 在上限內。 |
| 背景資源，軟體渲染 | **PASS** | 三輪各 305 秒：平均 CPU 0.023%，專用顯示記憶體 0，私人工作集平均 61.6 MiB、最高 95.6 MiB。啟用替換後再測一輪，同樣通過。 |
| 穩定性 | 測試的一小時內 **PASS** | 3,610 秒內沒有持續成長，無法排除緩慢洩漏。 |
| 相容性 | 可測試的部分 **PASS** | 手把輸入、原廠函式庫及有線分流正常。無線分流與其他原廠功能未測。 |
| 取代工作管理員 | **可運作，目前啟用** | 快捷鍵、一種備援情境及還原均成功。曾因顯示記憶體問題還原，改用軟體渲染後重新啟用。未測試解除安裝。 |

![CPU、私人工作集與專用顯示記憶體平均值](figures/comparison.svg)

## 測試電腦

| 項目 | 內容 |
|---|---|
| 筆電 | ASUS TUF Gaming A16 FA608PM，16 GB RAM |
| 處理器 | AMD Ryzen 9 8940HX，16 核心、32 邏輯處理器 |
| 顯示卡 | NVIDIA GeForce RTX 5060 Laptop GPU（驅動 621.01）、AMD Radeon 610M |
| Windows | Windows 11 Home 26H2，組建 26300.10248 |
| Argus | v0.9.1 x64，commit `6344fdefdf31cf0af6459530de81d8d256bf0b7c` |

## 驗收標準

以下標準在測試前訂定，是使用者的目標，並非 Argus 官方承諾。

| 背景指標 | 理想值 | 上限 |
|---|---:|---:|
| 平均 CPU（全部核心） | 0.5% | 1% |
| 私人工作集 | 50 MB | 150 MB |
| 平均 GPU | 接近 0% | 1% |
| 專用顯示記憶體 | 接近零 | 無明顯非必要占用 |
| 磁碟、網路 | 接近零 | 無持續大量寫入，連線均可解釋 |
| 記憶體與 Handle | 無洩漏跡象 | 無持續異常成長 |

## 如何判讀證據

| 類型 | 呈現方式 |
|---|---|
| 本次實測 | 表格與 CSV，包含失敗、中斷及排除的輪次 |
| 推測 | 以「符合」「預期」等文字標明 |
| 官方宣稱 | 附上官方頁面或原始碼位置 |
| 未驗證 | 列於下方及各報告的限制 |

## 報告與資料

詳細報告以英文撰寫。

- [安全審查](docs/SECURITY.md)、[執行行為與網路連線](docs/DYNAMIC.md)
- [效能、長時間運行與混合負載](docs/BENCHMARK.md)
- [FlowControl、Flydigi 與 PawnIO](docs/COMPATIBILITY.md)
- [本機 AI 整合（MCP）](docs/MCP.md)
- [安裝、備援與還原](docs/DEPLOYMENT.md)
- [重現方法與資料欄位](docs/REPRODUCTION.md)
- [隱私審查與授權](docs/PRIVACY.md)
- [全部輪次](data/runs.csv)、[全部樣本](data/measurements.csv)

使用 Python 3.10 以上版本即可重新計算表格與圖表，不需安裝其他套件：

```sh
python scripts/analyze.py
python scripts/check_release.py
```

## 尚未確認的事項

- 發行檔是否完全由公開原始碼建置。
- 緩慢洩漏，以及連續多日、睡眠喚醒或反覆開關視窗後的表現。
- 持續高 GPU 負載。兩次校準都在 Argus 介面關閉時達到溫度上限而停止。
- 無線與雙網路分流，以及 UDP、QUIC、VPN 流量。
- Flydigi 的震動、韌體更新、按鍵重新對應及配件。
- 解除安裝，以及大部分的備援失敗情境。
- 其他電腦。單一筆電的結果不宜推論到所有 Windows 電腦。

## 對這台電腦的建議

- 在意顯示記憶體時關閉硬體加速，較在意 RAM 時則保留。
- 維持關閉 AI 存取。程序與歷史資料可能透露私人工作內容。
- 需要取代工作管理員或使用進階功能時，才安裝特權服務。基本監控不需要它。
- 請從 [官方發布頁](https://github.com/Ray-lea/Argus/releases/tag/v0.9.1) 取得 Argus。本倉庫不含任何 Argus 檔案。

## 引用與再利用

報告、數據與圖表採用 [CC BY 4.0](LICENSE)，可以自由分享與改作，但須註明出處、附上本倉庫連結，並說明是否經過修改。`scripts` 內的程式採用 [MIT License](LICENSE-MIT)。Argus 本身另有授權，為 [AGPL-3.0-or-later](https://github.com/Ray-lea/Argus/blob/v0.9.1/LICENSE)。

建議引用格式：《Argus 0.9.1 獨立評估》，Argus-Independent-Evaluation，2026 年 12 月。
