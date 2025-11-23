import random
import time
import sys
from typing import Tuple, Optional, Dict, List
from dataclasses import dataclass
from config import API_NINJAS_KEY, FAVQS_KEY, FALLBACK_QUOTES, QUOTE_CATEGORIES
from .categorized_quotes import CATEGORIZED_FALLBACK_QUOTES, AVAILABLE_CATEGORY_SLUGS
from utils.helpers import safe_request_json, backoff_sleep

# Ensure UTF-8 output on Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

@dataclass
class Quote:
    text: str
    author: str
    source: str  # Track which API provided the quote
    category: str = "motivational"

class QuoteManager:
    def __init__(self):
        self.sources = [
            (self.try_zenquotes_trending, 4),  # Trending quotes (highest priority)
            (self.try_quotable_random, 3),     # Quotable API (random quotes)
            (self.try_api_ninjas, 3),          # API Ninjas
            (self.try_favqs, 2),               # FavQs
            (self.get_fallback_quote, 1)       # Local fallback
        ]
        self.request_delay = 1  # seconds between API calls

    def get_quote(self, category: Optional[str] = None) -> Quote:
        """Fetches a motivational quote with fallback support, prioritizing trending quotes."""
        print("[QUOTE] Fetching trending/inspirational quote...")
        category_slug = None
        if category:
            # Normalize category strings to lower-case slugs
            category_slug = str(category).strip().lower().replace(" ", "_")
            if category_slug not in self.get_available_categories():
                # If unknown category, fall back to None but keep the original
                print(f"[INFO] Requested category '{category}' not recognized. Using general quotes.")
                category_slug = None
        # Try sources in priority order
        for source_func, priority in sorted(self.sources, key=lambda x: x[1], reverse=True):
            result = source_func(category_slug)
            if result and result.text and result.author:
                print(f"[OK] Quote found from {result.source}")
                return result
            time.sleep(self.request_delay)  # Be nice to APIs
        
        # Ultimate fallback
        return self.get_fallback_quote(category)

    def try_zenquotes_trending(self, category: Optional[str] = None) -> Optional[Quote]:
        """Fetch trending/popular quote from ZenQuotes API (no key required)."""
        print("→ Trying ZenQuotes (trending quotes)...")
        
        try:
            # ZenQuotes random endpoint returns popular quotes
            data = safe_request_json("https://zenquotes.io/api/random")
            
            if data and isinstance(data, list) and len(data) > 0:
                quote_data = data[0]
                quote_text = quote_data.get("q", "").strip()
                author = quote_data.get("a", "Unknown").strip().replace(",type.founder", "")
                
                # Validate
                if quote_text and len(quote_text) > 10 and len(quote_text) < 500:
                    return Quote(
                        text=quote_text,
                        author=author,
                        source="ZenQuotes (Trending)",
                        category=category or "motivational"
                    )
        except Exception as e:
            print(f"[WARNING] ZenQuotes error: {e}")
        
        return None

    def try_quotable_random(self, category: Optional[str] = None) -> Optional[Quote]:
        """Fetch quote from Quotable API with optional category/tag filtering."""
        print("→ Trying Quotable API (random quotes)...")
        
        try:
            # Build URL with category tag if specified
            if category:
                # Map common category names to Quotable tags
                tag_map = {
                    "success": "success",
                    "motivational": "inspirational",
                    "self_improvement": "wisdom",
                    "goal_setting": "success",
                    "overcoming_challenges": "perseverance",
                    "mindfulness_positivity": "wisdom",
                    "study_career": "work"
                }
                tag = tag_map.get(category, "inspirational")
                url = f"https://api.quotable.io/random?tags={tag}"
            else:
                url = "https://api.quotable.io/random"
            
            data = safe_request_json(url)
            
            if data and isinstance(data, dict):
                quote_text = data.get("content", "").strip()
                author = data.get("author", "Unknown").strip()
                
                # Validate
                if quote_text and len(quote_text) > 10 and len(quote_text) < 500:
                    return Quote(
                        text=quote_text,
                        author=author,
                        source="Quotable (Random)",
                        category=category or data.get("tags", ["motivational"])[0] if data.get("tags") else "motivational"
                    )
        except Exception as e:
            print(f"[WARNING] Quotable API error: {e}")
        
        return None

    def try_api_ninjas(self, category: Optional[str] = None) -> Optional[Quote]:
        """Fetch quote from API Ninjas."""
        if not API_NINJAS_KEY:
            return None

        print("→ Trying API Ninjas for quote...")
        
        # Build parameters
        params = {}
        # API Ninjas accepts a category parameter in plain text; map slug back to name if needed
        if category and category in self.get_available_categories():
            params["category"] = category
        
        data = safe_request_json(
            "https://api.api-ninjas.com/v1/quotes",
            headers={"X-Api-Key": API_NINJAS_KEY},
            params=params
        )

        quote_data = self._parse_api_ninjas_response(data)
        if quote_data:
            return Quote(
                text=quote_data["quote"],
                author=quote_data["author"],
                source="API Ninjas",
                category=quote_data.get("category", "motivational")
            )
        return None

    def _parse_api_ninjas_response(self, data) -> Optional[Dict]:
        """Parse and validate API Ninjas response."""
        if not data:
            return None

        try:
            if isinstance(data, list) and data:
                item = data[0]
            elif isinstance(data, dict):
                item = data
            else:
                return None

            # Extract quote text from various possible fields
            quote_text = (item.get("quote") or 
                         item.get("quote_text") or 
                         item.get("content"))
            
            # Extract author from various possible fields
            author = (item.get("author") or 
                     item.get("name") or 
                     "Unknown")
            
            category = item.get("category", "motivational")

            # Validate we have a usable quote
            if (quote_text and 
                isinstance(quote_text, str) and 
                len(quote_text.strip()) > 10 and  # Minimum length check
                len(quote_text.strip()) < 500):   # Maximum length check
                
                return {
                    "quote": quote_text.strip(),
                    "author": author.strip(),
                    "category": category
                }
                
        except (AttributeError, KeyError, TypeError) as e:
            print(f"[WARNING] Failed to parse API Ninjas response: {e}")
        
        return None

    def try_favqs(self, category: Optional[str] = None) -> Optional[Quote]:
        """Fetch quote from FavQs."""
        if not FAVQS_KEY:
            return None

        print("→ Trying FavQs for quote...")
        # FavQs QOTD doesn't support categories in a straightforward way; we'll just fetch the QOTD
        
        data = safe_request_json(
            "https://favqs.com/api/qotd",
            headers={
                "Authorization": f'Token token="{FAVQS_KEY}"',
                "Content-Type": "application/json"
            }
        )

        quote_data = self._parse_favqs_response(data)
        if quote_data:
            return Quote(
                text=quote_data["quote"],
                author=quote_data["author"],
                source="FavQs",
                category="motivational"  # FavQs QOTD doesn't provide categories
            )
        return None

    def _parse_favqs_response(self, data) -> Optional[Dict]:
        """Parse and validate FavQs response."""
        if not data:
            return None

        try:
            # FavQs can return quote data in different structures
            if "quote" in data:
                qotd = data["quote"]
                quote_text = qotd.get("body") or qotd.get("quote")
                author = qotd.get("author")
            else:
                quote_text = data.get("body") or data.get("quote")
                author = data.get("author")

            # Validate quote
            if (quote_text and 
                isinstance(quote_text, str) and 
                len(quote_text.strip()) > 10 and
                len(quote_text.strip()) < 500):
                
                return {
                    "quote": quote_text.strip(),
                    "author": author.strip() if author else "Unknown"
                }
                
        except (AttributeError, KeyError, TypeError) as e:
            print(f"[WARNING] Failed to parse FavQs response: {e}")
        
        return None

    def get_fallback_quote(self, category: Optional[str] = None) -> Quote:
        """Get a fallback quote from local collection."""
        print("[INFO] Using local fallback quote.")
        # Prefer categorized fallback quotes when a supported category is requested
        if category:
            if category in CATEGORIZED_FALLBACK_QUOTES:
                pool = CATEGORIZED_FALLBACK_QUOTES[category]
                quote_text, author = random.choice(pool)
                return Quote(
                    text=quote_text,
                    author=author,
                    source="Local Fallback (category)",
                    category=category
                )
            else:
                # If category unknown, fall through to generic fallback
                print(f"[INFO] No local categorized fallback for '{category}', using generic fallbacks.")

        # Generic fallback list (backwards compatible)
        quote_text, author = random.choice(FALLBACK_QUOTES)
        return Quote(
            text=quote_text,
            author=author,
            source="Local Fallback",
            category=category or "motivational"
        )

    def get_available_categories(self) -> List[str]:
        """Get list of available quote categories."""
        # Return categories from config plus any categorized fallbacks
        config_list = list(QUOTE_CATEGORIES) if isinstance(QUOTE_CATEGORIES, (list, tuple)) else []
        # Merge with categorized fallback slugs
        merged = list(dict.fromkeys(config_list + AVAILABLE_CATEGORY_SLUGS))
        return merged

    def validate_quote(self, quote: str, author: str) -> bool:
        """Validate that a quote is suitable for video generation."""
        if not quote or not author:
            return False
            
        quote = quote.strip()
        author = author.strip()
        
        # Length validation
        if len(quote) < 10 or len(quote) > 500:
            return False
            
        if len(author) < 1 or len(author) > 100:
            return False
            
        # Content validation - avoid problematic content
        blacklist_terms = ["http://", "https://", "@", "#", "\\n", "\\t"]
        if any(term in quote.lower() for term in blacklist_terms):
            return False
            
        return True

# Global quote manager instance
_quote_manager = QuoteManager()

# Legacy function for backward compatibility
def get_quote() -> Tuple[str, str]:
    """Legacy function: Fetches quote and returns (text, author) tuple."""
    manager = QuoteManager()
    quote = manager.get_quote()
    return quote.text, quote.author

# New improved main function
def get_quote_with_metadata(category: Optional[str] = None) -> Quote:
    """Get quote with full metadata including source and category."""
    manager = QuoteManager()
    return manager.get_quote(category)

# Utility function to get multiple quotes
def get_multiple_quotes(count: int = 3, category: Optional[str] = None) -> List[Quote]:
    """Get multiple unique quotes."""
    manager = QuoteManager()
    quotes = []
    attempts = 0
    max_attempts = count * 3  # Prevent infinite loops
    
    while len(quotes) < count and attempts < max_attempts:
        new_quote = manager.get_quote(category)
        
        # Check for duplicates
        if not any(q.text == new_quote.text for q in quotes):
            quotes.append(new_quote)
        
        attempts += 1
        time.sleep(0.5)  # Be nice to APIs
    
    return quotes

# Test function
def test_quote_fetching():
    """Test the quote fetching functionality."""
    print("Testing quote fetching...")
    
    manager = QuoteManager()
    
    # Test single quote
    quote = manager.get_quote()
    print(f"Quote: {quote.text}")
    print(f"Author: {quote.author}")
    print(f"Source: {quote.source}")
    print(f"Category: {quote.category}")
    
    # Test validation
    is_valid = manager.validate_quote(quote.text, quote.author)
    print(f"Valid: {is_valid}")

if __name__ == "__main__":
    test_quote_fetching()