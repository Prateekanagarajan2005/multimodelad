from openai import OpenAI
from config import OPENAI_API_KEY


def generate_copy(prompt: str, persona: str, platform: str) -> str:
	# If no API key, return a placeholder
	if not OPENAI_API_KEY:
		# Fallback: generate simple template-based copy
		return f"Check out this amazing {platform} post! {prompt} #generated"

	try:
		client = OpenAI(api_key=OPENAI_API_KEY)
		system = f"You are a marketing copywriter. Adopt the persona: {persona}."
		user = f"Write platform-specific copy for {platform}: {prompt}"
		resp = client.chat.completions.create(
			model='gpt-3.5-turbo',
			messages=[
				{'role': 'system', 'content': system},
				{'role': 'user', 'content': user}
			],
			max_tokens=200
		)
		text = resp.choices[0].message.content.strip()
		return text
	except Exception as e:
		# Fallback on API error (including invalid API key)
		return f"Check out this amazing {platform} post! {prompt} #generated"

