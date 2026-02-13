Week 2 — Image Generation Pipeline Progress

Goal
- Integrate Stability AI / DALL·E 3 image generation and build a Prompt Enhancer agent.
- Testing focus: Consistency Test — generate 10 images from the same base prompt and ensure consistent, high-quality visuals.

What I implemented
- `week2_prompt_enhancer.py` — Prompt Enhancer agent (deterministic template + optional OpenAI-refinement).
- `week2_image_test.py` — Test harness that uses the enhancer and `image_gen.generate_image` to create 10 images and save them to `assets/week2_test/`.

How it works
1. `PromptEnhancer.enhance(brief)` produces a stable, detailed image prompt. If `OPENAI_API_KEY` is set and OpenAI is available, it will attempt a refinement call; otherwise it uses a deterministic template that includes style/lighting/camera hints to encourage consistency.
2. `week2_image_test.py` runs N iterations (default 10): it calls the enhancer, then `image_gen.generate_image(prompt, job_id)` for each run and saves images into `assets/week2_test/`.
3. `image_gen.generate_image` already supports two modes:
   - If `STABILITY_API_KEY` is set, it will call the Stability API (or configured image provider) and save the returned image.
   - If no key is present, it creates a deterministic placeholder image so tests can still run.

How to run the consistency test (PowerShell)

1. Ensure virtualenv is active and you are in the project root:
   cd 'D:\multi prj info'
   .\.venv\Scripts\Activate.ps1

2. Run the test script:
   .\.venv\Scripts\python.exe week2_image_test.py

3. After completion, check generated files:
   Get-ChildItem -Path 'D:\multi prj info\assets\week2_test' -File | Select-Object Name, LastWriteTime

Notes and requirements
- To use real image APIs, set `STABILITY_API_KEY` (and optionally `OPENAI_API_KEY`) in your `.env`.
- The test will run with placeholder images if `STABILITY_API_KEY` is missing — this verifies the end-to-end pipeline.

Next steps
- Run the `week2_image_test.py` locally and inspect `assets/week2_test/` for visual consistency.
- Add an automated analysis script (perceptual hashing or SSIM) to quantify consistency across runs.
- Integrate DALL·E 3 if preferred (add adapter in `image_gen.py`).
- Add logging and retries for production image calls.

If you want, I can run the 10-image test now and report the results, or add a basic SSIM/hash analysis script to the repo.