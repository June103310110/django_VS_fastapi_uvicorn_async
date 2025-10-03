# fastapi_app.py
from fastapi import FastAPI
import asyncio
import time
import os

# 限制 CPU 使用 - 設定為 2 個執行緒
os.environ["OMP_NUM_THREADS"] = "2"
os.environ["OPENBLAS_NUM_THREADS"] = "2"
os.environ["MKL_NUM_THREADS"] = "2"
os.environ["VECLIB_MAXIMUM_THREADS"] = "2"
os.environ["NUMEXPR_NUM_THREADS"] = "2"

app = FastAPI()

@app.get("/io-task")
async def io_task():
    # 模擬 I/O（例如呼叫外部 API）
    await asyncio.sleep(1)
    return {"msg": "done"}

@app.get("/io-task-gather")
async def io_task_gather():
    # 使用 asyncio.gather 同時執行多個 I/O 任務
    async def single_io_task():
        await asyncio.sleep(0.01)  # 每個任務 0.01 秒
        return "task_done"
    
    # 同時執行 100 個任務，總工作量相同但並行執行
    tasks = [single_io_task() for _ in range(100)]
    results = await asyncio.gather(*tasks)
    
    return {"msg": "done", "tasks_completed": len(results), "total_work_time": "1.0s equivalent"}

@app.get("/heavy-io")
async def heavy_io_task():
    # 更重的 I/O 負載測試：5 秒的順序任務
    await asyncio.sleep(5)
    return {"msg": "heavy task done", "duration": "5s"}

@app.get("/heavy-io-gather") 
async def heavy_io_gather():
    # 使用 gather 優化：500 個 0.01 秒的並行任務
    async def single_io_task():
        await asyncio.sleep(0.01)
        return "task_done"
    
    # 總工作量 5 秒但並行執行
    tasks = [single_io_task() for _ in range(500)]
    results = await asyncio.gather(*tasks)
    
    return {"msg": "heavy gather done", "tasks_completed": len(results), "total_work_time": "5.0s equivalent"}

# uvicorn fastapi_app:app --workers 1 --port 8011
# hey -n 100 -c 100 http://127.0.0.1:8011/io-task
# hey -n 100 -c 100 http://127.0.0.1:8010/io-task
