# Django vs FastAPI 異步性能比較

比較 Django 5.x 和 FastAPI 在處理異步 I/O 任務時的效能表現。

## 🚀 快速開始

### 一鍵比較測試（推薦）
```bash
./run_endpoint_test.sh [端點] [請求數] [並發數]
./run_endpoint_test.sh -h    # 顯示幫助
```

例如：
```bash
./run_endpoint_test.sh io-task 100 50    # 比較 io-task 端點
./run_endpoint_test.sh all 200 100       # 比較所有端點
```

## 📍 支援的端點

- `io-task` - 基本 I/O 任務比較
- `io-gather` - gather 優化比較
- `heavy-io` - 重負載 I/O 比較  
- `heavy-gather` - 重負載 gather 比較
- `all` - 所有端點比較（預設）

## 📁 專案結構

```
django_VS_fastapi_uvicorn_async/
├── fastapi_app.py              # FastAPI 應用
├── djtest/                     # Django 專案
├── benchmarks/                 # 效能測試工具
│   ├── endpoint_benchmark.py   # 端點比較測試 (主要工具)
│   └── concurrent_benchmark.py # 並發測試 (備用)
├── tests/                      # 單元測試
├── run_endpoint_test.sh        # 一鍵比較測試腳本
├── deprecated/                 # 棄用的腳本
│   └── servers.sh              # 舊版服務器管理工具
├── logs/                       # 服務器日誌
├── requirements.txt            # Python 依賴項
├── endpoint_benchmark_results.json # 測試結果
└── README.md                   # 說明文件
```

## 🔧 特色功能

- 📊 **並排比較**：同時測試 Django 和 FastAPI，直接比較結果
- 🎯 **多端點支援**：測試不同類型的異步任務
- 🛠️ **一鍵執行**：自動啟動服務、執行測試、清理環境
- 📈 **詳細分析**：提供完整的性能指標和勝者判定
- ✅ **自動清理**：測試完成後自動停止所有服務

## 🛠️ 環境需求

```bash
# 安裝依賴
pip install -r requirements.txt
```

## 🔧 API 端點

- `GET /io-task` - 模擬 I/O 密集型任務（1秒延遲）
- `GET /io-task-gather` - 使用 `asyncio.gather` 並行執行多個任務
- `GET /heavy-io` - 模擬重負載 I/O 任務（5秒延遲）
- `GET /heavy-io-gather` - 重負載任務的 gather 優化版本

## 🔧 測試工具

### 1. 端點比較測試 (推薦)
```bash
./run_endpoint_test.sh [端點] [請求數] [並發數]
```
- 自動啟動/停止服務
- 真正的並發測試
- 並發驗證和詳細分析

### 2. 手動並發測試（備用）
```bash
python benchmarks/concurrent_benchmark.py [請求數] [並發數]
```
- 需要手動啟動服務
- 詳細的並發分析
- 包含並發度驗證
- 響應時間統計分析

## 📊 測試結果示例

### 端點比較測試結果

最新的比較測試結果顯示：

#### IO-TASK 端點 (100 請求, 50 並發)
| 指標 | Django | FastAPI | 差異 |
|-----|--------|---------|------|
| 平均響應時間 | 1183.8ms | 1006.4ms | -15.0% |
| 請求/秒 | 42.1 | 49.5 | +17.6% |
| 成功率 | 100.0% | 100.0% | +0.0% |
| **勝者** | | **FastAPI** | **+17.6%** |

#### IO-GATHER 端點 (100 請求, 50 並發)
| 指標 | Django | FastAPI | 差異 |
|-----|--------|---------|------|
| 平均響應時間 | 228.5ms | 57.7ms | -74.8% |
| 請求/秒 | 213.7 | 800.3 | +274.5% |
| 成功率 | 100.0% | 100.0% | +0.0% |
| **勝者** | | **FastAPI** | **+274.5%** |

#### 高並發 (200 請求, 100 並發)
| 框架 | RPS | 平均延遲(s) | P95(s) | 標準差 | 並發驗證 |
|-----|-----|-----------|--------|--------|----------|
| Django | 73.69 | 1.3474 | 1.3775 | 0.0203 | ✅ 真正並發 |
| FastAPI | 98.07 | 1.012 | 1.0225 | 0.0072 | ✅ 真正並發 |
| **差異** | **+33.1%** | **-24.9%** | **-25.8%** | **-64.5%** | |

### 關鍵發現

1. **並發性能**：FastAPI 在所有測試場景中都表現更優
2. **gather 優化效果顯著**：
   - FastAPI gather 端點性能提升高達 274%
   - 證明了 FastAPI 在異步任務聚合方面的優勢
3. **響應時間穩定性**：FastAPI 的響應時間變異更小

## 🎯 主要發現

1. **FastAPI 優勢明顯**：
   - 在 I/O 密集型任務中表現更優
   - 特別是在使用 `asyncio.gather` 優化的端點上
2. **測試方法改進**：
   - 使用 Python asyncio 進行真正的並發測試
   - 提供詳細的比較分析和勝者判定
3. **實際應用建議**：
   - 對於 I/O 密集型 API，FastAPI 是更好的選擇
   - Django 5.x 的異步支援已有顯著改進，但仍有優化空間

## 🛠️ 環境需求

- Python 3.8+
- Django 5.2+
- FastAPI + Uvicorn
- aiohttp, requests (測試用)

## 🔧 API 端點

### GET /io-task
模擬 I/O 密集型任務（1秒延遲）
```json
{"msg": "done"}
```

### GET /io-task-gather
使用 `asyncio.gather` 並行執行多個任務
```json
{
  "msg": "done",
  "tasks_completed": 100,
  "total_work_time": "1.0s equivalent"
}
```

### GET /heavy-io
模擬重負載 I/O 任務（5秒延遲）
```json
{"msg": "heavy task done"}
```

### GET /heavy-io-gather
重負載任務的 gather 優化版本
```json
{
  "msg": "heavy tasks done",
  "tasks_completed": 10,
  "total_work_time": "5.0s equivalent"
}
```

## 📈 使用建議

- **日常測試**：使用 `./run_endpoint_test.sh` 一鍵比較測試
- **自定義測試**：指定端點和參數進行測試
- **結果分析**：查看詳細的比較結果和性能指標
- **自動完成**：使用 Tab 鍵獲得指令建議
- **框架選擇**：基於生態系統需求，性能差異已很小

## 🗂️ 輸出文件

- `test_results.json` - 詳細測試結果，包含：
  - 時間戳
  - 每個框架的詳細指標
  - 所有響應時間數據

---

**結論**：Django 5.x 的異步改進使得兩個框架在 Python 環境下的性能差異變得很小，選擇應該更多考慮生態系統和開發體驗。