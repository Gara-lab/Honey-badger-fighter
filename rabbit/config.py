import os

GECKO_BASE = os.environ.get("RABBIT_GECKO_BASE", "https://api.geckoterminal.com/api/v2")
DEX_BASE = os.environ.get("RABBIT_DEX_BASE", "https://api.dexscreener.com/latest/dex")
RUG_BASE = os.environ.get("RABBIT_RUG_BASE", "https://api.rugcheck.xyz/v1")
LOG_PATH = os.environ.get("RABBIT_LOG_PATH", "trade_log.csv")
RETRY_SLEEP_S = float(os.environ.get("RABBIT_RETRY_SLEEP_S", "2"))

NETWORK = "solana"
GECKO_PAGES = 3
HTTP_TIMEOUT_S = 20
HTTP_RETRIES = 3

AGE_MIN_H = 6
AGE_MAX_H = 48
MC_MIN_USD = 45000
MC_MAX_USD = 150000
MAX_TOP_HOLDER_PCT = 3.0
REQUIRED_SOCIALS = ("twitter", "telegram")

CONSOLIDATION_HOURS = 4
CONSOLIDATION_MAX_RANGE_PCT = 15.0
ATH_CANDLE_LIMIT = 100

TARGET_MULT = 2.15
STOP_PCT = 30
TRACK_WINDOW_H = 24
TRACK_CANDLE_MINUTES = 5

OUTCOME_PENDING = "PENDING"
OUTCOME_HIT = f"HIT_{TARGET_MULT}X_TARGET"
OUTCOME_STOP = f"STOPPED_-{STOP_PCT}%"
OUTCOME_OPEN = "OPEN"

GMGN_URL = "https://gmgn.ai/sol/token/{contract}"
X_SEARCH_URL = "https://x.com/search?q={contract}&f=live"
DEX_URL = "https://dexscreener.com/solana/{pool}"
