#!/usr/bin/env python3
"""
Django vs FastAPI 並發效能測試
使用 asyncio 真正的並發測試，包含詳細分析
"""

import asyncio
import aiohttp
import time
import json
import sys
import statistics
from typing import Dict, List

class ConcurrencyBenchmark:
    def __init__(self):
        self.django_url = "http://127.0.0.1:8010/io-task"
        self.fastapi_url = "http://127.0.0.1:8011/io-task"
    
    async def make_concurrent_request(self, session: aiohttp.ClientSession, url: str, request_id: int) -> Dict:
        """發送單個並發請求並記錄詳細資訊"""
        start_time = time.time()
        try:
            async with session.get(url) as response:
                content = await response.text()
                end_time = time.time()
                
                return {
                    'request_id': request_id,
                    'status': response.status,
                    'response_time': end_time - start_time,
                    'start_time': start_time,
                    'end_time': end_time,
                    'success': response.status == 200
                }
        except Exception as e:
            return {
                'request_id': request_id,
                'status': 0,
                'response_time': -1,
                'start_time': start_time,
                'end_time': time.time(),
                'success': False,
                'error': str(e)
            }
    
    async def test_service_concurrency(self, url: str, service_name: str, 
                                     total_requests: int, concurrency: int) -> Dict:
        """測試服務的並發效能"""
        print(f"🔍 測試 {service_name} (並發數: {concurrency})")
        
        # 使用 semaphore 控制真正的並發數量
        semaphore = asyncio.Semaphore(concurrency)
        test_start_time = time.time()
        
        async def bounded_request(session, req_id):
            async with semaphore:  # 限制並發數
                return await self.make_concurrent_request(session, url, req_id)
        
        # 創建並發任務
        async with aiohttp.ClientSession() as session:
            tasks = [bounded_request(session, i) for i in range(total_requests)]
            
            # 並發執行所有請求
            results = await asyncio.gather(*tasks)
        
        test_end_time = time.time()
        total_test_time = test_end_time - test_start_time
        
        # 分析結果
        successful_results = [r for r in results if r['success']]
        failed_results = [r for r in results if not r['success']]
        
        if not successful_results:
            return {
                'service': service_name,
                'total_requests': total_requests,
                'concurrency': concurrency,
                'total_time': total_test_time,
                'success_rate': 0,
                'requests_per_second': 0,
                'errors': len(failed_results)
            }
        
        response_times = [r['response_time'] for r in successful_results]
        start_times = [r['start_time'] for r in successful_results]
        end_times = [r['end_time'] for r in successful_results]
        
        # 計算並發度驗證
        concurrent_windows = []
        for i in range(len(successful_results)):
            start = start_times[i]
            concurrent_count = sum(1 for j in range(len(successful_results)) 
                                 if start_times[j] <= start <= end_times[j])
            concurrent_windows.append(concurrent_count)
        
        return {
            'service': service_name,
            'total_requests': total_requests,
            'successful_requests': len(successful_results),
            'failed_requests': len(failed_results),
            'concurrency_setting': concurrency,
            'actual_max_concurrency': max(concurrent_windows) if concurrent_windows else 0,
            'avg_concurrency': statistics.mean(concurrent_windows) if concurrent_windows else 0,
            'total_time': round(total_test_time, 4),
            'success_rate': round(len(successful_results) / total_requests * 100, 2),
            'requests_per_second': round(len(successful_results) / total_test_time, 2),
            'avg_response_time': round(statistics.mean(response_times), 4),
            'min_response_time': round(min(response_times), 4),
            'max_response_time': round(max(response_times), 4),
            'p50_response_time': round(statistics.median(response_times), 4),
            'p95_response_time': round(statistics.quantiles(response_times, n=20)[18], 4) if len(response_times) >= 20 else round(max(response_times), 4),
            'p99_response_time': round(statistics.quantiles(response_times, n=100)[98], 4) if len(response_times) >= 100 else round(max(response_times), 4),
            'response_time_std': round(statistics.stdev(response_times), 4) if len(response_times) > 1 else 0,
            'response_times': response_times[:10],  # 只保存前10個用於檢查
            'concurrent_validation': {
                'max_concurrent': max(concurrent_windows) if concurrent_windows else 0,
                'avg_concurrent': round(statistics.mean(concurrent_windows), 2) if concurrent_windows else 0,
                'is_truly_concurrent': max(concurrent_windows) > 1 if concurrent_windows else False
            }
        }
    
    async def check_services(self) -> bool:
        """檢查兩個服務是否都可用"""
        try:
            async with aiohttp.ClientSession() as session:
                django_task = session.get(self.django_url, timeout=5)
                fastapi_task = session.get(self.fastapi_url, timeout=5)
                
                django_resp, fastapi_resp = await asyncio.gather(django_task, fastapi_task)
                
                django_ok = django_resp.status == 200
                fastapi_ok = fastapi_resp.status == 200
                
                if django_ok and fastapi_ok:
                    print("✅ Django 和 FastAPI 服務都正常運行")
                    return True
                else:
                    print(f"❌ 服務狀態異常 - Django: {django_resp.status}, FastAPI: {fastapi_resp.status}")
                    return False
        except Exception as e:
            print(f"❌ 服務連接失敗: {e}")
            return False
    
    def print_detailed_results(self, django_result: Dict, fastapi_result: Dict):
        """打印詳細的測試結果"""
        print("\n" + "=" * 80)
        print("📊 並發效能測試結果")
        print("=" * 80)
        
        # 基本資訊
        print(f"\n🔧 測試配置:")
        print(f"   總請求數: {django_result['total_requests']}")
        print(f"   設定並發數: {django_result['concurrency_setting']}")
        
        # 並發驗證
        print(f"\n🔍 並發驗證:")
        d_val = django_result['concurrent_validation']
        f_val = fastapi_result['concurrent_validation']
        
        print(f"   Django  - 最大實際並發: {d_val['max_concurrent']}, 平均並發: {d_val['avg_concurrent']}, 真正並發: {'✅' if d_val['is_truly_concurrent'] else '❌'}")
        print(f"   FastAPI - 最大實際並發: {f_val['max_concurrent']}, 平均並發: {f_val['avg_concurrent']}, 真正並發: {'✅' if f_val['is_truly_concurrent'] else '❌'}")
        
        # 效能對比表格
        print(f"\n📈 效能對比:")
        headers = ["框架", "總時間(s)", "成功率(%)", "RPS", "平均延遲(s)", "P95(s)", "P99(s)", "標準差(s)"]
        print(f"{headers[0]:<8} {headers[1]:<10} {headers[2]:<9} {headers[3]:<8} {headers[4]:<11} {headers[5]:<8} {headers[6]:<8} {headers[7]:<9}")
        print("-" * 80)
        
        # Django 資料
        print(f"{'Django':<8} {django_result['total_time']:<10} {django_result['success_rate']:<9} "
              f"{django_result['requests_per_second']:<8} {django_result['avg_response_time']:<11} "
              f"{django_result['p95_response_time']:<8} {django_result['p99_response_time']:<8} "
              f"{django_result['response_time_std']:<9}")
        
        # FastAPI 資料
        print(f"{'FastAPI':<8} {fastapi_result['total_time']:<10} {fastapi_result['success_rate']:<9} "
              f"{fastapi_result['requests_per_second']:<8} {fastapi_result['avg_response_time']:<11} "
              f"{fastapi_result['p95_response_time']:<8} {fastapi_result['p99_response_time']:<8} "
              f"{fastapi_result['response_time_std']:<9}")
        
        print("-" * 80)
        
        # 效能差異分析
        if django_result['requests_per_second'] > 0 and fastapi_result['requests_per_second'] > 0:
            rps_diff = ((fastapi_result['requests_per_second'] - django_result['requests_per_second']) / 
                       django_result['requests_per_second'] * 100)
            
            latency_diff = ((django_result['avg_response_time'] - fastapi_result['avg_response_time']) / 
                           django_result['avg_response_time'] * 100)
            
            print(f"\n💡 效能差異分析:")
            if rps_diff > 0:
                print(f"   🚀 FastAPI 吞吐量比 Django 高 {rps_diff:.1f}%")
            else:
                print(f"   🚀 Django 吞吐量比 FastAPI 高 {abs(rps_diff):.1f}%")
            
            if latency_diff > 0:
                print(f"   ⚡ FastAPI 延遲比 Django 低 {latency_diff:.1f}%")
            else:
                print(f"   ⚡ Django 延遲比 FastAPI 低 {abs(latency_diff):.1f}%")
    
    def save_results(self, django_result: Dict, fastapi_result: Dict, filename: str = "benchmark_results.json"):
        """保存完整結果到 JSON"""
        results = {
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'test_type': 'concurrent_benchmark',
            'results': {
                'django': django_result,
                'fastapi': fastapi_result
            },
            'summary': {
                'django_rps': django_result['requests_per_second'],
                'fastapi_rps': fastapi_result['requests_per_second'],
                'fastapi_advantage_percent': round(
                    ((fastapi_result['requests_per_second'] - django_result['requests_per_second']) / 
                     django_result['requests_per_second'] * 100), 2
                ) if django_result['requests_per_second'] > 0 else 0
            }
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 詳細結果已保存到 {filename}")
    
    async def run_comprehensive_test(self, total_requests: int = 100, concurrency: int = 50):
        """執行完整的並發測試"""
        print("=" * 80)
        print("🧪 Django vs FastAPI 並發效能測試")
        print("=" * 80)
        
        if not await self.check_services():
            print("❌ 請先啟動 Django 和 FastAPI 服務")
            return
        
        # 測試 Django
        django_result = await self.test_service_concurrency(
            self.django_url, "Django", total_requests, concurrency)
        
        # 測試 FastAPI
        fastapi_result = await self.test_service_concurrency(
            self.fastapi_url, "FastAPI", total_requests, concurrency)
        
        # 顯示結果
        self.print_detailed_results(django_result, fastapi_result)
        
        # 保存結果
        self.save_results(django_result, fastapi_result)

async def main():
    total_requests = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    concurrency = int(sys.argv[2]) if len(sys.argv) > 2 else 50
    
    benchmark = ConcurrencyBenchmark()
    await benchmark.run_comprehensive_test(total_requests, concurrency)
    
    print(f"\n🔧 使用方式: python {sys.argv[0]} [請求數] [並發數]")
    print(f"   例如: python {sys.argv[0]} 200 100")

if __name__ == "__main__":
    asyncio.run(main())