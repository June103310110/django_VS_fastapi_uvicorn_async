from django.test import TestCase, AsyncClient
from django.urls import reverse
import asyncio
import json
import time

class AsyncViewTestCase(TestCase):
    """測試 Django 異步視圖"""
    
    def setUp(self):
        self.client = AsyncClient()
    
    async def test_io_task_endpoint(self):
        """測試基本 I/O 任務端點"""
        start_time = time.time()
        response = await self.client.get('/io-task/')
        end_time = time.time()
        
        # 檢查回應狀態碼
        self.assertEqual(response.status_code, 200)
        
        # 檢查回應內容
        data = json.loads(response.content)
        self.assertEqual(data['msg'], 'done')
        
        # 檢查執行時間（應該約 1 秒）
        execution_time = end_time - start_time
        self.assertGreaterEqual(execution_time, 0.9)
        self.assertLessEqual(execution_time, 1.2)
    
    async def test_io_task_gather_endpoint(self):
        """測試 asyncio.gather 優化的端點"""
        start_time = time.time()
        response = await self.client.get('/io-task-gather/')
        end_time = time.time()
        
        # 檢查回應狀態碼
        self.assertEqual(response.status_code, 200)
        
        # 檢查回應內容
        data = json.loads(response.content)
        self.assertEqual(data['msg'], 'done')
        self.assertEqual(data['tasks_completed'], 100)
        self.assertEqual(data['total_work_time'], '1.0s equivalent')
        
        # 檢查執行時間（應該遠小於 1 秒，約 0.01 秒）
        execution_time = end_time - start_time
        self.assertLessEqual(execution_time, 0.1)  # 應該很快
    
    async def test_concurrent_requests(self):
        """測試並發請求處理"""
        async def make_request():
            response = await self.client.get('/io-task-gather/')
            return response.status_code
        
        # 同時發送 10 個請求
        start_time = time.time()
        tasks = [make_request() for _ in range(10)]
        results = await asyncio.gather(*tasks)
        end_time = time.time()
        
        # 所有請求都應該成功
        self.assertTrue(all(status == 200 for status in results))
        
        # 總時間應該不會比單個請求慢太多（並發處理的優勢）
        execution_time = end_time - start_time
        self.assertLessEqual(execution_time, 0.5)  # 並發執行應該很快

class PerformanceTestCase(TestCase):
    """Django 效能測試"""
    
    def setUp(self):
        self.client = AsyncClient()
    
    async def test_gather_vs_sequential_performance(self):
        """比較 gather 和順序執行的效能差異"""
        
        # 測試 gather 版本
        gather_times = []
        for _ in range(5):
            start_time = time.time()
            await self.client.get('/io-task-gather/')
            end_time = time.time()
            gather_times.append(end_time - start_time)
        
        # 測試基本版本
        basic_times = []
        for _ in range(5):
            start_time = time.time()
            await self.client.get('/io-task/')
            end_time = time.time()
            basic_times.append(end_time - start_time)
        
        avg_gather_time = sum(gather_times) / len(gather_times)
        avg_basic_time = sum(basic_times) / len(basic_times)
        
        # gather 版本應該明顯更快
        self.assertLess(avg_gather_time, avg_basic_time * 0.1)  # 至少快 10 倍
        
        print(f"Average gather time: {avg_gather_time:.3f}s")
        print(f"Average basic time: {avg_basic_time:.3f}s")
        print(f"Performance improvement: {avg_basic_time / avg_gather_time:.1f}x")
