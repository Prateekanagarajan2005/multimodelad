from celery import Celery
from config import REDIS_URL, USE_FAKEREDIS

if USE_FAKEREDIS:
	# Use memory broker for development
	celery_app = Celery('viralgen')
	celery_app.conf.broker_url = 'memory://'
	celery_app.conf.result_backend = 'cache+memory://'
else:
	celery_app = Celery('viralgen', broker=REDIS_URL, backend=REDIS_URL)

celery_app.conf.task_routes = {'tasks.generate_asset_task': {'queue': 'images'}}
celery_app.conf.task_always_eager = USE_FAKEREDIS  # Execute tasks synchronously in development

