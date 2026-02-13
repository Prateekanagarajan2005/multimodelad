"""Prompt Enhancer Agent
Provides deterministic enhancement of a base brief into a stable image prompt.
If `OPENAI_API_KEY` is present, it can optionally use the OpenAI chat API to refine prompts.
"""
from typing import Optional
from config import OPENAI_API_KEY

try:
    from openai import OpenAI
except Exception:
    OpenAI = None


class PromptEnhancer:
    def __init__(self, style: str = 'photorealistic', consistency_hint: str = 'high detail, consistent lighting'):
        self.style = style
        self.consistency_hint = consistency_hint
        if OPENAI_API_KEY and OpenAI is not None:
            self.client = OpenAI(api_key=OPENAI_API_KEY)
        else:
            self.client = None

    def enhance(self, brief: str, persona: Optional[str] = None, platform: Optional[str] = None) -> str:
        """Return an enhanced prompt string suitable for image generation.
        If OpenAI client is available, attempt to refine the prompt via a chat completion.
        Otherwise use a deterministic template that adds consistent style hints.
        """
        base = brief.strip()
        template = f"{base}. {self.consistency_hint}. Style: {self.style}. Camera: 50mm, soft cinematic lighting, ultra-detailed."

        if persona:
            template += f" Persona hint: {persona}."
        if platform:
            template += f" Intended for: {platform}."

        # If OpenAI is available, ask it to rewrite/expand while keeping instructions for consistency
        if self.client:
            try:
                system = "You are a prompt engineering assistant for image generation. Expand and refine the user's brief into a concise, detailed prompt. Maintain consistent visual style across multiple generations."
                user = f"Refine this prompt for a {self.style} image: {template}"
                resp = self.client.chat.completions.create(
                    model='gpt-3.5-turbo',
                    messages=[
                        {'role': 'system', 'content': system},
                        {'role': 'user', 'content': user}
                    ],
                    max_tokens=200
                )
                text = resp.choices[0].message.content.strip()
                return text
            except Exception:
                # fallback to deterministic template
                return template
        else:
            return template
