"""week3_image_worker_task.py
Dedicated Celery task for image generation.
This task processes image requests independently from text generation,
allowing parallel execution and easier scaling.
"""
from celery_app import celery_app
from image_gen import generate_image
from composite import composite_image
from config import ASSET_DIR
from job_store import JobStore
import os

store = JobStore()


@celery_app.task(name='tasks.image_generation_task', bind=True, max_retries=3)
def image_generation_task(self, job_id: str, prompt: str, copy_text: str):
    """
    Dedicated task for image generation and compositing.
    Called after text is generated. If this fails, retry up to 3 times.
    """
    try:
        store.update(job_id, {'image_status': 'processing'})
        
        # Generate image
        image_path = generate_image(prompt, job_id)
        store.update(job_id, {'image_status': 'generated', 'image': image_path})
        
        # Composite (overlay text on image)
        final_path = os.path.join(ASSET_DIR, f'{job_id}_final.png')
        composite_image(image_path, copy_text, final_path)
        
        # Mark complete
        store.update(job_id, {'image_status': 'completed', 'asset': final_path})
        return {'status': 'completed', 'image': image_path, 'asset': final_path}
        
    except Exception as exc:
        # Retry with exponential backoff
        try:
            store.update(job_id, {'image_status': 'retrying', 'error': str(exc)})
            raise self.retry(exc=exc, countdown=2 ** self.request.retries)
        except self.MaxRetriesExceededError:
            store.update(job_id, {'image_status': 'failed', 'error': f'Max retries exceeded: {str(exc)}'})
            raise
