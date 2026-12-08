"""Settings. Override any of these with environment variables."""
import os
import secrets
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"


ADMIN_SLUG = os.environ.get("ADMIN_SLUG") or "admin"


ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "")


def _secret_key():
    """Signs the login/session cookie. Created once and remembered in data/."""
    env = os.environ.get("SECRET_KEY")
    if env:
        return env
    path = DATA_DIR / "secret_key.txt"
    if path.exists():
        return path.read_text().strip()
    DATA_DIR.mkdir(exist_ok=True)
    key = secrets.token_hex(32)
    path.write_text(key)
    return key


SECRET_KEY = _secret_key()
