from django.shortcuts import render

# Create your views here.
from django.http import JsonResponse
import asyncio

async def io_task(request):
    await asyncio.sleep(1)
    return JsonResponse({"msg": "done"})