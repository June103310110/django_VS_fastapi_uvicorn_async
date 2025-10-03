#!/usr/bin/env python3
"""
Django vs FastAPI 比較測試
支援多端點並發測試的腳本
"""

import asyncio
import sys
import os
import aiohttp
import time
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class EndpointBenchmark:
    def __init__(self):
        # 比較模式的端點映射
        self.comparison_endpoints = {
            'io-task': {
                'django': 'http://127.0.0.1:8010/io-task',
                'fastapi': 'http://127.0.0.1:8011/io-task'
            },
            'io-gather': {
                'django': 'http://127.0.0.1:8010/io-task-gather',
                'fastapi': 'http://127.0.0.1:8011/io-task-gather'
            },
            'heavy-io': {
                'django': 'http://127.0.0.1:8010/heavy-io',
                'fastapi': 'http://127.0.0.1:8011/heavy-io'
            },
            'heavy-gather': {
                'django': 'http://127.0.0.1:8010/heavy-io-gather',
                'fastapi': 'http://127.0.0.1:8011/heavy-io-gather'
            }
        }

    async def run_endpoint_test(self, endpoint_name, concurrent_users, total_requests):
        """執行指定端點的比較測試"""
        if endpoint_name not in self.comparison_endpoints:
            print(f"錯誤: 未知的端點 '{endpoint_name}'")
            print(f"可用端點: {', '.join(self.comparison_endpoints.keys())}")
            return
        
        endpoints = self.comparison_endpoints[endpoint_name]
        
        print(f"🔄 正在測試端點: {endpoint_name}")
        print(f"📊 並發用戶: {concurrent_users}, 總請求數: {total_requests}")
        print("=" * 60)
        
        results = {}
        
        # 測試 Django
        print(f"🟢 測試 Django: {endpoints['django']}")
        django_result = await self.test_single_endpoint(
            endpoints['django'], concurrent_users, total_requests
        )
        results['django'] = django_result
        print()
        
        # 測試 FastAPI
        print(f"🔵 測試 FastAPI: {endpoints['fastapi']}")
        fastapi_result = await self.test_single_endpoint(
            endpoints['fastapi'], concurrent_users, total_requests
        )
        results['fastapi'] = fastapi_result
        print()
        
        # 比較結果
        self.show_comparison(endpoint_name, results)
    
    async def test_single_endpoint(self, url, concurrent_users, total_requests):
        """測試單一端點"""
        # 使用簡化的測試邏輯
        connector = aiohttp.TCPConnector(limit=concurrent_users)
        timeout = aiohttp.ClientTimeout(total=30)
        
        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            semaphore = asyncio.Semaphore(concurrent_users)
            
            async def make_request(request_id):
                async with semaphore:
                    start_time = time.time()
                    try:
                        async with session.get(url) as response:
                            await response.text()
                            end_time = time.time()
                            return {
                                'request_id': request_id,
                                'status': response.status,
                                'response_time': (end_time - start_time) * 1000,  # 轉換為毫秒
                                'success': response.status == 200
                            }
                    except Exception as e:
                        return {
                            'request_id': request_id,
                            'status': 0,
                            'response_time': -1,
                            'success': False,
                            'error': str(e)
                        }
            
            # 執行所有請求
            print(f"  ⏳ 執行 {total_requests} 個請求，並發數: {concurrent_users}")
            start_time = time.time()
            
            tasks = [make_request(i) for i in range(total_requests)]
            results = await asyncio.gather(*tasks)
            
            end_time = time.time()
            total_duration = end_time - start_time
            
            # 計算統計數據
            successful_requests = [r for r in results if r['success']]
            failed_requests = [r for r in results if not r['success']]
            
            if successful_requests:
                response_times = [r['response_time'] for r in successful_requests]
                
                stats = {
                    'total_requests': total_requests,
                    'successful_requests': len(successful_requests),
                    'failed_requests': len(failed_requests),
                    'success_rate': (len(successful_requests) / total_requests) * 100,
                    'avg_response_time': sum(response_times) / len(response_times),
                    'min_response_time': min(response_times),
                    'max_response_time': max(response_times),
                    'median_response_time': sorted(response_times)[len(response_times)//2],
                    'p95_response_time': sorted(response_times)[int(len(response_times) * 0.95)],
                    'requests_per_second': total_requests / total_duration,
                    'total_duration': total_duration
                }
            else:
                stats = {
                    'total_requests': total_requests,
                    'successful_requests': 0,
                    'failed_requests': total_requests,
                    'success_rate': 0.0,
                    'avg_response_time': 0,
                    'min_response_time': 0,
                    'max_response_time': 0,
                    'median_response_time': 0,
                    'p95_response_time': 0,
                    'requests_per_second': 0,
                    'total_duration': total_duration
                }
            
            print(f"  ✅ 完成! 成功: {stats['successful_requests']}, 失敗: {stats['failed_requests']}")
            print(f"  📊 平均響應時間: {stats['avg_response_time']:.1f}ms, RPS: {stats['requests_per_second']:.1f}")
            
            return {'stats': stats, 'results': results}
    
    def show_comparison(self, endpoint_name, results):
        """顯示比較結果"""
        print("=" * 60)
        print(f"📊 {endpoint_name.upper()} 端點比較結果")
        print("=" * 60)
        
        django_stats = results['django']['stats']
        fastapi_stats = results['fastapi']['stats']
        
        print(f"{'指標':<20} {'Django':<15} {'FastAPI':<15} {'差異':<15}")
        print("-" * 65)
        
        # 比較各項指標
        metrics = [
            ('平均響應時間', 'avg_response_time', 'ms'),
            ('中位數響應時間', 'median_response_time', 'ms'),
            ('95%響應時間', 'p95_response_time', 'ms'),
            ('最小響應時間', 'min_response_time', 'ms'),
            ('最大響應時間', 'max_response_time', 'ms'),
            ('請求/秒', 'requests_per_second', '/s'),
            ('成功率', 'success_rate', '%'),
        ]
        
        for label, key, unit in metrics:
            django_val = django_stats[key]
            fastapi_val = fastapi_stats[key]
            
            if key == 'success_rate':
                django_display = f"{django_val:.1f}%"
                fastapi_display = f"{fastapi_val:.1f}%"
                diff = fastapi_val - django_val
                diff_display = f"{diff:+.1f}%"
            elif key == 'requests_per_second':
                django_display = f"{django_val:.1f}"
                fastapi_display = f"{fastapi_val:.1f}"
                diff = ((fastapi_val - django_val) / django_val) * 100
                diff_display = f"{diff:+.1f}%"
            else:
                django_display = f"{django_val:.1f}ms"
                fastapi_display = f"{fastapi_val:.1f}ms"
                diff = ((fastapi_val - django_val) / django_val) * 100
                diff_display = f"{diff:+.1f}%"
            
            print(f"{label:<20} {django_display:<15} {fastapi_display:<15} {diff_display:<15}")
        
        print("-" * 65)
        
        # 判斷勝者
        django_rps = django_stats['requests_per_second']
        fastapi_rps = fastapi_stats['requests_per_second']
        
        if fastapi_rps > django_rps:
            winner = "FastAPI"
            improvement = ((fastapi_rps - django_rps) / django_rps) * 100
        else:
            winner = "Django"
            improvement = ((django_rps - fastapi_rps) / fastapi_rps) * 100
        
        print(f"🏆 勝者: {winner} (性能提升 {improvement:.1f}%)")
        print("=" * 60)

    async def run_all_tests(self, concurrent_users, total_requests):
        """執行所有端點的比較測試"""
        print(f"🚀 開始執行所有端點的比較測試")
        print(f"📊 並發用戶: {concurrent_users}, 總請求數: {total_requests}")
        print("=" * 80)
        
        all_results = {}
        
        for endpoint_name in self.comparison_endpoints.keys():
            print(f"\n{'='*20} 測試 {endpoint_name.upper()} {'='*20}")
            await self.run_endpoint_test(endpoint_name, concurrent_users, total_requests)
            print("\n")
        
        print("🎯 所有測試完成！")

    async def run_test(self, endpoint_spec, total_requests, concurrency):
        """執行測試"""
        print("=" * 80)
        print("🧪 Django vs FastAPI 比較測試")
        print("=" * 80)
        
        # 確定要測試的端點
        if endpoint_spec == "all":
            await self.run_all_tests(concurrency, total_requests)
        elif endpoint_spec in self.comparison_endpoints:
            await self.run_endpoint_test(endpoint_spec, concurrency, total_requests)
        else:
            print(f"❌ 未知的端點: {endpoint_spec}")
            print(f"📍 可用端點: {', '.join(self.comparison_endpoints.keys())}")
            return

async def main():
    if len(sys.argv) < 2:
        print("❌ 參數不足")
        print("🔧 使用方式: python endpoint_benchmark.py [端點] [請求數] [並發數]")
        return
    
    endpoint_spec = sys.argv[1]
    total_requests = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    concurrency = int(sys.argv[3]) if len(sys.argv) > 3 else 50
    
    benchmark = EndpointBenchmark()
    await benchmark.run_test(endpoint_spec, total_requests, concurrency)

if __name__ == "__main__":
    asyncio.run(main())