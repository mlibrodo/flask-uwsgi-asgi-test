1. source .venv/bin/activate
2. run the webserver
uvicorn fast_api_async:app --workers 1   --loop uvloop --host 0.0.0.0 --port 8000 
#gunicorn fast_api_sync:app --workers 1  -k uvicorn.workers.UvicornWorker  --bind 0.0.0.0:8000
#uwsgi --ini uwsgi.ini
2. use test_load.py to demo results







we are trying to move to a true async environment but we are not

A true async environment means that:

The entire execution context (e.g., a FastAPI app, an ASGI server, an asyncio event loop) is designed to natively handle async functions.
Async functions (async def) can await other async functions, preventing blocking behavior.
The event loop is actively managing tasks without blocking the main thread.

use test_load.py to demo results

