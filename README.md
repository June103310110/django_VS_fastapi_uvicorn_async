# Django vs FastAPI 效能比較專案

這個專案比較 Django 和 FastAPI 在處理異步 I/O 任務時的效能差異。

## 專案結構

```
.
├── fastapi_app.py          # FastAPI 應用程式
├── djtest/                 # Django 專案
│   ├── manage.py          # Django 管理腳本
│   ├── core/              # Django 核心應用
│   │   ├── views.py       # 視圖函數
│   │   └── ...
│   └── djtest/            # Django 設定
│       ├── settings.py    # 專案設定
│       ├── urls.py        # URL 路由
│       ├── asgi.py        # ASGI 設定
│       └── ...
└── README.md              # 專案說明文件
```

## 功能說明

兩個應用程式都實現了相同的 `/io-task` 端點：
- 模擬 I/O 操作（1秒延遲）
- 返回 JSON 回應 `{"msg": "done"}`

### FastAPI 實現
- 使用 `async/await` 語法
- 原生支援異步處理
- 更輕量的框架

### Django 實現
- 使用 Django 5.2 的異步視圖
- 透過 ASGI 支援異步操作
- 功能完整的 Web 框架

## 環境需求

- Python 3.8+
- Django 5.2+
- FastAPI
- Uvicorn (ASGI 伺服器)

## 安裝與設定

1. 安裝相依套件：
```bash
pip install django fastapi uvicorn
```

2. 設定 Django 資料庫（如需要）：
```bash
cd djtest
python manage.py migrate
```

## 執行應用程式

### 啟動 FastAPI 應用
```bash
uvicorn fastapi_app:app --workers 1 --port 8011
```

### 啟動 Django 應用
```bash
uvicorn djtest.asgi:application --reload --port 8010
```

## 效能測試

使用 `hey` 工具進行負載測試：

### 測試 FastAPI
```bash
hey -n 100 -c 100 http://127.0.0.1:8011/io-task
```

### 測試 Django
```bash
hey -n 100 -c 100 http://127.0.0.1:8010/io-task
```

### 測試參數說明
- `-n 100`: 總共發送 100 個請求
- `-c 100`: 並發 100 個連線

### 測試結果
i9-10900KF Ubuntu 24.04

| 框架          | 總耗時   | 平均延遲  | Requests/sec | 最快     | 最慢     |
| ----------- | ----- | ----- | ------------ | ------ | ------ |
| **FastAPI** | 1.02s | 1.01s | **97.7**     | 1.006s | 1.022s |
| **Django**  | 1.51s | 1.49s | **66.1**     | 1.463s | 1.510s |


## API 端點

### GET /io-task
模擬 I/O 密集型任務

**回應格式：**
```json
{
  "msg": "done"
}
```

## 效能比較重點

這個專案主要用於比較：
1. **異步處理能力**：兩個框架處理並發請求的效率
2. **記憶體使用**：在高並發情況下的資源消耗
3. **回應時間**：平均回應時間和延遲分佈
4. **吞吐量**：每秒處理的請求數量

## 預期結果

- **FastAPI** 通常在高並發 I/O 任務中表現更佳
- **Django** 提供更完整的 Web 框架功能，但可能在純效能上略遜一籌

## 注意事項

- 確保測試環境一致性
- 考慮不同的並發級別進行測試
- 監控系統資源使用情況
- 這是一個簡化的比較，實際應用場景可能有所不同

## 開發說明

### Django 設定
- 使用 Django 5.2
- 啟用 DEBUG 模式（僅供開發使用）
- 配置 ASGI 支援異步視圖

### FastAPI 設定
- 最小化配置
- 使用單一 worker 進行公平比較
- 原生異步支援

## 授權

此專案僅供學習和效能比較使用。
