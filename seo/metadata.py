import requests
import json
import re
import time
import hashlib
import subprocess
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass
from config import (
    OPENROUTER_KEY,
    OPENROUTER_ENDPOINT,
    DEFAULT_SONG_SUGGESTIONS,
    LOCAL_AI_CMD,
    LOCAL_AI_TIMEOUT,
)
from config import MAX_TITLE_LENGTH, MAX_DESCRIPTION_LENGTH, MAX_TAGS_COUNT
from config import LANGUAGE_CONFIG, SUPPORTED_LANGUAGES, OUTPUT_DIR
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
        # Title history persistence
        self._history_file = Path(OUTPUT_DIR) / "metadata" / "title_history.json"
        self._max_history = 200
        # Ensure history directory exists
        try:
            self._history_file.parent.mkdir(parents=True, exist_ok=True)
        except Exception:
            pass

    def generate_seo_meta(self, quote: str, author: str, language: str = "english") -> SEOMetadata:
        """Generate comprehensive SEO metadata for YouTube Shorts."""
        print("[TARGET] Generating SEO metadata...")
        
        location = get_user_location()
        cleaned_quote = self._clean_quote(quote)
        
        # Try AI generation first
        ai_result = self._try_ai_generation(cleaned_quote, author, location, language)
        if ai_result:
            # Ensure title is unique before returning
            ai_result.title = self._ensure_unique_title(ai_result.title, cleaned_quote, author)
            return ai_result
        
        # Fallback to template-based generation
        meta = self._generate_fallback_meta(cleaned_quote, author, location, language)
        meta.title = self._ensure_unique_title(meta.title, cleaned_quote, author)
        return meta

    # --- Title history and uniqueness helpers ---
    def _load_title_history(self) -> List[str]:
        try:
            if self._history_file.is_file():
                with open(self._history_file, 'r', encoding='utf-8') as fh:
                    data = json.load(fh)
                    if isinstance(data, list):
                        return data
        except Exception:
            pass
        return []

    def _save_title_history(self, titles: List[str]):
        try:
            with open(self._history_file, 'w', encoding='utf-8') as fh:
                json.dump(titles[-self._max_history:], fh, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _add_title_to_history(self, title: str):
        titles = self._load_title_history()
        titles.append(title)
        # keep most recent at end
        if len(titles) > self._max_history:
            titles = titles[-self._max_history:]
        self._save_title_history(titles)

    def _is_title_unique(self, title: str) -> bool:
        titles = self._load_title_history()
        # case-insensitive compare
        return title.strip().lower() not in (t.strip().lower() for t in titles)

    def _ensure_unique_title(self, title: str, quote: str, author: str) -> str:
        """Ensure the title is unique across recent generated titles.

        Attempts to generate up to a few alternative titles (via fallback generator).
        If still non-unique, append a short deterministic suffix.
        """
        title = title.strip()
        if self._is_title_unique(title):
            # record and return
            self._add_title_to_history(title)
            return title

        # Try regenerating alternatives
        attempts = 0
        new_title = title
        while attempts < 5:
            try:
                alt = self._create_engaging_title(quote, author)
                if alt and self._is_title_unique(alt):
                    self._add_title_to_history(alt)
                    return alt
                # If alt is same, try again
            except Exception:
                pass
            attempts += 1

        # Last resort: append short 6-char hex suffix derived from quote+time
        short_hash = hashlib.sha1((title + str(time.time())).encode('utf-8')).hexdigest()[:6]
        sep = " — " if len(title) + 4 + 6 <= MAX_TITLE_LENGTH else " "
        candidate = f"{title}{sep}{short_hash}"
        if len(candidate) > MAX_TITLE_LENGTH:
            candidate = candidate[:MAX_TITLE_LENGTH-3] + "..."

        # Save and return
        self._add_title_to_history(candidate)
        return candidate

    def _clean_quote(self, quote: str) -> str:
        """Clean and prepare quote for SEO."""
        # Remove extra whitespace and special characters that might break JSON
        cleaned = re.sub(r'\s+', ' ', quote.strip())
        # Escape quotes for JSON safety
        cleaned = cleaned.replace('"', "'")
        return cleaned

    def _try_ai_generation(self, quote: str, author: str, location: str, language: str) -> Optional[SEOMetadata]:
        """Attempt to generate SEO metadata using AI models."""
        prompt = self._build_seo_prompt(quote, author, location, language)

        # If a local CLI LLM is configured, prefer it (no remote API calls)
        if LOCAL_AI_CMD:
            try:
                print(f"[MODEL] Using local CLI model via: {LOCAL_AI_CMD}")
                txt = self._call_local_cli(prompt)
                if txt:
                    # Wrap the CLI response into a pseudo-response dict compatible with parser
                    pseudo = {"choices": [{"message": {"content": txt}}]}

                    # Also request title variants from local CLI to pick a unique title
                    variants = None
                    try:
                        variants = self._call_local_cli_for_titles(quote, author, language)
                    except Exception:
                        variants = None

                    result_meta = self._parse_ai_response(pseudo, quote, author, location)
                    if result_meta:
                        # If variants were returned, pick the first unique one
                        if variants:
                            chosen = None
                            for v in variants:
                                try:
                                    cand = self._clean_title(v, quote)
                                except Exception:
                                    cand = v.strip()
                                if cand and self._is_title_unique(cand):
                                    chosen = cand
                                    break
                            if chosen:
                                result_meta.title = self._ensure_unique_title(chosen, quote, author)
                            else:
                                # Ensure main title is unique (fallback)
                                result_meta.title = self._ensure_unique_title(result_meta.title, quote, author)
                        else:
                            result_meta.title = self._ensure_unique_title(result_meta.title, quote, author)

                        return result_meta
            except Exception as e:
                print(f"[WARNING] Local CLI model failed: {e}")

        # Fallback: use OpenRouter if key available
        if OPENROUTER_KEY:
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

    def _call_local_cli(self, prompt: str) -> Optional[str]:
        """Call a local CLI LLM command, passing prompt on stdin and returning stdout.

        The `LOCAL_AI_CMD` should be configured in `config.py`. The command is executed
        via shell; the prompt is piped to stdin and we capture stdout.
        """
        if not LOCAL_AI_CMD:
            return None

        try:
            proc = subprocess.run(
                LOCAL_AI_CMD,
                input=prompt,
                capture_output=True,
                text=True,
                shell=True,
                timeout=LOCAL_AI_TIMEOUT,
            )
            if proc.returncode == 0:
                out = proc.stdout.strip()
                if out:
                    return out
                # sometimes tools print to stderr
                return proc.stderr.strip() if proc.stderr else None
            else:
                raise RuntimeError(f"Local CLI returned code {proc.returncode}: {proc.stderr[:200]}")
        except Exception as e:
            print(f"[ERROR] Local CLI invocation failed: {e}")
            return None

    def _call_local_cli_for_titles(self, quote: str, author: str, language: str, n: int = 3) -> Optional[List[str]]:
        """Ask the local CLI to return `n` title variants in JSON form.

        Expected output (or containing JSON block): {"title_variants": ["t1","t2","t3"]}
        """
        if not LOCAL_AI_CMD:
            return None

        # Build a concise title-only prompt
        prompt = (
            f"You are a YouTube SEO expert.\n"
            f"Provide exactly {n} distinct, clickable, non-clickbait title variants for a short motivational video.\n"
            f"Quote: \"{quote}\"\nAuthor: {author}\n"
            "Return ONLY a JSON object with a single key 'title_variants' containing an array of strings.\n"
            "Example: {\"title_variants\": [\"Title one\", \"Title two\", \"Title three\"]}\n"
        )

        try:
            txt = self._call_local_cli(prompt)
            if not txt:
                return None

            # extract JSON
            js = self._extract_json(txt)
            if not js:
                return None
            parsed = json.loads(js)
            variants = parsed.get("title_variants") or parsed.get("titles") or parsed.get("variants")
            if isinstance(variants, list) and variants:
                # Clean variants
                return [v.strip() for v in variants if isinstance(v, str) and v.strip()][:n]
        except Exception as e:
            print(f"[WARNING] Failed to get title variants from local CLI: {e}")

        return None

    def _build_seo_prompt(self, quote: str, author: str, location: str, language: str) -> str:
        """Build the SEO generation prompt."""
        language_context = {
            "english": "English",
            "hindi": "Hindi", 
            "kannada": "Kannada"
        }.get(language, "English")
        
        return f"""You are a YouTube Shorts SEO expert specializing in motivational content that goes viral.

QUOTE: "{quote}"
AUTHOR: {author}
LANGUAGE: {language_context}
USER LOCATION: {location}
MAX_TITLE_LENGTH: {MAX_TITLE_LENGTH}
MAX_DESCRIPTION_LENGTH: {MAX_DESCRIPTION_LENGTH}

TASK: Generate highly optimized SEO metadata for a 30-second YouTube Shorts motivational video.

===== TITLE REQUIREMENTS (Critical for CTR) =====
- Maximum {MAX_TITLE_LENGTH} characters (non-negotiable)
- Start with emotion/curiosity hook: "This Will", "You Need To", "Stop Waiting", "Why Most People Fail"
- Include power words: Success, Mindset, Change, Powerful, Truth, Secret, Revealed
- Avoid clickbait - stay authentic but compelling
- Include main keyword from the quote
- Example: "This Success Secret Will Transform Your Mindset | {author}"

===== DESCRIPTION REQUIREMENTS (Drive Engagement) =====
- Paragraph 1: The actual quote with author: "{quote}" - {author}
- Paragraph 2: Why this quote matters (hook the viewer - 2 sentences max)
- Paragraph 3: Location reference: "This hits different when you're in {location}!"
- Paragraph 4: Strong CTAs (on separate lines):
  "Turn ON notifications for daily motivation"
  "COMMENT: What's your biggest goal?"
  "LIKE if this resonated with you"
- Paragraph 5: Music credit with full song title
- End with: 5-7 hashtags (#motivation #mindset #success #dailyinspiration)
- Max {MAX_DESCRIPTION_LENGTH} chars total

===== TAGS STRATEGY =====
- Return exactly 12-15 tags (critical for algorithm)
- Mix: broad (motivation) + medium (daily motivation) + niche (author name)
- Include multi-word tags: "daily motivation", "success mindset"
- Order by relevance (most important first)
- Avoid: video, shorts, channel, content

===== KEYWORDS STRATEGY =====
- Return exactly 8 keywords (not 7, not 9)
- Searchable phrases people type
- Prioritize: success, mindset, motivation, inspiration, personal growth

===== SONG =====
- Artist Name - Song Title (Motivational/Inspirational)

===== JSON OUTPUT (CRITICAL) =====
Return ONLY this exact format with NO markdown, NO explanations:
{{
    "title": "compelling title under {MAX_TITLE_LENGTH} chars",
    "description": "multi-line description with CTAs and hashtags",
    "tags": ["tag1", "tag2", "tag3", "tag4", "tag5", "tag6", "tag7", "tag8", "tag9", "tag10", "tag11", "tag12", "tag13", "tag14", "tag15"],
    "keywords": ["keyword1", "keyword2", "keyword3", "keyword4", "keyword5", "keyword6", "keyword7", "keyword8"],
    "song": "Artist - Title"
}}

VALIDATION:
- Title under {MAX_TITLE_LENGTH} chars? ✓
- Quote included in description? ✓
- Multiple CTAs in description? ✓
- 12-15 tags? ✓
- 8 keywords? ✓
- Valid JSON? ✓
- Location mentioned? ✓

JSON ONLY. NO EXPLANATION.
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
        import random
        title = title.strip()
        if not title or len(title) < 10:
            # Create fallback title from quote
            words = fallback_quote.split()[:6]
            title = " ".join(words)
            if len(title) > MAX_TITLE_LENGTH - 10:
                title = title[:MAX_TITLE_LENGTH-10] + "..."
        
        # Ensure title isn't too long
        if len(title) > MAX_TITLE_LENGTH:
            title = title[:MAX_TITLE_LENGTH-3] + "..."
        return title
        # If title looks like a generic hook (from model prompt), consider diversifying
        try:
            generic_hook_re = re.compile(r'^(This Will|You Need To|Stop Waiting|Why Most People Fail|Why Most People).*', re.I)
            if generic_hook_re.match(title):
                # 60% chance to replace with a diversified fallback title
                if random.random() < 0.6:
                    # Attempt to use author-aware engaging title; author may be unknown here,
                    # so fall back to a shorter keyword-based title using the quote
                    try:
                        # self may not have access to author here; create via quote fallback
                        new_title = self._create_engaging_title(fallback_quote, "")
                        if new_title:
                            title = new_title
                    except Exception:
                        pass
        except Exception:
            pass

        return title

    def _clean_description(self, description: str) -> str:
        """Clean and validate description."""
        description = description.strip()
        if not description:
            return "Motivational quote video. Turn on notifications for daily inspiration!"
        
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
        """Create engaging title from quote and author.

        Use a randomized hook and extract a meaningful keyword from the quote
        so titles are less repetitive across similar quotes.
        """
        import random
        # Extract word tokens (alphanumeric) and prefer a meaningful keyword
        tokens = re.findall(r"\w+", quote)
        keyword = None
        # Prefer longer words that are likely meaningful (length > 4)
        for w in tokens:
            if len(w) > 4 and not w.isdigit():
                keyword = w
                break

        # Fallback to first token
        if not keyword and tokens:
            keyword = tokens[0]

        # Capitalize keyword for title use
        if keyword:
            keyword_title = keyword.replace('_', ' ').strip().title()
        else:
            keyword_title = "Motivation"

        hooks = [
            f"This Will Change Your {keyword_title}",
            f"Stop Waiting — {keyword_title} Now",
            f"Why Most People Miss {keyword_title}",
            f"Unlock {keyword_title} Today",
            f"The Truth About {keyword_title}",
            f"One Minute To {keyword_title}",
            f"How To Build {keyword_title} Fast"
        ]

        base_title = random.choice(hooks)
        # Append author for authority and slight uniqueness
        title = f"{base_title} | {author}"

        # Ensure title length limit
        if len(title) > MAX_TITLE_LENGTH:
            title = title[:MAX_TITLE_LENGTH-3] + "..."

        return title

    def _build_fallback_description(self, quote: str, author: str, location: str, song: str, hashtags: List[str]) -> str:
        """Build fallback description optimized for engagement."""
        return f'''"{quote}" - {author}

This hits different when you're in {location}!

Turn ON notifications for daily motivation
COMMENT: What's your biggest goal right now?
LIKE if this resonated with you

Background Music: {song}

{" ".join(hashtags)}'''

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
# def get_user_location():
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
        f"This quote hits harder when you're in {location}!\n\n"
        f"💫 Like if this resonates with you\n"
        f"💬 Comment your thoughts below\n"
        f"🔔 Subscribe for daily motivation\n\n"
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