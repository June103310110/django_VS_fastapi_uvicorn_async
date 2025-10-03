#!/bin/bash
# Django vs FastAPI 並發測試腳本 - 支援端點指定

PROJECT_DIR="/home/june/django_VS_fastapi_uvicorn_async"
cd "$PROJECT_DIR"

# 解析參數
show_usage() {
    echo "🔧 使用方式："
    echo "   $0 [端點] [請求數] [並發數]"
    echo "   $0 [請求數] [並發數]          # 比較所有端點"
    echo "   $0 -h                         # 顯示此說明"
    echo ""
    echo "📍 端點選項（比較 Django vs FastAPI）："
    echo "   io-task         - 比較基本 I/O 任務 (/io-task)"
    echo "   io-gather       - 比較 gather 優化 (/io-task-gather)"
    echo "   heavy-io        - 比較重負載 I/O (/heavy-io)"
    echo "   heavy-gather    - 比較重負載 gather (/heavy-io-gather)"
    echo "   all             - 比較所有端點 (預設)"
    echo ""
    echo "📝 範例："
    echo "   $0 io-task 100 50        # 比較 Django vs FastAPI 的 io-task"
    echo "   $0 200 100               # 比較所有端點"
}

# 解析參數
if [[ $1 =~ ^[0-9]+$ ]]; then
    # 第一個參數是數字，表示沒有指定端點
    ENDPOINT="all"
    REQUESTS=${1:-100}
    CONCURRENCY=${2:-50}
elif [[ $1 == "-h" ]] || [[ $1 == "--help" ]]; then
    show_usage
    exit 0
else
    # 第一個參數是端點
    ENDPOINT=${1:-all}
    REQUESTS=${2:-100}
    CONCURRENCY=${3:-50}
fi

echo "🚀 Django vs FastAPI 並發測試"
echo "================================"
echo "📍 端點: $ENDPOINT"
echo "📊 請求數: $REQUESTS, 並發數: $CONCURRENCY"

# 停止現有服務
echo "🛑 停止現有服務..."
for port in 8010 8011; do
    lsof -ti:$port | xargs kill -9 2>/dev/null || true
done
sleep 2

# 根據端點決定是否需要啟動服務
start_django=false
start_fastapi=false

case $ENDPOINT in
    "io-task"|"io-gather"|"heavy-io"|"heavy-gather")
        # 比較模式：需要啟動兩個服務
        start_django=true
        start_fastapi=true
        ;;
    "all")
        start_django=true
        start_fastapi=true
        ;;
    *)
        echo "❌ 未知的端點: $ENDPOINT"
        show_usage
        exit 1
        ;;
esac

# 啟動需要的服務
echo "⚡ 啟動服務進行比較..."
source .venv/bin/activate

if [ "$start_django" = true ]; then
    echo "  🟦 啟動 Django (端口 8010)..."
    cd djtest && uvicorn config.asgi:application --port 8010 --log-level error &
    DJANGO_PID=$!
    cd "$PROJECT_DIR"
fi

if [ "$start_fastapi" = true ]; then
    echo "  🟩 啟動 FastAPI (端口 8011)..."
    uvicorn fastapi_app:app --port 8011 --log-level error &
    FASTAPI_PID=$!
fi

echo "⏳ 等待服務啟動..."
sleep 4

# 執行測試
echo "🧪 執行測試..."
python benchmarks/endpoint_benchmark.py $ENDPOINT $REQUESTS $CONCURRENCY

# 停止服務
echo ""
echo "🛑 停止服務..."
if [ "$start_django" = true ]; then
    echo "  🟦 停止 Django 服務..."
    kill $DJANGO_PID 2>/dev/null || true
fi
if [ "$start_fastapi" = true ]; then
    echo "  🟩 停止 FastAPI 服務..."
    kill $FASTAPI_PID 2>/dev/null || true
fi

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

echo "✅ 測試完成！"
echo ""
show_usage