from fastapi import FastAPI
import time
import asyncio
import threading

app = FastAPI()

# Shared global state (counter)
COUNTER = 0
COUNTER_LOCK = threading.Lock()  # For thread safety in sync updates


@app.get("/sync-update")
def sync_update():
    """
    🔹 Simulates a **blocking sync update** to a shared global state.
    🚨 This can cause race conditions under high concurrency.
    """
    global COUNTER
    current_thread = threading.get_ident()

    # Simulating slow computation (Blocking)
    time.sleep(1)

    # No thread-safety
    COUNTER += 1
    return {"method": "sync", "counter": COUNTER, "thread_id": current_thread}


@app.get("/sync-safe-update")
def sync_safe_update():
    """
    🔹 Updates a shared global state using a **thread-safe lock**.
    ✅ Prevents race conditions in multi-threaded environments.
    """
    global COUNTER
    current_thread = threading.get_ident()

    with COUNTER_LOCK:  # Ensures atomic updates
        time.sleep(1)  # Simulate work
        COUNTER += 1

    return {"method": "sync_safe", "counter": COUNTER, "thread_id": current_thread}


@app.get("/async-update")
async def async_update():
    """
    🔹 Simulates an **async update** to a shared global state.
    🚨 This is **NOT thread-safe** when running with multiple workers.
    """
    global COUNTER
    current_thread = threading.get_ident()

    # Simulate async work
    await asyncio.sleep(1)

    # No protection against concurrent writes
    COUNTER += 1
    return {"method": "async", "counter": COUNTER, "thread_id": current_thread}


@app.get("/async-safe-update")
async def async_safe_update():
    """
    🔹 Uses an **async lock** to ensure thread-safe updates.
    ✅ Prevents race conditions in multi-threaded async environments.
    """
    global COUNTER
    current_thread = threading.get_ident()

    async with asyncio.Lock():  # Async lock prevents race conditions
        await asyncio.sleep(1)  # Simulate async work
        COUNTER += 1

    return {"method": "async_safe", "counter": COUNTER, "thread_id": current_thread}
