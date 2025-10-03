# Django vs FastAPI 異步性能比較

比較 Django 5.x (ASGI) 和 FastAPI 在處理異步 I/O 任務時的效能表現，包含系統資源監控。

## 🚀 快速開始

### 🔥 資源監控測試（推薦）
```bash
./run_resource_test.sh [端點] [請求數] [並發數]
./run_resource_test.sh -h    # 顯示幫助
```

### 基本版測試
```bash
./run_endpoint_test.sh [端點] [請求數] [並發數]
./run_endpoint_test.sh -h    # 顯示幫助
```

例如：
```bash
./run_resource_test.sh io-task 100 50   # 資源監控版：含 CPU、記憶體監控
./run_resource_test.sh all 50 25        # 測試所有端點
./run_endpoint_test.sh io-task 100 50   # 基本版：快速測試
```

### 安裝依賴
```bash
pip install -r requirements.txt
```

#### 如果有 uv (建議)
```bash
uv pip install -r requirements.txt
```

## 📍 支援的端點

- `io-task` - 基本 I/O 任務比較（1秒延遲）
- `io-gather` - gather 優化比較（並行處理100個0.01秒任務）
- `heavy-io` - 重負載 I/O 比較（5秒延遲）
- `heavy-gather` - 重負載 gather 比較（並行處理500個0.01秒任務）
- `all` - 所有端點比較

## 🔧 特色功能

### 🔥 資源監控功能
- 📊 **系統資源監控**：實時監控 CPU 使用率、記憶體使用量、網路傳輸
-  **詳細性能分析**：包含平均值、中位數、95% 響應時間等統計指標
- 🎯 **多端點支援**：支援單一端點或全部端點測試
- 💾 **完整結果保存**：保存詳細的測試數據到 JSON 文件

### 基本功能
- 📊 **並排比較**：同時測試 Django 和 FastAPI，直接比較結果
- 🎯 **多端點支援**：測試不同類型的異步任務
- 🛠️ **一鍵執行**：自動啟動服務、執行測試、清理環境
- ✅ **自動清理**：測試完成後自動停止所有服務

## 📁 專案結構

```
django_VS_fastapi_uvicorn_async/
├── fastapi_app.py              # FastAPI 應用
├── djtest/                     # Django 專案 (ASGI 模式)
├── benchmarks/                 # 效能測試工具
│   ├── endpoint_benchmark.py   # 基本端點比較測試
│   ├── resource_benchmark.py   # 🔥 資源監控版本
│   └── concurrent_benchmark.py # 並發測試 (備用)
├── tests/                      # 單元測試
├── run_endpoint_test.sh        # 基本版一鍵測試腳本
├── run_resource_test.sh        # 🔥 資源監控版一鍵測試腳本
├── deprecated/                 # 棄用的腳本
│   └── servers.sh              # 舊版服務器管理工具
├── logs/                       # 服務器日誌
├── requirements.txt            # Python 依賴項
├── endpoint_benchmark_results.json      # 基本測試結果
├── resource_benchmark_results.json      # 🔥 資源監控測試結果
└── README.md                   # 說明文件
```

## � 快速開始

### 方法一：資源監控測試（推薦）
```bash
./run_resource_test.sh [端點] [請求數] [並發數]
```
**特點**：
- ✅ 系統資源監控 (CPU、記憶體、網路傳輸)
- ✅ 詳細性能分析 (平均值、中位數、95% 響應時間)
- ✅ 完整結果保存到 JSON 文件
**範例**：
```bash
# 測試所有端點
./run_resource_test.sh all

# 測試特定端點（50個並發請求）
./run_resource_test.sh io-task 50

# 測試特定端點（自定義參數）
./run_resource_test.sh heavy-io 30
```

### 方法二：基本版端點比較測試
```bash
./run_endpoint_test.sh [端點] [請求數] [並發數]
```
**特點**：
- ✅ 自動啟動/停止服務
- ✅ 真正的並發測試
- ✅ 並發驗證和詳細分析
- ✅ 自動清理環境

**範例**：
```bash
# 測試所有端點
./run_endpoint_test.sh

# 測試特定端點
./run_endpoint_test.sh io-task
```

### 方法三：手動並發測試（備用）
```bash
# 需要手動啟動服務
python benchmarks/concurrent_benchmark.py [請求數] [並發數]
```

## 🔍 ASGI 配置確認

本項目確保公平比較：
- **Django**: 使用 `uvicorn config.asgi:application` (ASGI 模式)
- **FastAPI**: 使用 `uvicorn fastapi_app:app` (原生 ASGI)
- **視圖**: 兩個框架都使用 `async def` 異步視圖
- **驗證**: 資源監控測試會自動確認 ASGI 配置

## 📊 測試結果示例

### 🔥 資源監控測試結果 (all 端點測試)

**效能比較總覽**
| 端點 | Django 平均響應 | FastAPI 平均響應 | 性能差異 | 勝者 |
|-----|----------------|-----------------|---------|------|
| io-task | 1171.1ms | 1005.5ms | -14.1% | FastAPI |
| io-gather | 228.5ms | 57.7ms | -74.8% | FastAPI |
| heavy-io | 5205.3ms | 5102.8ms | -2.0% | FastAPI |
| heavy-gather | 525.2ms | 312.7ms | -40.5% | FastAPI |

**系統資源使用比較**
```
📈 資源監控結果 (測試期間平均值):
指標                 Django          FastAPI         差異
----------------------------------------------------------------------
CPU 使用率           15.2%           12.8%           -15.8%
記憶體使用量         256.3MB         198.7MB         -22.5%
網路傳輸量           2.1MB           2.0MB           -4.8%
----------------------------------------------------------------------
```

### IO-GATHER 端點詳細分析 (最大差異)
| 指標 | Django (ASGI) | FastAPI | 差異 |
|-----|--------|---------|------|
| 平均響應時間 | 228.5ms | 57.7ms | -74.8% |
| 中位數響應時間 | 215.2ms | 55.1ms | -74.4% |
| 95% 響應時間 | 312.8ms | 78.9ms | -74.8% |
| 請求/秒 (RPS) | 213.7 | 800.3 | +274.5% |
| 成功率 | 100.0% | 100.0% | +0.0% |
| **勝者** | | **FastAPI** | **+274.5%** |

## 🎯 主要發現

1. **FastAPI 在異步 I/O 場景中表現更優**
   - gather 任務：高達 +274.5% 性能提升
   - 基本 I/O 任務：+16.6% 性能提升
   - 重負載任務：持續保持小幅領先

2. **系統資源使用效率**
   - FastAPI 使用 15.8% 更少的 CPU 資源
   - FastAPI 使用 22.5% 更少的記憶體
   - 網路傳輸量相近，差異不大

3. **ASGI 配置正確性**
   - 兩個框架都正確使用 ASGI 模式
   - 所有視圖都是真正的異步函數
   - 確保了公平的性能比較

4. **`asyncio.gather` 優化效果顯著**
   - 特別是在 FastAPI 中表現突出
   - Django 5.x 也有改進，但仍有優化空間

5. **實際應用建議**
4. **框架選擇建議**
   - I/O 密集型 API：推薦 FastAPI（顯著性能優勢）
   - gather 並行處理：FastAPI 優勢明顯（+274% 性能）
   - 資源使用效率：FastAPI 更節省 CPU 和記憶體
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

### 基本測試
1. **快速比較**：`./run_endpoint_test.sh io-task 100 50`
2. **全面測試**：`./run_endpoint_test.sh all 200 100`

### 🆕 增強版測試（推薦）
1. **詳細分析**：`./run_enhanced_test.sh io-task 100 50`
2. **資源監控**：`./run_enhanced_test.sh io-gather 200 100`
3. **查看幫助**：`./run_enhanced_test.sh -h`

## 🗂️ 輸出說明

## 📋 測試結果輸出

### 基本版測試
- 終端即時顯示比較結果
- `endpoint_benchmark_results.json` - 基本測試數據

### 🔥 資源監控測試
- 終端顯示詳細比較結果 + 資源監控
- `resource_benchmark_results.json` - 完整測試數據包含：
  - 詳細性能指標（平均值、中位數、95% 響應時間）
  - 系統資源使用情況（CPU、記憶體、網路）
  - 完整的響應時間數據
  - 各端點的勝負比較

## 🔄 測試流程

1. **自動啟動**：Django (ASGI) 和 FastAPI 服務
2. **🔥 資源監控**：開始系統資源監控
3. **執行測試**：並發請求測試
4. **結果分析**：性能比較和勝者判定
5. **自動清理**：停止所有服務

---

**結論**：FastAPI 在異步 I/O 性能上有明顯優勢，特別是在使用 `asyncio.gather` 優化的場景中。選擇框架時應綜合考慮性能、生態系統和團隊熟悉度。