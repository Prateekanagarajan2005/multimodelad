"""week2_image_test.py
Generates N images from the same basic prompt using the PromptEnhancer
and `image_gen.generate_image`, saving results under `assets/week2_test/`.
Usage:
    python week2_image_test.py
"""
import os
import uuid
from week2_prompt_enhancer import PromptEnhancer
from image_gen import generate_image
from config import ASSET_DIR

OUT_DIR = os.path.join(ASSET_DIR, 'week2_test')
os.makedirs(OUT_DIR, exist_ok=True)


def run_test(base_brief: str, runs: int = 10):
    enhancer = PromptEnhancer(style='photorealistic', consistency_hint='high detail, consistent lighting, realistic materials')
    prompt = enhancer.enhance(base_brief)
    print(f"Enhanced prompt:\n{prompt}\n")

    results = []
    for i in range(runs):
        job_id = str(uuid.uuid4())
        out_name = f"{job_id}_image.png"
        out_path = os.path.join(OUT_DIR, out_name)
        print(f"Generating ({i+1}/{runs}) -> {out_path}")
        try:
            img_path = generate_image(prompt, job_id)
            # move/copy to OUT_DIR if generate_image saved elsewhere
            if os.path.abspath(img_path) != os.path.abspath(out_path):
                try:
                    from shutil import copyfile
                    copyfile(img_path, out_path)
                except Exception:
                    # fallback: just use the produced path
                    out_path = img_path
            results.append(out_path)
        except Exception as e:
            print(f"Error generating image {i+1}: {e}")
            results.append(None)

    # Report
    success = [p for p in results if p]
    print(f"\nGenerated {len(success)}/{runs} images.\nFiles:")
    for p in results:
        print(p)


if __name__ == '__main__':
    base = "A modern eco-friendly water bottle on a wooden table, natural light"
    run_test(base, runs=10)
