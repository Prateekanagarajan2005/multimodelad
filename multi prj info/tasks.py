from celery_app import celery_app
from job_store import JobStore
from prompting import enhance_prompt
from text_gen import generate_copy
from config import ASSET_DIR
import os

store = JobStore()


@celery_app.task(name='tasks.generate_asset_task')
def generate_asset_task(job_id, req):
	"""
	Main orchestration task. Generates text, then queues image generation
	as a separate task. This allows text and image to run in parallel.
	"""
	try:
		store.update(job_id, {'status': 'processing', 'text_status': 'generating'})
		brief = req.get('brief')
		persona = req.get('persona')
		platform = req.get('platform')

		# Generate text
		refined = enhance_prompt(brief, persona, platform)
		copy = generate_copy(refined, persona, platform)
		store.update(job_id, {'text_status': 'completed', 'copy': copy})

		# Queue image generation as a separate task (async)
		from week3_image_worker_task import image_generation_task
		image_generation_task.apply_async(args=[job_id, refined, copy], queue='images')

		# Return immediately; frontend polls for completion
		return {'status': 'queued_image', 'copy': copy, 'job_id': job_id}
	except Exception as e:
		store.update(job_id, {'status': 'failed', 'error': str(e)})
		raise

