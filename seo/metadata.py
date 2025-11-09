import requests, json, re
from config import OPENROUTER_KEY, OPENROUTER_ENDPOINT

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

def generate_seo_meta(quote: str, author: str) -> dict:
    """Generate SEO metadata for a motivational YouTube Short including a song suggestion and location."""
    title = quote.strip()
    location = get_user_location()

    prompt = (
        f"Create a YouTube Shorts SEO-optimized title, description, tags, keywords, and a motivational song suggestion. "
        f"Title should be catchy and under 50 words using this quote: '{quote}' by {author}. "
        f"Include a motivational song suggestion (preferably instrumental or trending), "
        f"and mention the user's location ({location}) naturally in the description. "
        f"Description should be short, engaging, have a call-to-action (CTA), and end with relevant hashtags. "
        f"Return ONLY valid JSON format: "
        f"{{'title': '...', 'description': '...', 'tags': [...], 'keywords': [...], 'song': '...'}}"
    )

    key = OPENROUTER_KEY
    if not key:
        return fallback_meta(title, author, location)

    free_models = [
        "huggingfaceh4/zephyr-7b-beta:free",
        "mistralai/mistral-7b-instruct:free",
        "gryphe/mythomax-l2-13b:free",
        "openchat/openchat-7b:free",
    ]

    for model in free_models:
        try:
            print(f"🔄 Trying free model: {model}")
            resp = requests.post(
                OPENROUTER_ENDPOINT,
                headers={
                    "Authorization": f"Bearer {key}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "https://your-site.com",
                    "X-Title": "SEO Generator with Music",
                },
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": "You are a helpful assistant that creates SEO metadata in valid JSON format only."},
                        {"role": "user", "content": prompt}
                    ],
                    "max_tokens": 512,
                    "temperature": 0.4,
                },
                timeout=25
            )

            if resp.status_code == 200:
                text = resp.json().get("choices", [{}])[0].get("message", {}).get("content", "")
                text = text.strip()
                if text.startswith("```json"):
                    text = text[7:]
                if text.endswith("```"):
                    text = text[:-3]
                text = text.strip()

                m = re.search(r'(\{.*\})', text, flags=re.S)
                if m:
                    parsed = json.loads(m.group(1))
                    title_to_use = parsed.get("title", title)
                    if len(title_to_use) > 100:
                        title_to_use = title[:60] + "..."

                    return {
                        "title": title_to_use,
                        "description": parsed.get("description", "").strip(),
                        "tags": parsed.get("tags", [])[:12],
                        "keywords": parsed.get("keywords", [])[:8],
                        "song": parsed.get("song", "Unknown – AI Suggested")
                    }
                else:
                    print(f"⚠️ No JSON found in response from {model}")
                    continue
            else:
                print(f"⚠️ Model {model} failed with status: {resp.status_code}")
                continue

        except Exception as e:
            print(f"⚠️ Error with model {model}: {e}")
            continue

    print("❌ All models failed, using fallback")
    return fallback_meta(title, author, location)

def fallback_meta(title: str, author: str, location: str) -> dict:
    """Fallback SEO metadata generator when AI API fails."""
    short_title = title[:60] + "..." if len(title) > 60 else title
    song_suggestion = "Epic Inspirational Piano – AudioJungle"

    description = (
        f"\"{short_title}\" - {author}\n\n"
        f"This quote hits harder when you're in {location}! 🌍🔥\n\n"
        f"Need a dose of motivation? Tap like 👍, comment your thoughts, and subscribe for daily inspiration!\n\n"
        f"Suggested song: {song_suggestion}\n\n"
        "#motivation #inspiration #shorts #success #mindset #lifecoach #motivationalquotes"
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

def test_seo_generation():
    """Test the SEO generation with song + location."""
    test_quote = "The only way to do great work is to love what you do"
    test_author = "Steve Jobs"
    result = generate_seo_meta(test_quote, test_author)
    print("\nGenerated SEO Meta:")
    print(f"Title: {result['title']}")
    print(f"Description:\n{result['description']}")
    print(f"Tags: {result['tags']}")
    print(f"Keywords: {result['keywords']}")
    print(f"Song Suggestion: {result['song']}")

if __name__ == "__main__":
    test_seo_generation()
