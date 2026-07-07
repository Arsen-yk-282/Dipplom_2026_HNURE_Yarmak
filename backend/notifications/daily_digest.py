def build_digest(items: list[dict]) -> str:
    return '\n'.join(f"- {item['title']}" for item in items[:10])
