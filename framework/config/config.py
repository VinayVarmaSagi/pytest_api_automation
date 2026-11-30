import os
from pathlib import Path
from dotenv import dotenv_values


ENV = os.environ.get("ENV", "dev")
BASE_DIR = Path(__file__).resolve().parent.parent

base_values = dotenv_values(BASE_DIR / ".env")
env_values = dotenv_values(BASE_DIR / f".env.{ENV}")

merged = {**base_values, **env_values}

for key, value in merged.items():
    os.environ.setdefault(key, value)

BASE_URL = os.environ.get("BASE_URL", "https://gorest.co.in/")
TOKEN = os.environ.get("TOKEN")
if not TOKEN: raise RuntimeError("TOKEN not set")
TOKEN_TTL_SECONDS = int(os.environ.get("TOKEN_TTL_SECONDS", 120))
EXISTING_USER = int(os.environ.get("EXISTING_USER", 8615349))
MAX_RESPONSE_TIMEOUT = int(os.environ.get("MAX_RESPONSE_TIMEOUT", 2000))