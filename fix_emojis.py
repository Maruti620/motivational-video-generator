import re
import glob
import os

# Files to fix
py_files = glob.glob('**/*.py', recursive=True)

replacements = {
    '[OK]': '[OK]',
    '[ERROR]': '[ERROR]',
    '[WARNING]': '[WARNING]',
    '[MUSIC]': '[MUSIC]',
    '[AUDIO]': '[AUDIO]',
    '[VOICE]': '[VOICE]',
    '[INFO]': '[INFO]',
    '[TIME]': '[TIME]',
    '[CONFIG]': '[CONFIG]',
    '[RUN]': '[RUN]',
    '[QUOTE]': '[QUOTE]',
    '[START]': '[START]',
    '[TARGET]': '[TARGET]',
    '[IMAGE]': '[IMAGE]',
    '[MIC]': '[MIC]',
    '[MUSIC]': '[MUSIC]',
}

count = 0
for file_path in py_files:
    if '.venv' in file_path or '__pycache__' in file_path:
        continue
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original = content
        for emoji, replacement in replacements.items():
            content = content.replace(emoji, replacement)
        
        if content != original:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1
    except Exception as e:
        pass

print(f'Fixed {count} files!')
