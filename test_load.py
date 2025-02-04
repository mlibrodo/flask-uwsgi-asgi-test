import asyncio
import aiohttp
import time
import logging
from tabulate import tabulate
from colorama import Fore, Style

# API base URL
BASE_URL = "http://127.0.0.1:8000"

# Number of concurrent requests per test
CONCURRENT_REQUESTS = 2

# Logging setup
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")


async def fetch(session, url):
    """Send a request and measure response time."""
    start_time = time.time()
    try:
        async with session.get(url) as response:
            data = await response.json()
            return {
                "endpoint": url,
                "status": response.status,
                "response_time": round(time.time() - start_time, 3),
                "thread_id": data.get("thread_id", "N/A"),
                "message": data.get("message", "N/A"),
                "func_type": data.get("func_type", "N/A"),
                "sleep_type": data.get("sleep_type", "N/A"),
                "sleep_duration": data.get("sleep_duration", "N/A"),
            }
    except Exception as e:
        return {
            "endpoint": url,
            "status": "ERROR",
            "response_time": round(time.time() - start_time, 3),
            "error": str(e),
            "func_type": "N/A",
            "sleep_type": "N/A",
            "sleep_duration": "N/A",
        }


async def test_concurrent_requests(endpoint, concurrent_requests, highlight_columns=[]):
    """Run multiple requests to the same endpoint in parallel and log results."""
    url = BASE_URL + endpoint
    async with aiohttp.ClientSession() as session:
        tasks = [fetch(session, url) for _ in range(concurrent_requests)]
        responses = await asyncio.gather(*tasks)

    logging.info(f"\n🚀 Results for {endpoint} ({concurrent_requests} concurrent requests):")

    # Format the table with highlights
    table_data = []
    for res in responses:
        row = [
            f"{Fore.GREEN}{res['status']}{Style.RESET_ALL}" if "status" in highlight_columns else res["status"],
            f"{Fore.YELLOW}{res['response_time']}s{Style.RESET_ALL}" if "response_time" in highlight_columns else res["response_time"],
            f"{Fore.CYAN}{res['thread_id']}{Style.RESET_ALL}" if "thread_id" in highlight_columns else res["thread_id"],
            f"{Fore.MAGENTA}{res['func_type']}{Style.RESET_ALL}" if "func_type" in highlight_columns else res["func_type"],
            f"{Fore.BLUE}{res['sleep_type']}{Style.RESET_ALL}" if "sleep_type" in highlight_columns else res["sleep_type"],
            f"{Fore.RED}{res['sleep_duration']}{Style.RESET_ALL}" if "sleep_duration" in highlight_columns else res["sleep_duration"],
            res.get("message", "N/A"),
        ]
        table_data.append(row)

    print(tabulate(table_data, headers=["Status", "Time", "Thread ID", "Func Type", "Sleep Type", "Duration", "Message"], tablefmt="grid"))
    return responses


async def scenario_1_threading_behavior():
    print("\n🔬 **Scenario 1: Threading Behavior Test**")
    print("📌 Tests: Whether async and sync requests run in the same thread.")
    print("✅ Expected: Async routes should reuse the same thread; sync routes should use different threads.\n")

    return await asyncio.gather(
        test_concurrent_requests("/fast", 5, highlight_columns=["thread_id", "func_type"]),
        test_concurrent_requests("/sync", 5, highlight_columns=["thread_id", "func_type"])
    )


async def scenario_2_blocking_effect():
    print("\n🔬 **Scenario 2: Blocking Sleep (`/block`) Test**")
    print("📌 Tests: Whether `time.sleep()` inside an async function blocks the event loop.")
    print("✅ Expected: If `/fast` is delayed, the event loop is blocked (bad).\n")

    task1 = asyncio.create_task(test_concurrent_requests("/block", 1, highlight_columns=["response_time", "sleep_type"]))
    await asyncio.sleep(1)  # Let blocking request start
    task2 = asyncio.create_task(test_concurrent_requests("/fast", 5, highlight_columns=["response_time"]))
    return await asyncio.gather(task1, task2)


async def scenario_3_nonblocking_sleep():
    print("\n🔬 **Scenario 3: Non-Blocking Sleep (`/nonblock`) Test**")
    print("📌 Tests: Whether `await asyncio.sleep()` allows other requests to proceed.")
    print("✅ Expected: `/fast` should not be delayed, meaning non-blocking sleep works correctly.\n")

    task1 = asyncio.create_task(test_concurrent_requests("/nonblock", 1, highlight_columns=["sleep_type", "response_time"]))
    await asyncio.sleep(1)  # Let non-blocking request start
    task2 = asyncio.create_task(test_concurrent_requests("/fast", 5, highlight_columns=["response_time"]))
    return await asyncio.gather(task1, task2)


async def scenario_4_sync_vs_async():
    print("\n🔬 **Scenario 4: Sync vs. Async Performance (`/sync` vs `/fast`)**")
    print("📌 Tests: Whether a blocking sync route affects async requests.")
    print("✅ Expected: If `/fast` is slowed down, it means the thread pool is overloaded.\n")

    task1 = asyncio.create_task(test_concurrent_requests("/sync", 5, highlight_columns=["func_type", "response_time"]))
    await asyncio.sleep(1)  # Let sync request start
    task2 = asyncio.create_task(test_concurrent_requests("/fast", 5, highlight_columns=["response_time"]))
    return await asyncio.gather(task1, task2)


async def scenario_5_async_timeout():
    print("\n🔬 **Scenario 5: Async Timeout (`/async_timeout`) Test**")
    print("📌 Tests: Whether `async_timeout.timeout(2)` correctly cancels execution after 2 seconds.")
    print("✅ Expected: Request should return after 2s, not 5s.\n")

    return await test_concurrent_requests("/async_timeout", 5, highlight_columns=["response_time", "sleep_type"])


async def scenario_6_load_test():
    print("\n🔬 **Scenario 6: High-Concurrency Load Test**")
    print("📌 Tests: How FastAPI performs under many concurrent requests.")
    print("✅ Expected: Async routes should handle load well, while sync routes may slow down.\n")

    return await asyncio.gather(
        test_concurrent_requests("/fast", 20),
        test_concurrent_requests("/slow", 20),
        test_concurrent_requests("/block", 5, highlight_columns=["sleep_type", "response_time"]),
        test_concurrent_requests("/nonblock", 5, highlight_columns=["sleep_type", "response_time"]),
        test_concurrent_requests("/sync", 5, highlight_columns=["sleep_type", "response_time"])
    )


async def scenario_7_block_vs_sync():
    print("\n🔬 **Scenario 7: Blocking Sleep in Async vs Sync (`/block` vs `/sync`)**")
    print("📌 Tests: Whether blocking calls inside async functions (`/block`) behave differently from sync functions (`/sync`).")
    print("✅ Expected: `/block` (async with `time.sleep()`) may delay all async tasks; `/sync` (sync with `time.sleep()`) should only block its thread.\n")

    task1 = asyncio.create_task(test_concurrent_requests("/block", CONCURRENT_REQUESTS, highlight_columns=["sleep_type", "response_time"]))
    await asyncio.sleep(1)  # Let blocking request start
    task2 = asyncio.create_task(test_concurrent_requests("/sync", CONCURRENT_REQUESTS, highlight_columns=["sleep_type", "response_time"]))
    return await asyncio.gather(task1, task2)


async def run_tests():
    """Run all test scenarios sequentially."""
    print("\n🔥 Running all test scenarios...\n")
    await scenario_1_threading_behavior()
    await scenario_2_blocking_effect()
    await scenario_3_nonblocking_sleep()
    await scenario_4_sync_vs_async()
    await scenario_5_async_timeout()
    await scenario_6_load_test()
    await scenario_7_block_vs_sync()
    print("\n✅ All tests completed!")


# Run the tests
asyncio.run(run_tests())
