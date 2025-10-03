from django.shortcuts import render

# Create your views here.
from django.http import JsonResponse
import asyncio

async def io_task(request):
    await asyncio.sleep(1)
    return JsonResponse({"msg": "done"})

async def io_task_gather(request):
    # 使用 asyncio.gather 同時執行多個 I/O 任務
    async def single_io_task():
        await asyncio.sleep(0.01)  # 每個任務 0.01 秒
        return "task_done"
    
    # 同時執行 100 個任務，總工作量相同但並行執行
    tasks = [single_io_task() for _ in range(100)]
    results = await asyncio.gather(*tasks)
    
    return JsonResponse({
        "msg": "done", 
        "tasks_completed": len(results), 
        "total_work_time": "1.0s equivalent"
    })

async def heavy_io_task(request):
    """更重的 I/O 負載測試：5 秒的順序任務"""
    await asyncio.sleep(5)
    return JsonResponse({"msg": "heavy task done", "duration": "5s"})

async def heavy_io_gather(request):
    """使用 gather 優化：500 個 0.01 秒的並行任務"""
    async def single_io_task():
        await asyncio.sleep(0.01)
        return "task_done"
    
    # 總工作量 5 秒但並行執行
    tasks = [single_io_task() for _ in range(500)]
    results = await asyncio.gather(*tasks)
    
    return JsonResponse({
        "msg": "heavy gather done", 
        "tasks_completed": len(results), 
        "total_work_time": "5.0s equivalent"
    })