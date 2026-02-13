import base64
import os
import requests
from config import STABILITY_API_KEY, ASSET_DIR


def generate_image(prompt: str, job_id: str) -> str:
	"""
	Example Stability REST call. Adjust to your Stability endpoint/SDK.
	Returns local image path.
	"""
	# If no Stability key is configured, create a simple placeholder image locally
	if not STABILITY_API_KEY:
		from PIL import Image, ImageDraw, ImageFont
		path = os.path.join(ASSET_DIR, f'{job_id}_image.png')
		img = Image.new('RGB', (1024, 1024), color=(30, 144, 255))
		draw = ImageDraw.Draw(img)
		try:
			font = ImageFont.truetype('arial.ttf', 40)
		except Exception:
			font = ImageFont.load_default()
		draw.text((20, 20), 'Placeholder image\n' + prompt[:200], fill=(255, 255, 255), font=font)
		img.save(path)
		return path

	url = 'https://api.stability.ai/v1/generation/stable-diffusion-v1-5/text-to-image'
	headers = {'Authorization': f'Bearer {STABILITY_API_KEY}', 'Content-Type': 'application/json'}
	payload = {'text_prompts': [{'text': prompt}], 'cfg_scale': 7, 'height': 512, 'width': 512, 'samples': 1}

	r = requests.post(url, json=payload, headers=headers, timeout=120)
	r.raise_for_status()
	data = r.json()

	img_b64 = None
	if 'artifacts' in data and data['artifacts']:
		img_b64 = data['artifacts'][0].get('base64') or data['artifacts'][0].get('b64_json')

	if not img_b64:
		raise RuntimeError('no image returned from stability')

	img_bytes = base64.b64decode(img_b64)
	path = os.path.join(ASSET_DIR, f'{job_id}_image.png')
	with open(path, 'wb') as f:
		f.write(img_bytes)
	return path

