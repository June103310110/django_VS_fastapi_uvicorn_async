# fastapi_app.py
from fastapi import FastAPI
import asyncio
import time

app = FastAPI()

@app.get("/io-task")
async def io_task():
    # 模擬 I/O（例如呼叫外部 API）
    await asyncio.sleep(1)
    return {"msg": "done"}

# uvicorn fastapi_app:app --workers 1 --port 8011
# hey -n 100 -c 100 http://127.0.0.1:8011/io-task
# hey -n 100 -c 100 http://127.0.0.1:8010/io-task
