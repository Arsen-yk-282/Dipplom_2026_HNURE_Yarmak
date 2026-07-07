def is_duplicate(item: dict, existing: list[dict]) -> bool:
    item_url = item.get('url')
    item_title = item.get('title', '').strip().lower()
    for row in existing:
        if item_url and row.get('url') == item_url:
            return True
        if item_title and row.get('title', '').strip().lower() == item_title:
            return True
    return False
