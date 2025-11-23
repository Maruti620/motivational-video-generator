#!/usr/bin/env python3
import os
import re

def remove_emojis_from_file(filepath):
    """Remove emojis from a Python file."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original = content
        
        # Replace all emoji characters with text alternatives
        # This matches most emoji ranges in Unicode
        emoji_pattern = re.compile(
            "["
            "\U0001F600-\U0001F64F"  # emoticons
            "\U0001F300-\U0001F5FF"  # symbols & pictographs
            "\U0001F680-\U0001F6FF"  # transport & map symbols
            "\U0001F1E0-\U0001F1FF"  # flags (iOS)
            "\U00002702-\U000027B0"
            "\U000024C2-\U0001F251"
            "\U0001f926-\U0001f937"
            "\U00010000-\U0010ffff"
            "\u2640-\u2642"
            "\u2600-\u2B55"
            "\u200d"
            "\u23cf"
            "\u23e9"
            "\u231a"
            "\ufe0f"  # dingbats
            "\u3030"
            "]+"
        )
        
        content = emoji_pattern.sub('[EMOJI]', content)
        
        if content != original:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
    except Exception as e:
        pass
    
    return False

# Walk through all Python files
for root, dirs, files in os.walk('.'):
    # Skip venv and __pycache__
    dirs[:] = [d for d in dirs if d not in ['.venv', '__pycache__', '.git']]
    
    for file in files:
        if file.endswith('.py'):
            filepath = os.path.join(root, file)
            if remove_emojis_from_file(filepath):
                print(f'Cleaned: {filepath}')

print('Done!')
