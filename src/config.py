
from pathlib import Path

# Base settings
HOST = "127.0.0.1"
PORT = 5000
DEBUG = False

# Logging
BASE_DIR = Path(__file__).resolve().parents[1]
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_DIR / "app.log"

# Rate limiting (very simple in-memory approach)
RATE_LIMIT_REQUESTS = 60  # requests
RATE_LIMIT_WINDOW_SEC = 60  # per this many seconds
