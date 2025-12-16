import asyncio

from fastapi import FastAPI
from fastapi.responses import JSONResponse
import time
import logging
import threading
import async_timeout
import aiomonitor
import os

DELAY = 30  # seconds
SHORT_DELAY = 10  # seconds

# Configure logging
logging.basicConfig(level=logging.INFO)

app = FastAPI()

loop = asyncio.get_running_loop()
loop.set_debug(True)

@app.get("/")
def hello():
    pid = os.getpid()
    thread_id = threading.get_ident()
    time.sleep(5)
    return JSONResponse({"message": "Hello World", "pid": pid, "thread_id": thread_id})


@app.get("/fast")
async def async_fast():
    pid = os.getpid()
    thread_id = threading.get_ident()  # Get the current thread ID
    return JSONResponse({"message": "async with no delay","pid": pid, "thread_id": thread_id, "func_type":"async", "sleep_type": "NONE", "sleep_duration": "NA"})

@app.get("/slow")
async def async_slow():
    pid = os.getpid()
    thread_id = threading.get_ident()  # Get the current thread ID
    await asyncio.sleep(SHORT_DELAY)
    return JSONResponse({"message": f"async with a short asyncio.sleep {SHORT_DELAY}","pid":pid, "thread_id": thread_id, "func_type":"async", "sleep_type": "async.sleep", "sleep_duration": SHORT_DELAY})

@app.get("/nonblock")
async def async_with_nonblocking_sleep():
    pid = os.getpid()
    thread_id = threading.get_ident()  # Get the current thread ID

    await asyncio.sleep(DELAY)

    return JSONResponse({"message": f"async with asyncio.sleep {DELAY}","pid": pid, "thread_id": thread_id, "func_type":"async", "sleep_type": "async.sleep", "sleep_duration": DELAY})

@app.get("/block")
async def async_with_blocking_sleep():
    pid = os.getpid()
    thread_id = threading.get_ident()  # Get the current thread ID
    time.sleep(DELAY)
    return JSONResponse({"message": f"async with time.sleep {DELAY}","pid": pid, "thread_id": thread_id, "func_type":"async", "sleep_type": "time.sleep", "sleep_duration": DELAY})

@app.get("/async_timeout")
async def async_timeout_test():
    pid = os.getpid()
    thread_id = threading.get_ident()  # Get the current thread ID
    try:
        async with async_timeout.timeout(2):  # ✅ Fails if blocking
            # ⛔ Simulating a blocking call
            # time.sleep(5)
            await asyncio.sleep(5)
    except asyncio.TimeoutError:
        print("⚠️ Timeout!")
        return JSONResponse({"message": "timeout at 2 with sleep of 5","pid":pid, "thread_id": thread_id})

    return JSONResponse({"message": "notimeout","pid": pid, "thread_id": thread_id, "func_type":"async", "sleep_type": "async.sleep", "sleep_duration": 5})

@app.get("/sync")
def sync_handler():
    pid = os.getpid()
    thread_id = threading.get_ident()  # Get the current thread ID
    # Simulate a race condition by incrementing a shared counter
    logging.info(f"[Thread {thread_id}]")
    time.sleep(SHORT_DELAY)  # Simulate some work (blocking operation)
    logging.info(f"[Thread {thread_id}]")
    return JSONResponse({"message": f"sync with time.sleep {SHORT_DELAY}","pid": pid, "thread_id": thread_id, "func_type": "sync", "sleep_type": "time.sleep", "sleep_duration": SHORT_DELAY})



@app.on_event("startup")
async def start_monitor():
    loop = asyncio.get_running_loop()
    aiomonitor.start_monitor(loop)

