def summarize(text: str, max_sent: int = 3) -> str:
    parts = [p.strip() for p in text.replace('!', '.').replace('?', '.').split('.') if p.strip()]
    return '. '.join(parts[:max_sent]) + ('.' if parts else '')
