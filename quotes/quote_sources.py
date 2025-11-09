import random
from typing import Tuple, Optional
from config import API_NINJAS_KEY, FAVQS_KEY, FALLBACK_QUOTES
from utils.helpers import safe_request_json

def get_quote() -> Tuple[str, str]:
    """Fetches a motivational quote from API Ninjas, FavQs, or local fallback."""
    quote, author = try_api_ninjas()
    if quote:
        return quote, author

    quote, author = try_favqs()
    if quote:
        return quote, author

    print("ℹ️ Using local fallback quote.")
    return random.choice(FALLBACK_QUOTES)

def try_api_ninjas() -> Tuple[Optional[str], Optional[str]]:
    if not API_NINJAS_KEY:
        return None, None

    print("→ Trying API Ninjas for quote...")
    data = safe_request_json(
        "https://api.api-ninjas.com/v1/quotes",
        headers={"X-Api-Key": API_NINJAS_KEY}
    )

    if not data:
        return None, None

    if isinstance(data, list) and data:
        item = data[0]
    elif isinstance(data, dict):
        item = data
    else:
        return None, None

    quote = item.get("quote") or item.get("quote_text") or item.get("content")
    author = item.get("author") or item.get("name") or "Unknown"

    return quote.strip() if quote else None, author.strip() if author else "Unknown"

def try_favqs() -> Tuple[Optional[str], Optional[str]]:
    if not FAVQS_KEY:
        return None, None

    print("→ Trying FavQs (QOTD) for quote...")
    data = safe_request_json(
        "https://favqs.com/api/qotd",
        headers={"Authorization": f'Token token="{FAVQS_KEY}"', "Content-Type": "application/json"}
    )

    if not data:
        return None, None

    qotd = data.get("quote")
    if qotd:
        quote = qotd.get("body") or qotd.get("quote")
        author = qotd.get("author") or "Unknown"
    else:
        quote = data.get("body") or data.get("quote")
        author = data.get("author") or "Unknown"

    return quote.strip() if quote else None, author.strip() if author else "Unknown"
