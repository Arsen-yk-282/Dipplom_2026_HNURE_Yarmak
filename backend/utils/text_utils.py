import re

def clean(text: str) -> str:
    return re.sub(r'\s+', ' ', text or '').strip()

def normalize_for_search(text: str) -> str:
    return clean(text).lower()
