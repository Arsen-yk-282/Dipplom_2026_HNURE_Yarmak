def categorize(text: str) -> list[str]:
    lowered = (text or '').lower()
    tags = []
    if 'ai' in lowered or 'artificial intelligence' in lowered:
        tags.append('ai')
    if 'python' in lowered or 'software' in lowered or 'programming' in lowered:
        tags.append('technology')
    return tags or ['general']
