Week 3 — Async Queue System & Load Testing

Goal
- Migrate image generation into a dedicated Celery worker to enable parallel text + image processing.
- Develop polling endpoint that monitors job progress through separate substates.
- Load Test: Submit 5 concurrent requests and ensure server remains responsive (no hangs, quick completion).

What I implemented
- `week3_image_worker_task.py` — Dedicated Celery task for image generation with automatic retries (up to 3 attempts, exponential backoff).
- Updated `tasks.py` — Modified main `generate_asset_task` to:
  - Generate text synchronously.
  - Queue image generation as a separate, independent task to the `images` queue.
  - Return immediately (allows fast polling).
- `week3_load_test.py` — Concurrent load test (5 requests in parallel):
  - Submits jobs concurrently, measures submission time.
  - Polls concurrently, measures time-to-completion.
  - Reports responsiveness (pass/fail on hang detection, timeout, success rate).

Architecture
- Text Generation Task (fast) → Image Generation Task (slow, parallel).
- Frontend polls job status and sees intermediate states: `processing` → `text_status: completed` → `image_status: processing` → `status: completed`.
- Separate `images` queue allows dedicated workers to handle image tasks independently.

How it works
1. Client calls `/generate` → main task queues text generation.
2. Text task completes quickly, queues image task to `images` queue.
3. Client polls `/jobs/{job_id}` and sees progress:
   - `text_status: generating` → text in progress.
   - `text_status: completed` → text done, image queued.
   - `image_status: processing` → image generating.
   - `status: completed` → final asset ready.
4. If image gen fails, task retries automatically (up to 3 times).

How to run with Redis (Production)
1. Install and start Redis:
   ```
   redis-cli --version  # check if installed
   redis-server  # start server (listen on 127.0.0.1:6379)
   ```

2. Update config to use Redis:
   In `.env`:
   ```
   USE_FAKEREDIS=false
   REDIS_URL=redis://localhost:6379/0
   ```

3. Restart Celery worker (will auto-connect to Redis):
   ```powershell
   cd 'D:\multi prj info'
   .\.venv\Scripts\python.exe -m celery -A tasks worker --loglevel=info
   ```
   (Worker will now use prefork pool and Redis broker — suitable for production.)

4. Start FastAPI:
   ```powershell
   .\.venv\Scripts\python.exe -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
   ```

How to run the load test
Prerequisites: FastAPI and Celery workers running.

```powershell
cd 'D:\multi prj info'
.\.venv\Scripts\python.exe week3_load_test.py
```

Expected output:
- Phase 1: 5 requests submitted, submit times reported.
- Phase 2: Polling logs, completion status, poll times.
- Final: PASS/FAIL responsiveness check.

Example output:
```
=== WEEK 3 LOAD TEST: 5 Concurrent Image Requests ===

Phase 1: Submitting 5 requests...
[REQ 0] Job submitted: abc12345... (45.3ms)
[REQ 1] Job submitted: def67890... (48.2ms)
...
Phase 1 Results:
- Successfully submitted: 5/5
- Avg submit time: 47.2ms
- Min: 44.1ms, Max: 52.0ms

Phase 2: Polling for completion...
[POLL 0] COMPLETED in 12456.7ms
...
=== RESPONSIVENESS CHECK ===
✓ PASS: Server remained responsive, all jobs completed quickly.
```

Next steps
- Set up Redis locally or in Docker for robust testing.
- Monitor Celery task execution with `celery -A tasks events` (real-time task monitor).
- Add horizontal scaling: run multiple Celery workers with `concurrency: N`.
- Add metrics/logs: track per-image generation time, retry rates.

Key improvements in Week 3
- Text generation does not block image generation.
- Dedicated image queue allows independent scaling.
- Automatic retries reduce transient failures.
- Polling endpoint shows granular progress (text_status, image_status).
