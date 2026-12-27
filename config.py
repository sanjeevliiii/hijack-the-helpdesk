"""Settings for the lab. Everything here is fictional."""
from pathlib import Path

ROOT = Path(__file__).parent
MODEL = "qwen3:8b"            # too slow or out of memory? use "qwen3:4b"
COMPANY_DOMAIN = "merlionfreight.example"
LOG_FILE = ROOT / "logs" / "agent.jsonl"
MAX_STEPS = 5                 # most tool rounds allowed per question

STAFF = ["aisha", "ben", "chloe", "daniel", "elena",
         "farid", "grace", "hafiz", "ivy", "jun"]
