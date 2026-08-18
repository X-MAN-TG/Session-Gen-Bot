"""Environment configuration. No database, no persistence — everything here
is either an env var or a fixed constant."""
import os

from dotenv import load_dotenv

load_dotenv()


def _require(name: str) -> str:
    val = os.environ.get(name)
    if not val:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return val


BOT_TOKEN = _require("BOT_TOKEN")

# Default MTProto credentials, used unless a user opts to supply their own.
API_ID = int(_require("API_ID"))
API_HASH = _require("API_HASH")

ADMIN_IDS = [
    int(x) for x in os.environ.get("ADMIN_IDS", "").replace(",", " ").split() if x.isdigit()
]

# Total time a user has to complete one full generation flow.
FLOW_TIMEOUT_SECONDS = int(os.environ.get("FLOW_TIMEOUT_SECONDS", "300"))

# Telegram message-effect IDs (Bot API 7.2+, private chats only).
EFFECT_WELCOME = "5104841245755180586"  # 🔥
EFFECT_SUCCESS = "5046509860389126442"  # 🎉
EFFECT_NOTICE = "5159385139981059251"   # ❤
