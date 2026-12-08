# VIKASIT AI Configuration
# Note: Never commit your real API key. Put GEMINI_API_KEY in the .env file.
import os
from pathlib import Path

ASSISTANT_NAME = "vikasit"


def _load_env_file():
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))


_load_env_file()
LLM_KEY = os.getenv("GEMINI_API_KEY", "")
