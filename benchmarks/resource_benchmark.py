#!/usr/bin/env python3
"""
Django vs FastAPI 資源監控效能測試
包含 CPU、記憶體、網路等系統資源監控
"""

import asyncio
import aiohttp
import time
import json
import sys
import statistics
import psutil
import threading
from typing import Dict, List, Tuple
from datetime import datetime

class ResourceMonitor:
    def __init__(self):
        self.cpu_usage = []
        self.memory_usage = []
        self.network_io = []
        self.monitoring = False
        self.start_time = None
        
    def start_monitoring(self):
        """開始資源監控"""
        self.monitoring = True
        self.start_time = time.time()
        self.cpu_usage = []
        self.memory_usage = []
        self.network_io = []
        
        # 在背景執行緒中監控資源
        monitor_thread = threading.Thread(target=self._monitor_resources)
        monitor_thread.daemon = True
        monitor_thread.start()
        
    def stop_monitoring(self):
        """停止資源監控"""
        self.monitoring = False
        time.sleep(0.5)  # 等待最後一次監控完成
        
    def _monitor_resources(self):
        """監控系統資源（在背景執行緒中運行）"""
        while self.monitoring:
            try:
                # CPU 使用率
                cpu_percent = psutil.cpu_percent(interval=0.1)
                
                # 記憶體使用率
                memory = psutil.virtual_memory()
                
                # 網路 I/O
                network = psutil.net_io_counters()
                
                timestamp = time.time() - self.start_time
                
                self.cpu_usage.append((timestamp, cpu_percent))
                self.memory_usage.append((timestamp, memory.percent, memory.used / 1024 / 1024))  # MB
                self.network_io.append((timestamp, network.bytes_sent, network.bytes_recv))
                
                time.sleep(0.1)  # 每 100ms 監控一次
            except Exception as e:
                print(f"監控錯誤: {e}")
                break
                
    def get_stats(self) -> Dict:
        """獲取資源使用統計"""
        if not self.cpu_usage:
            return {}
            
        cpu_values = [usage[1] for usage in self.cpu_usage]
        memory_values = [usage[1] for usage in self.memory_usage]
        memory_mb_values = [usage[2] for usage in self.memory_usage]
        
        # 計算網路傳輸總量
        if len(self.network_io) >= 2:
            start_net = self.network_io[0]
            end_net = self.network_io[-1]
            bytes_sent = end_net[1] - start_net[1]
            bytes_recv = end_net[2] - start_net[2]
        else:
            bytes_sent = bytes_recv = 0
            
        return {
            "cpu": {
                "avg": statistics.mean(cpu_values),
                "max": max(cpu_values),
                "min": min(cpu_values),
                "std": statistics.stdev(cpu_values) if len(cpu_values) > 1 else 0
            },
            "memory": {
                "avg_percent": statistics.mean(memory_values),
                "max_percent": max(memory_values),
                "avg_mb": statistics.mean(memory_mb_values),
                "max_mb": max(memory_mb_values)
            },
            "network": {
                "bytes_sent": bytes_sent,
                "bytes_recv": bytes_recv,
                "total_mb": (bytes_sent + bytes_recv) / 1024 / 1024
            },
            "duration": len(self.cpu_usage) * 0.1  # 總監控時間
        }

class ResourceBenchmark:
    def __init__(self):
        self.django_url = "http://127.0.0.1:8010"
        self.fastapi_url = "http://127.0.0.1:8011"
        
    async def test_endpoint_with_resources(self, session: aiohttp.ClientSession, 
                                         url: str, endpoint: str, 
                                         requests: int, concurrency: int) -> Tuple[Dict, Dict]:
        """測試端點並監控資源使用"""
        full_url = f"{url}/{endpoint}"
        
        # 創建資源監控器
        monitor = ResourceMonitor()
        
        print(f"  ⏳ 執行 {requests} 個請求，並發數: {concurrency}")
        
        # 開始監控
        monitor.start_monitoring()
        
        # 執行效能測試
        start_time = time.time()
        response_times = []
        successful_requests = 0
        failed_requests = 0
        
        semaphore = asyncio.Semaphore(concurrency)
        
        async def make_request(request_id: int) -> float:
            async with semaphore:
                try:
                    request_start = time.time()
                    async with session.get(full_url) as response:
                        await response.text()
                        if response.status == 200:
                            return time.time() - request_start
                        else:
                            return -1
                except Exception as e:
                    return -1
        
        # 執行所有請求
        tasks = [make_request(i) for i in range(requests)]
        results = await asyncio.gather(*tasks)
        
        end_time = time.time()
        
        # 停止監控
        monitor.stop_monitoring()
        
        # 處理結果
        for result in results:
            if result > 0:
                response_times.append(result * 1000)  # 轉換為毫秒
                successful_requests += 1
            else:
                failed_requests += 1
        
        total_time = end_time - start_time
        rps = successful_requests / total_time if total_time > 0 else 0
        
        # 效能統計
        performance_stats = {
            "successful_requests": successful_requests,
            "failed_requests": failed_requests,
            "total_time": total_time,
            "rps": rps,
            "avg_response_time": statistics.mean(response_times) if response_times else 0,
            "median_response_time": statistics.median(response_times) if response_times else 0,
            "p95_response_time": self._percentile(response_times, 95) if response_times else 0,
            "min_response_time": min(response_times) if response_times else 0,
            "max_response_time": max(response_times) if response_times else 0,
            "response_time_std": statistics.stdev(response_times) if len(response_times) > 1 else 0
        }
        
        # 資源統計
        resource_stats = monitor.get_stats()
        
        return performance_stats, resource_stats
    
    def _percentile(self, data: List[float], percentile: int) -> float:
        """計算百分位數"""
        if not data:
            return 0
        sorted_data = sorted(data)
        index = int(percentile / 100 * len(sorted_data))
        return sorted_data[min(index, len(sorted_data) - 1)]
    
    async def compare_frameworks(self, endpoint: str, requests: int, concurrency: int):
        """比較兩個框架的效能和資源使用"""
        print("=" * 80)
        print("🔥 Django vs FastAPI 資源監控比較測試")
        print("=" * 80)
        print(f"🔄 正在測試端點: {endpoint}")
        print(f"📊 並發用戶: {concurrency}, 總請求數: {requests}")
        print("=" * 60)
        
        async with aiohttp.ClientSession() as session:
            # 測試 Django
            print("🟢 測試 Django (ASGI 模式):", self.django_url)
            django_perf, django_resources = await self.test_endpoint_with_resources(
                session, self.django_url, endpoint, requests, concurrency
            )
            print(f"  ✅ 完成! 成功: {django_perf['successful_requests']}, 失敗: {django_perf['failed_requests']}")
            print(f"  📊 效能: {django_perf['avg_response_time']:.1f}ms, RPS: {django_perf['rps']:.1f}")
            print(f"  💾 資源: CPU {django_resources.get('cpu', {}).get('avg', 0):.1f}%, 記憶體 {django_resources.get('memory', {}).get('avg_mb', 0):.1f}MB")
            
            # 等待一下讓系統穩定
            await asyncio.sleep(2)
            
            # 測試 FastAPI
            print("🔵 測試 FastAPI:", self.fastapi_url)
            fastapi_perf, fastapi_resources = await self.test_endpoint_with_resources(
                session, self.fastapi_url, endpoint, requests, concurrency
            )
            print(f"  ✅ 完成! 成功: {fastapi_perf['successful_requests']}, 失敗: {fastapi_perf['failed_requests']}")
            print(f"  📊 效能: {fastapi_perf['avg_response_time']:.1f}ms, RPS: {fastapi_perf['rps']:.1f}")
            print(f"  💾 資源: CPU {fastapi_resources.get('cpu', {}).get('avg', 0):.1f}%, 記憶體 {fastapi_resources.get('memory', {}).get('avg_mb', 0):.1f}MB")
        
        # 生成比較報告
        self._generate_comparison_report(endpoint, django_perf, django_resources, 
                                       fastapi_perf, fastapi_resources)
        
        # 保存詳細結果
        self._save_results(endpoint, requests, concurrency, 
                          django_perf, django_resources, 
                          fastapi_perf, fastapi_resources)
    
    def _safe_percentage_diff(self, new_value: float, old_value: float) -> str:
        """安全計算百分比差異，避免除零錯誤"""
        if old_value == 0:
            if new_value == 0:
                return "0.0%"
            else:
                return "∞%"  # 無窮大
        return f"{((new_value - old_value) / old_value * 100):+.1f}%"
    
    def _generate_comparison_report(self, endpoint: str, 
                                  django_perf: Dict, django_resources: Dict,
                                  fastapi_perf: Dict, fastapi_resources: Dict):
        """生成比較報告"""
        print("\n" + "=" * 60)
        print(f"📊 {endpoint.upper().replace('-', '-')} 端點比較結果")
        print("=" * 60)
        
        # 效能比較表格
        metrics = [
            ("平均響應時間", f"{django_perf['avg_response_time']:.1f}ms", 
             f"{fastapi_perf['avg_response_time']:.1f}ms", 
             self._safe_percentage_diff(fastapi_perf['avg_response_time'], django_perf['avg_response_time'])),
            ("中位數響應時間", f"{django_perf['median_response_time']:.1f}ms", 
             f"{fastapi_perf['median_response_time']:.1f}ms",
             self._safe_percentage_diff(fastapi_perf['median_response_time'], django_perf['median_response_time'])),
            ("95%響應時間", f"{django_perf['p95_response_time']:.1f}ms", 
             f"{fastapi_perf['p95_response_time']:.1f}ms",
             self._safe_percentage_diff(fastapi_perf['p95_response_time'], django_perf['p95_response_time'])),
            ("請求/秒", f"{django_perf['rps']:.1f}", 
             f"{fastapi_perf['rps']:.1f}",
             self._safe_percentage_diff(fastapi_perf['rps'], django_perf['rps'])),
            ("成功率", f"{(django_perf['successful_requests'] / max(1, django_perf['successful_requests'] + django_perf['failed_requests']) * 100):.1f}%", 
             f"{(fastapi_perf['successful_requests'] / max(1, fastapi_perf['successful_requests'] + fastapi_perf['failed_requests']) * 100):.1f}%",
             "0.0%" if django_perf['successful_requests'] == fastapi_perf['successful_requests'] else "N/A")
        ]
        
        # 資源使用比較
        if django_resources and fastapi_resources:
            django_cpu = django_resources.get('cpu', {}).get('avg', 0)
            fastapi_cpu = fastapi_resources.get('cpu', {}).get('avg', 0)
            django_mem = django_resources.get('memory', {}).get('avg_mb', 0)
            fastapi_mem = fastapi_resources.get('memory', {}).get('avg_mb', 0)
            
            cpu_diff = self._safe_percentage_diff(fastapi_cpu, django_cpu)
            mem_diff = self._safe_percentage_diff(fastapi_mem, django_mem)
            
            metrics.extend([
                ("平均CPU使用率", f"{django_cpu:.1f}%", f"{fastapi_cpu:.1f}%", cpu_diff),
                ("平均記憶體使用", f"{django_mem:.1f}MB", f"{fastapi_mem:.1f}MB", mem_diff)
            ])
        
        # 打印表格
        print(f"{'指標':<20} {'Django (ASGI)':<15} {'FastAPI':<15} {'差異':<15}")
        print("-" * 70)
        for metric, django_val, fastapi_val, diff in metrics:
            print(f"{metric:<20} {django_val:<15} {fastapi_val:<15} {diff:<15}")
        print("-" * 70)
        
        # 判斷勝者 - 安全處理除零錯誤
        if django_perf['rps'] == 0:
            if fastapi_perf['rps'] == 0:
                winner = "平手"
                improvement = "0.0%"
            else:
                winner = "FastAPI"
                improvement = "∞%"
        else:
            rps_improvement = ((fastapi_perf['rps'] - django_perf['rps']) / django_perf['rps'] * 100)
            if abs(rps_improvement) < 5:
                winner = "平手"
                improvement = f"{abs(rps_improvement):.1f}%"
            elif rps_improvement > 0:
                winner = "FastAPI"
                improvement = f"{rps_improvement:+.1f}%"
            else:
                winner = "Django"
                improvement = f"{abs(rps_improvement):+.1f}%"
            
        print(f"🏆 勝者: {winner} (性能差異 {improvement})")
        print("=" * 60)
    
    def _save_results(self, endpoint: str, requests: int, concurrency: int,
                     django_perf: Dict, django_resources: Dict,
                     fastapi_perf: Dict, fastapi_resources: Dict):
        """保存測試結果到文件"""
        results = {
            "timestamp": datetime.now().isoformat(),
            "test_config": {
                "endpoint": endpoint,
                "requests": requests,
                "concurrency": concurrency
            },
            "django": {
                "framework": "Django 5.x (ASGI)",
                "performance": django_perf,
                "resources": django_resources
            },
            "fastapi": {
                "framework": "FastAPI + Uvicorn",
                "performance": fastapi_perf,
                "resources": fastapi_resources
            }
        }
        
        filename = f"resource_benchmark_results_{endpoint}_{requests}req_{concurrency}conc.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"\n📁 詳細結果已保存至: {filename}")

async def main():
    if len(sys.argv) < 2:
        print("使用方式: python resource_benchmark.py <endpoint> [requests] [concurrency]")
        print("端點選項: io-task, io-task-gather, heavy-io, heavy-io-gather, all")
        sys.exit(1)
    
    endpoint = sys.argv[1]
    requests = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    concurrency = int(sys.argv[3]) if len(sys.argv) > 3 else 50
    
    benchmark = ResourceBenchmark()
    
    if endpoint == "all":
        # 測試所有端點
        all_endpoints = ["io-task", "io-task-gather", "heavy-io", "heavy-io-gather"]
        
        print("🔥 測試所有端點模式")
        print("=" * 80)
        
        for i, ep in enumerate(all_endpoints, 1):
            print(f"\n🔄 第 {i}/{len(all_endpoints)} 個端點: {ep}")
            print("-" * 60)
            
            try:
                await benchmark.compare_frameworks(ep, requests, concurrency)
            except Exception as e:
                print(f"❌ 端點 {ep} 測試失敗: {e}")
            
            # 在端點之間等待，讓系統穩定
            if i < len(all_endpoints):
                print("\n⏳ 等待系統穩定中...")
                await asyncio.sleep(3)
        
        print("\n" + "=" * 80)
        print("✅ 所有端點測試完成！")
        print("=" * 80)
    else:
        # 測試單一端點
        await benchmark.compare_frameworks(endpoint, requests, concurrency)

if __name__ == "__main__":
    asyncio.run(main())