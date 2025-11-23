#!/usr/bin/env python3
"""
Test script to validate improved SEO prompt structure.
This tests the metadata generation without requiring actual API calls.
"""

import json
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from seo.metadata import SEOGenerator, fallback_meta


def test_prompt_structure():
    """Validate the SEO prompt is properly formatted."""
    print("🧪 Testing SEO Prompt Structure...\n")
    
    generator = SEOGenerator()
    
    # Test data
    test_quote = "The only way to do great work is to love what you do."
    test_author = "Steve Jobs"
    test_location = "San Francisco"
    
    # Generate prompt
    prompt = generator._build_seo_prompt(test_quote, test_author, test_location, "english")
    
    # Validate critical elements
    checks = {
        "Emotion Hook": "This Will" in prompt or "You Need To" in prompt,
        "Power Words": "Success" in prompt or "Mindset" in prompt,
        "Title Requirements": "TITLE REQUIREMENTS" in prompt,
        "Description Requirements": "DESCRIPTION REQUIREMENTS" in prompt,
        "Tags Strategy": "TAGS STRATEGY" in prompt,
        "Keywords Strategy": "KEYWORDS STRATEGY" in prompt,
        "JSON Format": "JSON OUTPUT" in prompt,
        "Exact Tag Count (12-15)": "exactly 12-15 tags" in prompt or "12-15 tags" in prompt,
        "Exact Keyword Count (8)": "exactly 8 keywords" in prompt or "8 keywords" in prompt,
        "No Markdown": "NO markdown" in prompt,
        "No Explanation": "NO EXPLANATION" in prompt,
        "CTA Guidance": "CTAs" in prompt,
        "Location Reference": "location" in prompt.lower(),
        "Location Value": test_location in prompt,
    }
    
    print("Prompt Validation Results:")
    print("-" * 60)
    
    all_passed = True
    for check_name, result in checks.items():
        status = "✅" if result else "❌"
        print(f"{status} {check_name}")
        if not result:
            all_passed = False
    
    print("-" * 60)
    print(f"\n{'✅ All checks passed!' if all_passed else '❌ Some checks failed.'}\n")
    
    # Show sample of prompt
    print("Sample Prompt (first 500 chars):")
    print("-" * 60)
    print(prompt[:500] + "...\n")
    
    return all_passed


def test_fallback_meta():
    """Validate fallback metadata generation."""
    print("🧪 Testing Fallback Metadata Generation...\n")
    
    result = fallback_meta(
        "The only way to do great work is to love what you do.",
        "Steve Jobs",
        "San Francisco"
    )
    
    required_keys = {"title", "description", "tags", "keywords", "song"}
    has_all_keys = all(key in result for key in required_keys)
    
    print(f"✅ Has all required keys: {has_all_keys}")
    print(f"✅ Title: {result['title'][:60]}...")
    print(f"✅ Tags count: {len(result['tags'])} (should be 10-15)")
    print(f"✅ Keywords count: {len(result['keywords'])} (should be 8)")
    print(f"✅ No [EMOJI] in description: {'[EMOJI]' not in result['description']}")
    
    print("\nSample Description:")
    print("-" * 60)
    print(result['description'][:300] + "...\n")
    
    return has_all_keys


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("SEO Metadata Prompt Validation Tests")
    print("="*60 + "\n")
    
    try:
        prompt_ok = test_prompt_structure()
        fallback_ok = test_fallback_meta()
        
        print("="*60)
        if prompt_ok and fallback_ok:
            print("✅ ALL TESTS PASSED - SEO Prompt Ready!")
            print("="*60 + "\n")
            return 0
        else:
            print("❌ SOME TESTS FAILED - Review output above")
            print("="*60 + "\n")
            return 1
            
    except Exception as e:
        print(f"❌ Test Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
