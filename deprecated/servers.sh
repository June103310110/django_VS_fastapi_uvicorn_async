#!/bin/bash
# Django vs FastAPI 服務器管理工具

PROJECT_DIR="/home/june/django_VS_fastapi_uvicorn_async"
LOGS_DIR="$PROJECT_DIR/logs"

# 顏色定義
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 日誌函數
log_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

log_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

log_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

log_error() {
    echo -e "${RED}❌ $1${NC}"
}

# 顯示使用方式
show_usage() {
    echo "🚀 Django vs FastAPI 服務器管理"
    echo "==============================="
    echo ""
    echo "🔧 使用方式："
    echo "   $0 start     # 啟動所有服務器"
    echo "   $0 stop      # 停止所有服務器"
    echo "   $0 status    # 檢查服務器狀態"
    echo "   $0 restart   # 重啟所有服務器"
    echo "   $0 help      # 顯示此說明"
    echo ""
    echo "📝 範例："
    echo "   $0 start && $0 status"
    echo "   ./run_endpoint_test.sh io-task 100 50"
    echo "   $0 stop"
}

# 檢查服務狀態
check_services() {
    local django_status="❌ 未運行"
    local fastapi_status="❌ 未運行"
    local django_pid=""
    local fastapi_pid=""
    
    if lsof -ti:8010 > /dev/null 2>&1; then
        django_pid=$(lsof -ti:8010)
        django_status="✅ 運行中 (PID: $django_pid)"
    fi
    
    if lsof -ti:8011 > /dev/null 2>&1; then
        fastapi_pid=$(lsof -ti:8011)
        fastapi_status="✅ 運行中 (PID: $fastapi_pid)"
    fi
    
    echo "📊 服務器狀態："
    echo "🟦 Django  (端口 8010): $django_status"
    echo "🟩 FastAPI (端口 8011): $fastapi_status"
    
    # 如果有服務運行，測試連接
    if [[ -n "$django_pid" ]]; then
        echo ""
        echo "🟦 測試 Django 連接..."
        if curl -s http://127.0.0.1:8010/io-task > /dev/null 2>&1; then
            echo "   ✅ Django 服務響應正常"
        else
            echo "   ❌ Django 服務無響應"
        fi
    fi
    
    if [[ -n "$fastapi_pid" ]]; then
        echo ""
        echo "🟩 測試 FastAPI 連接..."
        if curl -s http://127.0.0.1:8011/io-task > /dev/null 2>&1; then
            echo "   ✅ FastAPI 服務響應正常"
        else
            echo "   ❌ FastAPI 服務無響應"
        fi
    fi
    
    echo ""
    echo "🔧 可用命令："
    if [[ -z "$django_pid" && -z "$fastapi_pid" ]]; then
        echo "   $0 start     # 啟動服務"
    elif [[ -n "$django_pid" || -n "$fastapi_pid" ]]; then
        echo "   $0 stop      # 停止服務"
        echo "   $0 restart   # 重啟服務"
        echo "   ./run_endpoint_test.sh io-task 100 50  # 執行測試"
    fi
    
    # 檢查日誌文件
    if [[ -d "$LOGS_DIR" ]]; then
        echo ""
        echo "📝 日誌文件："
        if [[ -f "$LOGS_DIR/django.log" ]]; then
            log_size=$(wc -l < "$LOGS_DIR/django.log")
            echo "   $LOGS_DIR/django.log ($log_size 行)"
        fi
        if [[ -f "$LOGS_DIR/fastapi.log" ]]; then
            log_size=$(wc -l < "$LOGS_DIR/fastapi.log")
            echo "   $LOGS_DIR/fastapi.log ($log_size 行)"
        fi
    fi
}

# 停止服務
stop_services() {
    log_info "停止 Django vs FastAPI 服務器"
    
    # 檢查是否有運行的服務
    django_running=false
    fastapi_running=false
    
    if lsof -ti:8010 > /dev/null 2>&1; then
        django_running=true
    fi
    
    if lsof -ti:8011 > /dev/null 2>&1; then
        fastapi_running=true
    fi
    
    if [[ "$django_running" == false && "$fastapi_running" == false ]]; then
        log_info "沒有發現運行中的服務"
        return 0
    fi
    
    # 停止服務
    stopped_count=0
    
    if [[ "$django_running" == true ]]; then
        echo "🟦 停止 Django 服務 (端口 8010)..."
        if lsof -ti:8010 | xargs kill -9 2>/dev/null; then
            echo "   ✅ Django 服務已停止"
            ((stopped_count++))
        else
            echo "   ⚠️  停止 Django 服務時發生錯誤"
        fi
    else
        echo "🟦 Django 服務未運行"
    fi
    
    if [[ "$fastapi_running" == true ]]; then
        echo "🟩 停止 FastAPI 服務 (端口 8011)..."
        if lsof -ti:8011 | xargs kill -9 2>/dev/null; then
            echo "   ✅ FastAPI 服務已停止"
            ((stopped_count++))
        else
            echo "   ⚠️  停止 FastAPI 服務時發生錯誤"
        fi
    else
        echo "🟩 FastAPI 服務未運行"
    fi
    
    # 清理 PID 文件
    if [[ -d "$LOGS_DIR" ]]; then
        rm -f "$LOGS_DIR"/{django,fastapi}.pid
    fi
    
    # 等待確保服務完全停止
    sleep 2
    
    # 最終檢查
    echo ""
    echo "📊 最終狀態："
    django_final="✅ 已停止"
    fastapi_final="✅ 已停止"
    
    if lsof -ti:8010 > /dev/null 2>&1; then
        django_final="❌ 仍在運行"
    fi
    
    if lsof -ti:8011 > /dev/null 2>&1; then
        fastapi_final="❌ 仍在運行"
    fi
    
    echo "🟦 Django  (8010): $django_final"
    echo "🟩 FastAPI (8011): $fastapi_final"
    
    if [[ "$django_final" == "✅ 已停止" && "$fastapi_final" == "✅ 已停止" ]]; then
        log_success "所有服務已成功停止！"
        return 0
    else
        log_warning "部分服務可能仍在運行"
        return 1
    fi
}

# 啟動服務
start_services() {
    cd "$PROJECT_DIR"
    
    log_info "啟動 Django vs FastAPI 服務器"
    
    
    # 停止現有服務（如果有的話）
    log_info "停止現有服務..."
    for port in 8010 8011; do
        if lsof -ti:$port > /dev/null 2>&1; then
            echo "  停止端口 $port 上的服務..."
            lsof -ti:$port | xargs kill -9 2>/dev/null || true
        fi
    done
    sleep 2
    
    # 創建日誌目錄（如果不存在）
    mkdir -p "$LOGS_DIR"
    
    # 啟動 Django 服務
    echo "🟦 啟動 Django 服務 (端口 8010)..."
    cd djtest
    nohup uvicorn config.asgi:application --port 8010 --log-level error > "$LOGS_DIR/django.log" 2>&1 &
    DJANGO_PID=$!
    cd ..
    
    # 啟動 FastAPI 服務
    echo "🟩 啟動 FastAPI 服務 (端口 8011)..."
    nohup uvicorn fastapi_app:app --port 8011 --log-level error > "$LOGS_DIR/fastapi.log" 2>&1 &
    FASTAPI_PID=$!
    
    # 等待服務啟動
    log_info "等待服務啟動..."
    sleep 5
    
    # 檢查服務狀態
    django_status="❌ 啟動失敗"
    fastapi_status="❌ 啟動失敗"
    
    if curl -s http://127.0.0.1:8010/io-task > /dev/null 2>&1; then
        django_status="✅ 運行中"
    fi
    
    if curl -s http://127.0.0.1:8011/io-task > /dev/null 2>&1; then
        fastapi_status="✅ 運行中"
    fi
    
    echo ""
    echo "📊 服務狀態："
    echo "🟦 Django  (8010): $django_status"
    echo "🟩 FastAPI (8011): $fastapi_status"
    
    # 保存 PID 到文件以便後續停止
    echo "$DJANGO_PID" > "$LOGS_DIR/django.pid"
    echo "$FASTAPI_PID" > "$LOGS_DIR/fastapi.pid"
    
    echo ""
    echo "🔧 測試服務："
    echo "   curl http://127.0.0.1:8010/io-task    # 測試 Django"
    echo "   curl http://127.0.0.1:8011/io-task    # 測試 FastAPI"
    echo ""
    echo "🧪 執行效能測試："
    echo "   ./run_endpoint_test.sh io-task 100 50"
    
    if [[ "$django_status" == "✅ 運行中" && "$fastapi_status" == "✅ 運行中" ]]; then
        echo ""
        log_success "所有服務已成功啟動！"
        return 0
    else
        echo ""
        log_warning "部分服務啟動失敗，請檢查日誌："
        echo "   tail -f $LOGS_DIR/django.log"
        echo "   tail -f $LOGS_DIR/fastapi.log"
        return 1
    fi
}

# 重啟服務
restart_services() {
    log_info "重啟服務器..."
    stop_services
    sleep 2
    start_services
}

# 主函數
main() {
    case "${1:-help}" in
        "start")
            start_services
            ;;
        "stop")
            stop_services
            ;;
        "status")
            check_services
            ;;
        "restart")
            restart_services
            ;;
        "help"|"-h"|"--help")
            show_usage
            ;;
        *)
            echo "❌ 未知命令: $1"
            echo ""
            show_usage
            exit 1
            ;;
    esac
}

# 執行主函數
main "$@"