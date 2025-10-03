import pytest
import httpx
import asyncio
import time
from fastapi.testclient import TestClient
from fastapi_app import app

# 同步測試客戶端
client = TestClient(app)

class TestFastAPIEndpoints:
    """測試 FastAPI 端點"""
    
    def test_io_task_endpoint(self):
        """測試基本 I/O 任務端點"""
        response = client.get("/io-task")
        
        # 檢查回應狀態碼
        assert response.status_code == 200
        
        # 檢查回應內容
        data = response.json()
        assert data["msg"] == "done"
    
    def test_io_task_gather_endpoint(self):
        """測試 asyncio.gather 優化的端點"""
        response = client.get("/io-task-gather")
        
        # 檢查回應狀態碼
        assert response.status_code == 200
        
        # 檢查回應內容
        data = response.json()
        assert data["msg"] == "done"
        assert data["tasks_completed"] == 100
        assert data["total_work_time"] == "1.0s equivalent"

@pytest.mark.asyncio
class TestFastAPIAsync:
    """異步測試 FastAPI"""
    
    async def test_concurrent_requests(self):
        """測試並發請求處理"""
        from httpx import ASGITransport
        
        async with httpx.AsyncClient(
            transport=ASGITransport(app=app), 
            base_url="http://testserver"
        ) as ac:
            async def make_request():
                response = await ac.get("/io-task-gather")
                return response.status_code
            
            # 同時發送 5 個請求
            tasks = [make_request() for _ in range(5)]
            results = await asyncio.gather(*tasks)
            
            # 所有請求都應該成功
            assert all(status == 200 for status in results)

class TestAPIComparison:
    """API 回應格式比較測試"""
    
    def test_response_format_consistency(self):
        """測試兩個框架的回應格式一致性"""
        # 測試基本端點
        fastapi_response = client.get("/io-task").json()
        
        # 檢查必要欄位
        assert "msg" in fastapi_response
        assert fastapi_response["msg"] == "done"
        
        # 測試 gather 端點
        gather_response = client.get("/io-task-gather").json()
        assert "msg" in gather_response
        assert "tasks_completed" in gather_response
        assert "total_work_time" in gather_response
        assert gather_response["msg"] == "done"
        assert gather_response["tasks_completed"] == 100