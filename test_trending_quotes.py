#!/usr/bin/env python3
"""
Test script to verify trending quote fetching works.
Run this to test the new trending quote sources.
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from quotes.quote_sources import QuoteManager

def test_trending_quotes():
    """Test trending quote fetching from multiple sources."""
    
    print("\n" + "="*70)
    print("TRENDING QUOTES TEST")
    print("="*70)
    
    manager = QuoteManager()
    
    # Test 1: Generic trending quote
    print("\n[TEST 1] Fetching generic trending quote...")
    quote = manager.get_quote()
    print(f"  Quote: {quote.text}")
    print(f"  Author: {quote.author}")
    print(f"  Source: {quote.source}")
    
    # Test 2: Category-specific quote
    print("\n[TEST 2] Fetching goal-setting themed quote...")
    quote = manager.get_quote(category="goal_setting")
    print(f"  Quote: {quote.text}")
    print(f"  Author: {quote.author}")
    print(f"  Source: {quote.source}")
    print(f"  Category: {quote.category}")
    
    # Test 3: Success/motivation quote
    print("\n[TEST 3] Fetching success-themed quote...")
    quote = manager.get_quote(category="success")
    print(f"  Quote: {quote.text}")
    print(f"  Author: {quote.author}")
    print(f"  Source: {quote.source}")
    
    # Test 4: Get multiple unique quotes
    print("\n[TEST 4] Fetching 3 unique trending quotes...")
    from quotes.quote_sources import get_multiple_quotes
    quotes = get_multiple_quotes(count=3, category="motivational")
    for i, q in enumerate(quotes, 1):
        print(f"\n  Quote {i}:")
        print(f"    Text: {q.text[:80]}...")
        print(f"    Author: {q.author}")
        print(f"    Source: {q.source}")
    
    print("\n" + "="*70)
    print("✅ All trending quote tests completed!")
    print("="*70)
    print("\nAvailable quote sources:")
    print("  1. ZenQuotes API - Popular/trending quotes (no key required)")
    print("  2. Quotable API - Random quotes with category support (no key required)")
    print("  3. API Ninjas - Professional quotes (requires API_NINJAS_KEY)")
    print("  4. FavQs - Quote of the day (requires FAVQS_KEY)")
    print("  5. Local Fallback - Curated quote collection")
    print("\nNote: Sources are tried in priority order with automatic fallback")

if __name__ == "__main__":
    test_trending_quotes()
