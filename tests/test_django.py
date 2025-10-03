import os
import sys
import django
from django.conf import settings
from django.test import TestCase, AsyncClient
from django.urls import reverse
import asyncio
import json
import time

# 設定 Django 環境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
sys.path.append('/home/june/django_fastapi/djtest')
django.setup()

class AsyncViewTestCase(TestCase):
    """測試 Django 異步視圖"""
    
    def setUp(self):
        self.client = AsyncClient()
    
    async def test_io_task_endpoint(self):
        """測試基本 I/O 任務端點"""
        response = await self.client.get('/io-task/')
        
        # 檢查回應狀態碼
        self.assertEqual(response.status_code, 200)
        
        # 檢查回應內容
        data = json.loads(response.content)
        self.assertEqual(data['msg'], 'done')
    
    async def test_io_task_gather_endpoint(self):
        """測試 asyncio.gather 優化的端點"""
        response = await self.client.get('/io-task-gather/')
        
        # 檢查回應狀態碼
        self.assertEqual(response.status_code, 200)
        
        # 檢查回應內容
        data = json.loads(response.content)
        self.assertEqual(data['msg'], 'done')
        self.assertEqual(data['tasks_completed'], 100)
        self.assertEqual(data['total_work_time'], '1.0s equivalent')
    
    async def test_concurrent_requests(self):
        """測試並發請求處理"""
        async def make_request():
            response = await self.client.get('/io-task-gather/')
            return response.status_code
        
        # 同時發送 5 個請求
        tasks = [make_request() for _ in range(5)]
        results = await asyncio.gather(*tasks)
        
        # 所有請求都應該成功
        self.assertTrue(all(status == 200 for status in results))
