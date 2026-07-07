def detect_language(text: str) -> str:
    text = text or ''
    if any('а' <= ch.lower() <= 'я' for ch in text):
        return 'ru'
    return 'en'
