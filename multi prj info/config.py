import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
STABILITY_API_KEY = os.getenv('STABILITY_API_KEY')
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017')

# Use fakeredis for development if real Redis is not available
USE_FAKEREDIS = os.getenv('USE_FAKEREDIS', 'true').lower() == 'true'
if USE_FAKEREDIS:
	REDIS_URL = 'memory://0'
else:
	REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
ASSET_DIR = os.getenv('ASSET_DIR', 'assets')

import os as _os
_os.makedirs(ASSET_DIR, exist_ok=True)
 