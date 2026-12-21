import os
from dotenv import load_dotenv

# Absolute rule: Always load .env with override=True
load_dotenv(override=True)

class ConfigError(Exception):
    """Raised when configuration is missing or invalid."""
    pass

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_ID = os.getenv("MODEL_ID", "gemini-2.0-flash-exp")

if not GEMINI_API_KEY:
    raise ConfigError("GEMINI_API_KEY is missing in .env file. Please add it to proceed.")

if not MODEL_ID:
    raise ConfigError("MODEL_ID is missing in .env file.")

# Agent Constants
MAX_TOOL_CALLS = 2
MAX_INPUT_CHARS = 500
TIMEOUT_MS = 10000  # 10 seconds for overall request
TOOL_TIMEOUT_S = 3.0  # 3 seconds per tool call

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUTPUTS_DIR = os.path.join(BASE_DIR, "outputs")
CACHE_DIR = os.path.join(OUTPUTS_DIR, "cache")
AUDIT_LOG_PATH = os.path.join(OUTPUTS_DIR, "audit_log.jsonl")
TICKETS_PATH = os.path.join(DATA_DIR, "tickets_saved.json")

# Ensure directories exist
os.makedirs(CACHE_DIR, exist_ok=True)

# Prompt Version
PROMPT_VERSION = "1.0.0"
