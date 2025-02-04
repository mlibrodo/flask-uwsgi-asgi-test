gunicorn fast_api_sync:app --workers 1  -k uvicorn.workers.UvicornWorker  --bind 0.0.0.0:8000
uvicorn fast_api_async:app --workers 1   --loop uvloop --host 0.0.0.0 --port 8000

uwsgi --ini uwsgi.ini

source .venv/bin/activate