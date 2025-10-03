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

### 安裝依賴
```bash
pip install -r requirements.txt
```

#### 如果有uv (建議)
```bash
uv pip install -r requirements.txt
```

## 📍 支援的端點

- `io-task` - 基本 I/O 任務比較（1秒延遲）
- `io-gather` - gather 優化比較（並行處理100個0.01秒任務）
- `heavy-io` - 重負載 I/O 比較（5秒延遲）
- `heavy-gather` - 重負載 gather 比較（並行處理500個0.01秒任務）
- `all` - 所有端點比較（預設）

## 🔧 特色功能

- 📊 **並排比較**：同時測試 Django 和 FastAPI，直接比較結果
- 🎯 **多端點支援**：測試不同類型的異步任務
- 🛠️ **一鍵執行**：自動啟動服務、執行測試、清理環境
- 📈 **詳細分析**：提供完整的性能指標和勝者判定
- ✅ **自動清理**：測試完成後自動停止所有服務

## 📁 專案結構

```
django_VS_fastapi_uvicorn_async/
├── fastapi_app.py              # FastAPI 應用
├── djtest/                     # Django 專案
├── benchmarks/                 # 效能測試工具
│   ├── endpoint_benchmark.py   # 端點比較測試 (主要工具)
│   └── concurrent_benchmark.py # 並發測試 (備用)
├── tests/                      # 單元測試
├── run_endpoint_test.sh        # 一鍵比較測試腳本 (推薦)
├── deprecated/                 # 棄用的腳本
│   └── servers.sh              # 舊版服務器管理工具
├── logs/                       # 服務器日誌
├── requirements.txt            # Python 依賴項
├── endpoint_benchmark_results.json # 測試結果
└── README.md                   # 說明文件
```

## 🔧 測試工具

### 1. 端點比較測試（推薦）
```bash
./run_endpoint_test.sh [端點] [請求數] [並發數]
```
**特點**：
- ✅ 自動啟動/停止服務
- ✅ 真正的並發測試
- ✅ 並發驗證和詳細分析
- ✅ 自動清理環境

### 2. 手動並發測試（備用）
```bash
# 需要手動啟動服務
python benchmarks/concurrent_benchmark.py [請求數] [並發數]
```

## 📊 測試結果示例

### IO-TASK 端點 (100 請求, 50 並發)
| 指標 | Django | FastAPI | 差異 |
|-----|--------|---------|------|
| 平均響應時間 | 1171.1ms | 1005.5ms | -14.1% |
| 請求/秒 (RPS) | 42.5 | 49.6 | +16.6% |
| 成功率 | 100.0% | 100.0% | +0.0% |
| **勝者** | | **FastAPI** | **+16.6%** |

### IO-GATHER 端點 (100 請求, 50 並發)
| 指標 | Django | FastAPI | 差異 |
|-----|--------|---------|------|
| 平均響應時間 | 228.5ms | 57.7ms | -74.8% |
| 請求/秒 (RPS) | 213.7 | 800.3 | +274.5% |
| 成功率 | 100.0% | 100.0% | +0.0% |
| **勝者** | | **FastAPI** | **+274.5%** |

## 🎯 主要發現

1. **FastAPI 在異步 I/O 場景中表現更優**
   - 基本 I/O 任務：+16.6% 性能提升
   - gather 優化任務：+274.5% 性能提升

2. **`asyncio.gather` 優化效果顯著**
   - 特別是在 FastAPI 中表現突出
   - Django 5.x 也有改進，但仍有優化空間

3. **實際應用建議**
   - I/O 密集型 API：推薦 FastAPI
   - 複雜業務邏輯：Django 生態更豐富
   - 團隊熟悉度：重要考量因素

## 🛠️ 環境需求

- Python 3.8+
- Django 5.2+
- FastAPI + Uvicorn
- aiohttp, httpx, requests (測試用)

## 🔧 API 端點詳情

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
{"msg": "heavy task done", "duration": "5s"}
```

### GET /heavy-io-gather
重負載任務的 gather 優化版本
```json
{
  "msg": "heavy gather done",
  "tasks_completed": 500,
  "total_work_time": "5.0s equivalent"
}
```

## 📈 使用建議

1. **快速比較**：`./run_endpoint_test.sh io-task 100 50`
2. **全面測試**：`./run_endpoint_test.sh all 200 100`
3. **自定義測試**：指定特定端點和參數
4. **查看幫助**：`./run_endpoint_test.sh -h`

## 🗂️ 輸出說明

測試完成後會產生：
- 終端即時顯示比較結果
- `endpoint_benchmark_results.json` - 詳細測試數據
- `logs/` 目錄 - 服務器運行日誌

---

**結論**：FastAPI 在異步 I/O 性能上有明顯優勢，特別是在使用 `asyncio.gather` 優化的場景中。選擇框架時應綜合考慮性能、生態系統和團隊熟悉度。