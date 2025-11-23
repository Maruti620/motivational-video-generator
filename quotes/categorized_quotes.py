# Curated categorized fallback quotes used when APIs fail or when user requests a theme.
# Each category maps to a list of (quote, author) tuples.

CATEGORIZED_FALLBACK_QUOTES = {
    "self_improvement": [
        ("Small daily improvements over time lead to stunning results.", "Unknown"),
        ("Your comfort zone is lovely, but nothing ever grows there.", "Unknown"),
        ("Discipline is choosing between what you want now and what you want most.", "Abraham Lincoln"),
        ("The only person you are destined to become is the person you decide to be.", "Ralph Waldo Emerson"),
        ("Make your life a masterpiece; imagine no limitations on what you can be, have or do.", "Brian Tracy")
    ],
    "success_stories": [
        ("Failure is a bruise, not a tattoo — learn and move forward.", "Unknown"),
        ("Success usually comes to those who are too busy to be looking for it.", "Henry David Thoreau"),
        ("Don’t be afraid to give up the good to go for the great.", "John D. Rockefeller"),
        ("It's not whether you get knocked down; it's whether you get up.", "Vince Lombardi")
    ],
    "goal_setting": [
        ("A goal properly set is halfway reached.", "Zig Ziglar"),
        ("Set goals that make you want to jump out of bed in the morning.", "Unknown"),
        ("If you want to live a happy life, tie it to a goal, not to people or things.", "Albert Einstein"),
        ("Goals are dreams with deadlines.", "Diana Scharf Hunt")
    ],
    "overcoming_challenges": [
        ("The harder the struggle, the more glorious the triumph.", "Unknown"),
        ("Out of difficulties grow miracles.", "Jean de La Bruyère"),
        ("When we are no longer able to change a situation, we are challenged to change ourselves.", "Victor Frankl"),
        ("If you're going through hell, keep going.", "Winston Churchill")
    ],
    "mindfulness_positivity": [
        ("Quiet the mind, and the soul will speak.", "Ma Jaya Sati Bhagavati"),
        ("Gratitude turns what we have into enough.", "Aesop"),
        ("Peace comes from within. Do not seek it without.", "Buddha"),
        ("Happiness is an inside job.", "William Arthur Ward")
    ],
    "study_career": [
        ("Study while others are sleeping; work while others are loafing; prepare while others are playing.", "William A. Ward"),
        ("Success is the sum of small efforts, repeated day in and day out.", "Robert Collier"),
        ("Don't watch the clock; do what it does. Keep going.", "Sam Levenson"),
        ("The future depends on what you do today.", "Mahatma Gandhi")
    ]
}

# Provide a small list of canonical category slugs for reference
AVAILABLE_CATEGORY_SLUGS = list(CATEGORIZED_FALLBACK_QUOTES.keys())
