# ViralGen AI — Multi-Modal Social Media Generator

Lightweight scaffold for the ViralGen AI project: FastAPI + Celery + Redis + MongoDB integration that turns a short marketing brief into branded copy + generated image + a composited final asset.

Quick start (dev):

1. Create a `.env` with required keys: `OPENAI_API_KEY`, `STABILITY_API_KEY`, `MONGO_URI`, `REDIS_URL`.
2. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

3. Start Redis and MongoDB (docker-compose included):

```bash
docker compose up -d
```

4. Start Celery worker (from workspace root):

```bash
celery -A tasks worker --loglevel=info
```

5. Start the API:

```bash
uvicorn main:app --reload
```

Endpoints:
- `POST /generate` — submit brief + persona + platform, returns `job_id`.
- `GET /jobs/{job_id}` — poll for status and result JSON containing `copy`, `image`, `asset`.

