from backend.utils.text_utils import clean

def process_article(raw: dict) -> dict:
    return {
        'id': raw.get('id'),
        'title': clean(raw.get('title', 'Untitled')),
        'text': clean(raw.get('text', '')),
        'category': raw.get('category', 'general'),
        'language': raw.get('language', 'en'),
        'url': raw.get('url', ''),
    }
