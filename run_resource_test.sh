#!/bin/bash
# Django vs FastAPI 資源監控測試腳本

PROJECT_DIR="/home/june/django_VS_fastapi_uvicorn_async"
cd "$PROJECT_DIR"

# 解析參數
show_usage() {
    echo "🔧 Django vs FastAPI 資源監控測試"
    echo "使用方式："
    echo "   $0 [端點] [請求數] [並發數]"
    echo "   $0 [請求數] [並發數]          # 測試 io-task 端點"
    echo "   $0 -h                         # 顯示此說明"
    echo ""
    echo "📍 端點選項："
    echo "   io-task         - 基本 I/O 任務 (1秒延遲)"
    echo "   io-task-gather  - gather 優化 (100x0.01秒並行)"
    echo "   heavy-io        - 重負載 I/O (5秒延遲)"
    echo "   heavy-io-gather - 重負載 gather (500x0.01秒並行)"
    echo "   all             - 測試所有端點"
    echo ""
    echo "📊 資源監控包含："
    echo "   • CPU 使用率 (平均/最大/標準差)"
    echo "   • 記憶體使用 (百分比/MB)"
    echo "   • 網路傳輸量"
    echo ""
    echo "📝 範例："
    echo "   $0 io-task 100 50           # 基本測試"
    echo "   $0 io-task-gather 200 100   # gather 優化測試"
    echo "   $0 all 50 25                # 測試所有端點"
    echo "   $0 100 50                   # 快速測試 io-task，100 請求，50 並發"
}

# 解析參數
if [[ $1 == "-h" ]] || [[ $1 == "--help" ]]; then
    show_usage
    exit 0
fi

# 判斷第一個參數是否為數字（請求數）
if [[ $1 =~ ^[0-9]+$ ]]; then
    # 第一個參數是數字，表示沒有指定端點，使用預設端點
    ENDPOINT="io-task"
    REQUESTS=${1:-100}
    CONCURRENCY=${2:-50}
elif [[ -z $1 ]]; then
    # 沒有參數，使用預設值
    ENDPOINT="io-task"
    REQUESTS=100
    CONCURRENCY=50
else
    # 第一個參數是端點名稱
    ENDPOINT=${1}
    REQUESTS=${2:-100}
    CONCURRENCY=${3:-50}
fi

echo "🔥 Django vs FastAPI 資源監控測試"
echo "=================================="
echo "📍 端點: $ENDPOINT"
echo "📊 請求數: $REQUESTS, 並發數: $CONCURRENCY"
echo "💾 監控: CPU、記憶體、網路"

# 停止現有服務
echo "🛑 停止現有服務..."
for port in 8010 8011; do
    lsof -ti:$port | xargs kill -9 2>/dev/null || true
done
sleep 2

# 啟動服務
echo "⚡ 啟動服務進行比較..."
source .venv/bin/activate

echo "  🟦 啟動 Django (ASGI 模式，端口 8010)..."
cd djtest && uvicorn config.asgi:application --port 8010 --log-level error &
DJANGO_PID=$!
cd "$PROJECT_DIR"

echo "  🟩 啟動 FastAPI (端口 8011)..."
uvicorn fastapi_app:app --port 8011 --log-level error &
FASTAPI_PID=$!

echo "⏳ 等待服務啟動..."
sleep 4

# 執行資源監控測試
echo "🧪 執行資源監控測試..."
python benchmarks/resource_benchmark.py $ENDPOINT $REQUESTS $CONCURRENCY

# 停止服務
echo ""
echo "🛑 停止服務..."
echo "  🟦 停止 Django 服務..."
kill $DJANGO_PID 2>/dev/null || true
echo "  🟩 停止 FastAPI 服務..."
kill $FASTAPI_PID 2>/dev/null || true

# 等待進程正常退出
sleep 2

# 強制殺死任何仍在運行的服務
echo "  🧹 清理所有端口..."
for port in 8010 8011; do
    if lsof -ti:$port > /dev/null 2>&1; then
        echo "    強制停止端口 $port 上的服務..."
        lsof -ti:$port | xargs kill -9 2>/dev/null || true
    fi
done

# 最終確認
sleep 1
if ! lsof -ti:8010,8011 > /dev/null 2>&1; then
    echo "  ✅ 所有服務已成功停止"
else
    echo "  ⚠️  某些服務可能仍在運行"
fi

echo "✅ 資源監控測試完成！"
echo ""
show_usage