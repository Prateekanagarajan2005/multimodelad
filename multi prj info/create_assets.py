"""create_assets.py
Simple helper to create the assets directory used by the project.
Run in the workspace root with: python create_assets.py
"""

import os

try:
    # Prefer the project's configured ASSET_DIR if available
    from config import ASSET_DIR
except Exception:
    ASSET_DIR = os.getenv('ASSET_DIR', 'assets')

os.makedirs(ASSET_DIR, exist_ok=True)
print(f"Assets directory ensured at: {os.path.abspath(ASSET_DIR)}")
