from PIL import Image, ImageDraw, ImageFont


def composite_image(image_path: str, copy_text: str, out_path: str):
	im = Image.open(image_path).convert('RGBA')
	w, h = im.size

	overlay = Image.new('RGBA', im.size, (255,255,255,0))
	draw = ImageDraw.Draw(overlay)

	try:
		font = ImageFont.truetype('arial.ttf', size=int(h*0.05))
	except Exception:
		font = ImageFont.load_default()

	margin = 10
	lines = copy_text
	
	# Use textbbox instead of deprecated textsize
	bbox = draw.textbbox((0, 0), lines, font=font)
	text_w = bbox[2] - bbox[0]
	text_h = bbox[3] - bbox[1]
	
	y = h - text_h - margin
	draw.rectangle([0, y - margin, w, h], fill=(0,0,0,120))
	draw.text((margin, y), lines, fill=(255,255,255,255), font=font)

	composite = Image.alpha_composite(im, overlay)
	composite.convert('RGB').save(out_path, 'PNG')

