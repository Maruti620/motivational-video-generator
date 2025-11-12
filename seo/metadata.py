import requests
import json
import re
import time
from typing import Dict, List, Optional
from dataclasses import dataclass
from config import OPENROUTER_KEY, OPENROUTER_ENDPOINT, DEFAULT_SONG_SUGGESTIONS
from config import MAX_TITLE_LENGTH, MAX_DESCRIPTION_LENGTH, MAX_TAGS_COUNT
from config import LANGUAGE_CONFIG, SUPPORTED_LANGUAGES
from utils.helpers import safe_request_json, get_user_location

@dataclass
class SEOMetadata:
    title: str
    description: str
    tags: List[str]
    keywords: List[str]
    song: str
    location: str

class SEOGenerator:
    def __init__(self):
        self.free_models = [
            "huggingfaceh4/zephyr-7b-beta:free",
            "mistralai/mistral-7b-instruct:free", 
            "gryphe/mythomax-l2-13b:free",
            "openchat/openchat-7b:free",
            "meta-llama/codellama-34b-instruct:free"
        ]

    def generate_seo_meta(self, quote: str, author: str, language: str = "english") -> SEOMetadata:
        """Generate comprehensive SEO metadata for YouTube Shorts."""
        print("[TARGET] Generating SEO metadata...")
        
        location = get_user_location()
        cleaned_quote = self._clean_quote(quote)
        
        # Try AI generation first
        ai_result = self._try_ai_generation(cleaned_quote, author, location, language)
        if ai_result:
            return ai_result
        
        # Fallback to template-based generation
        return self._generate_fallback_meta(cleaned_quote, author, location, language)

    def _clean_quote(self, quote: str) -> str:
        """Clean and prepare quote for SEO."""
        # Remove extra whitespace and special characters that might break JSON
        cleaned = re.sub(r'\s+', ' ', quote.strip())
        # Escape quotes for JSON safety
        cleaned = cleaned.replace('"', "'")
        return cleaned

    def _try_ai_generation(self, quote: str, author: str, location: str, language: str) -> Optional[SEOMetadata]:
        """Attempt to generate SEO metadata using AI models."""
        if not OPENROUTER_KEY:
            return None

        prompt = self._build_seo_prompt(quote, author, location, language)
        
        for model in self.free_models:
            try:
                print(f"[MODEL] Trying AI model: {model.split('/')[-1]}")
                result = self._call_openrouter(model, prompt)
                if result:
                    return self._parse_ai_response(result, quote, author, location)
                
                time.sleep(1)  # Rate limiting
                
            except Exception as e:
                print(f"[WARNING] Model {model} failed: {e}")
                continue
        
        return None

    def _build_seo_prompt(self, quote: str, author: str, location: str, language: str) -> str:
        """Build the SEO generation prompt."""
        language_context = {
            "english": "English",
            "hindi": "Hindi", 
            "kannada": "Kannada"
        }.get(language, "English")
        
        return f"""
        Create SEO-optimized YouTube Shorts metadata for a motivational quote video.

        QUOTE: "{quote}"
        AUTHOR: {author}
        LANGUAGE: {language_context}
        USER LOCATION: {location}

        Requirements:
        - TITLE: Catchy, under {MAX_TITLE_LENGTH} characters, includes main keyword
        - DESCRIPTION: Engaging, 2-3 paragraphs, includes:
          * Quote context
          * Location reference ({location})
          * Call-to-action (like, comment, subscribe)
          * Song credit section
          * 3-5 relevant hashtags at the end
        - TAGS: 10-15 relevant keywords/phrases for YouTube search
        - KEYWORDS: 5-8 main keywords for SEO
        - SONG: Suggest an appropriate motivational/inspirational song

        Return ONLY valid JSON format:
        {{
            "title": "string",
            "description": "string", 
            "tags": ["array", "of", "strings"],
            "keywords": ["array", "of", "strings"],
            "song": "string"
        }}

        Make it viral and engaging for YouTube Shorts!
        """

    def _call_openrouter(self, model: str, prompt: str) -> Optional[Dict]:
        """Make API call to OpenRouter."""
        try:
            response = requests.post(
                OPENROUTER_ENDPOINT,
                headers={
                    "Authorization": f"Bearer {OPENROUTER_KEY}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "https://motivational-shorts-generator.com",
                    "X-Title": "Motivational Shorts SEO Generator",
                },
                json={
                    "model": model,
                    "messages": [
                        {
                            "role": "system", 
                            "content": "You are a YouTube SEO expert. Always respond with valid JSON only."
                        },
                        {"role": "user", "content": prompt}
                    ],
                    "max_tokens": 800,
                    "temperature": 0.3,  # Lower temperature for more consistent JSON
                },
                timeout=30
            )

            if response.status_code == 200:
                return response.json()
            else:
                print(f"[WARNING] API call failed: {response.status_code}")
                return None
                
        except requests.exceptions.Timeout:
            print(f"[TIMEOUT] Timeout with model {model}")
            return None
        except Exception as e:
            print(f"[ERROR] Error with model {model}: {e}")
            return None

    def _parse_ai_response(self, response: Dict, quote: str, author: str, location: str) -> Optional[SEOMetadata]:
        """Parse and validate AI response."""
        try:
            content = response.get("choices", [{}])[0].get("message", {}).get("content", "")
            if not content:
                return None

            # Extract JSON from response
            json_text = self._extract_json(content)
            if not json_text:
                return None

            parsed = json.loads(json_text)
            
            # Validate required fields
            if not all(key in parsed for key in ["title", "description", "tags", "keywords", "song"]):
                return None

            # Clean and validate data
            title = self._clean_title(parsed["title"], quote)
            description = self._clean_description(parsed["description"])
            tags = self._clean_tags(parsed["tags"])
            keywords = self._clean_keywords(parsed["keywords"])
            song = parsed["song"].strip()

            return SEOMetadata(
                title=title,
                description=description,
                tags=tags,
                keywords=keywords,
                song=song,
                location=location
            )

        except (json.JSONDecodeError, KeyError, IndexError) as e:
            print(f"[WARNING] Failed to parse AI response: {e}")
            return None

    def _extract_json(self, text: str) -> Optional[str]:
        """Extract JSON from AI response text."""
        text = text.strip()
        
        # Remove code blocks if present
        if text.startswith("```json"):
            text = text[7:]
        elif text.startswith("```"):
            text = text[3:]
            
        if text.endswith("```"):
            text = text[:-3]
            
        text = text.strip()
        
        # Try to find JSON object
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            return match.group(0)
            
        return None

    def _clean_title(self, title: str, fallback_quote: str) -> str:
        """Clean and validate title."""
        title = title.strip()
        if not title or len(title) < 10:
            # Create fallback title from quote
            words = fallback_quote.split()[:8]
            title = " ".join(words) + " [EMOJI]"
        
        # Ensure title isn't too long
        if len(title) > MAX_TITLE_LENGTH:
            title = title[:MAX_TITLE_LENGTH-3] + "..."
            
        return title

    def _clean_description(self, description: str) -> str:
        """Clean and validate description."""
        description = description.strip()
        if not description:
            return "Motivational quote video. Like, comment, and subscribe for more inspiration! [EMOJI]"
        
        # Ensure reasonable length
        if len(description) > MAX_DESCRIPTION_LENGTH:
            description = description[:MAX_DESCRIPTION_LENGTH-3] + "..."
            
        return description

    def _clean_tags(self, tags: List[str]) -> List[str]:
        """Clean and validate tags."""
        if not tags or not isinstance(tags, list):
            return ["motivation", "inspiration", "quotes", "shorts"]
        
        cleaned_tags = []
        for tag in tags[:MAX_TAGS_COUNT]:
            if isinstance(tag, str) and tag.strip():
                # Clean tag (remove special chars, limit length)
                clean_tag = re.sub(r'[^\w\s]', '', tag.strip().lower())
                if len(clean_tag) <= 50 and clean_tag not in cleaned_tags:
                    cleaned_tags.append(clean_tag)
        
        return cleaned_tags or ["motivation", "inspiration", "quotes", "shorts"]

    def _clean_keywords(self, keywords: List[str]) -> List[str]:
        """Clean and validate keywords."""
        if not keywords or not isinstance(keywords, list):
            return ["motivation", "inspiration", "success", "mindset"]
        
        return [kw.strip().lower() for kw in keywords[:8] if isinstance(kw, str) and kw.strip()]

    def _generate_fallback_meta(self, quote: str, author: str, location: str, language: str) -> SEOMetadata:
        """Generate fallback SEO metadata."""
        print("[INFO] Using fallback SEO metadata generator")
        
        # Language-specific adjustments
        base_hashtags = LANGUAGE_CONFIG.get(language, LANGUAGE_CONFIG["english"])["hashtags"]
        
        # Create engaging title
        title = self._create_engaging_title(quote, author)
        
        # Select appropriate song
        import random
        song = random.choice(DEFAULT_SONG_SUGGESTIONS)
        
        # Build description
        description = self._build_fallback_description(quote, author, location, song, base_hashtags)
        
        # Generate relevant tags
        tags = self._generate_relevant_tags(quote, author, language)
        
        return SEOMetadata(
            title=title,
            description=description,
            tags=tags,
            keywords=["motivation", "inspiration", "quotes", "success", "mindset"],
            song=song,
            location=location
        )

    def _create_engaging_title(self, quote: str, author: str) -> str:
        """Create engaging title from quote."""
        words = quote.split()[:6]  # Use first 6 words
        base_title = " ".join(words)
        
        # Add engaging suffix
        import random
        suffixes = ["[EMOJI]", "[EMOJI]", "[EMOJI]", "[EMOJI]", "[EMOJI]", "[EMOJI]", "[EMOJI]"]
        suffix = random.choice(suffixes)
        
        title = f"{base_title} {suffix}"
        
        if len(title) > MAX_TITLE_LENGTH:
            title = title[:MAX_TITLE_LENGTH-3] + "..."
            
        return title

    def _build_fallback_description(self, quote: str, author: str, location: str, song: str, hashtags: List[str]) -> str:
        """Build fallback description."""
        return f'''"{quote}" - {author}

This hits different when you're in {location}! [EMOJI]

[EMOJI] Like this quote? 
[EMOJI] Turn on notifications so you don't miss daily motivation!
[EMOJI] Comment below what inspired you most!

[MUSIC] Background Music: {song}

{" ".join(hashtags)}
#dailyinspiration #mindset #growth #positivevibes'''

    def _generate_relevant_tags(self, quote: str, author: str, language: str) -> List[str]:
        """Generate relevant tags based on quote content."""
        base_tags = {
            "english": ["motivation", "inspiration", "success", "mindset", "quotes"],
            "hindi": ["प्रेरणा", "मोटिवेशन", "सफलता", "जीवन", "विचार"],
            "kannada": ["ಪ್ರೇರಣೆ", "ಮೋಟಿವೇಶನ್", "ಯಶಸ್ಸು", "ಜೀವನ", "ಆಲೋಚನೆ"]
        }
        
        tags = base_tags.get(language, base_tags["english"])
        
        # Add author-specific tag
        author_tag = author.lower().replace(" ", "")
        if len(author_tag) <= 20:
            tags.append(author_tag)
        
        # Add quote-based tags (first 2-3 meaningful words)
        words = [word.lower() for word in quote.split()[:3] if len(word) > 3]
        tags.extend(words)
        
        return tags[:MAX_TAGS_COUNT]

# Global SEO generator instance
_seo_generator = SEOGenerator()

def generate_seo_meta(quote: str, author: str, language: str = "english") -> Dict:
    """Main function to generate SEO metadata."""
    result = _seo_generator.generate_seo_meta(quote, author, language)
    return {
        "title": result.title,
        "description": result.description,
        "tags": result.tags,
        "keywords": result.keywords,
        "song": result.song
    }

# User location function
def get_user_location():
    """Fetch the user's approximate location using a free IP geolocation API."""
    try:
        resp = requests.get("https://ipinfo.io/json", timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            city = data.get("city", "")
            country = data.get("country", "")
            return f"{city}, {country}".strip(", ")
    except Exception:
        pass
    return "your country"

# Fallback meta function for backward compatibility
def fallback_meta(title: str, author: str, location: str) -> dict:
    """Fallback SEO metadata generator when AI API fails."""
    short_title = title[:60] + "..." if len(title) > 60 else title
    song_suggestion = "Epic Inspirational Piano – AudioJungle"

    description = (
        f"\"{short_title}\" - {author}\n\n"
        f"This quote hits harder when you're in {location}! [EMOJI]\n\n"
        f"Need a dose of motivation? Tap like [EMOJI], comment your thoughts, and subscribe for daily inspiration!\n\n"
        f"Suggested song: {song_suggestion}\n\n"
        f"#motivation #inspiration #shorts #success #mindset #lifecoach #motivationalquotes"
    )

    tags = [
        "motivation", "inspiration", "success", "mindset", "shorts",
        "motivational", "quote", "daily motivation", "inspirational",
        "self improvement", "life lessons", author.replace(" ", "").lower()
    ]

    keywords = [
        "motivation", "inspiration", "success", "mindset",
        "personal growth", "achievement", "goals", "self belief"
    ]

    return {
        "title": short_title,
        "description": description,
        "tags": tags[:12],
        "keywords": keywords[:8],
        "song": song_suggestion
    }

# Test function
def test_seo_generation():
    """Test SEO generation with various quotes."""
    test_cases = [
        ("The only way to do great work is to love what you do", "Steve Jobs", "english"),
        ("जीवन में सफलता चाहते हो तो खुद पर विश्वास रखो", "APJ Abdul Kalam", "hindi"),
        ("ಯಶಸ್ವಿ ಜೀವನವೆಂದರೆ ನೀವು ನಿಮ್ಮ ಕನಸಗಳನ್ನು ನನಸಾಗಿ ಮಾಡಿಕೊಳ್ಳುವುದು", "Swami Vivekananda", "kannada")
    ]
    
    for quote, author, lang in test_cases:
        print(f"\n{'='*50}")
        print(f"Testing {lang.upper()} SEO Generation:")
        print(f"Quote: {quote}")
        print(f"Author: {author}")
        
        result = generate_seo_meta(quote, author, lang)
        print(f"\nTitle: {result['title']}")
        print(f"Description Preview: {result['description'][:100]}...")
        print(f"Tags: {result['tags'][:5]}...")
        print(f"Song: {result['song']}")

if __name__ == "__main__":
    test_seo_generation()