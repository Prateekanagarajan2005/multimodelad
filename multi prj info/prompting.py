BRAND_PERSONAS = {
	'Professional': 'Tone: professional, concise, authoritative.',
	'Witty': 'Tone: playful, clever, concise.',
	'Urgent': 'Tone: urgent, direct, action-focused.'
}

PLATFORM_TEMPLATES = {
	'instagram': 'Short, punchy copy with hashtags and an emoji. Target: high engagement.',
	'linkedin': 'Professional, informative, longer form; include value proposition.'
}


def enhance_prompt(brief: str, persona: str, platform: str) -> str:
	persona_hint = BRAND_PERSONAS.get(persona, BRAND_PERSONAS['Professional'])
	platform_hint = PLATFORM_TEMPLATES.get(platform, PLATFORM_TEMPLATES['instagram'])

	# Simple deterministic enhancer; replace with LLM-based chain if desired
	enhanced = f"{brief.strip()}. Generate a photorealistic image. {persona_hint} {platform_hint}"
	return enhanced

