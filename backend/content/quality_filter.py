def quality_ok(item: dict) -> bool:
    return len((item.get('text') or '').strip()) >= 20
