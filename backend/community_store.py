from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from typing import Any

from backend.data_store import ARTICLES

DATA_DIR = Path(__file__).resolve().parent / 'storage'
DATA_FILE = DATA_DIR / 'community_data.json'
_LOCK = Lock()

DEFAULT_IMAGES = [
    'https://images.unsplash.com/photo-1677442136019-21780ecad995?auto=format&fit=crop&w=1200&q=80',
    'https://images.unsplash.com/photo-1495020689067-958852a7765e?auto=format&fit=crop&w=1200&q=80',
    'https://images.unsplash.com/photo-1516321318423-f06f85e504b3?auto=format&fit=crop&w=1200&q=80',
]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def _normalize_article(article: dict[str, Any]) -> dict[str, Any]:
    article.setdefault('image_url', DEFAULT_IMAGES[int(article.get('id', 0)) % len(DEFAULT_IMAGES)])
    article.setdefault('author', 'System')
    article.setdefault('created_at', _now())
    article.setdefault('source', 'Local demo')
    article.setdefault('likes', 0)
    article.setdefault('saves', 0)
    article.setdefault('views', 0)
    article.setdefault('rating_sum', 0)
    article.setdefault('rating_count', 0)
    article.setdefault('comments_count', 0)
    article.setdefault('status', 'published')
    return article


def _seed_articles() -> list[dict[str, Any]]:
    seeded = []
    for idx, item in enumerate(ARTICLES):
        article = dict(item)
        article.setdefault('image_url', DEFAULT_IMAGES[idx % len(DEFAULT_IMAGES)])
        article.setdefault('author', 'System')
        article.setdefault('created_at', _now())
        article.setdefault('source', 'Local demo')
        seeded.append(_normalize_article(article))
    return seeded


def _default_state() -> dict[str, Any]:
    return {
        'next_article_id': max([int(a['id']) for a in ARTICLES], default=0) + 1,
        'next_comment_id': 1,
        'articles': _seed_articles(),
        'comments': [],
    }


def _ensure_file() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        DATA_FILE.write_text(json.dumps(_default_state(), ensure_ascii=False, indent=2), encoding='utf-8')


def _load() -> dict[str, Any]:
    _ensure_file()
    state = json.loads(DATA_FILE.read_text(encoding='utf-8'))
    # Gentle migration for older JSON files.
    for article in state.get('articles', []):
        _normalize_article(article)
    for comment in state.get('comments', []):
        comment.setdefault('likes', 0)
    return state


def _save(state: dict[str, Any]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding='utf-8')


def _with_counts(article: dict[str, Any], comments_count: int = 0) -> dict[str, Any]:
    enriched = _normalize_article(dict(article))
    enriched['comments_count'] = comments_count
    rating_count = int(enriched.get('rating_count', 0))
    rating_sum = int(enriched.get('rating_sum', 0))
    enriched['rating'] = round(rating_sum / rating_count, 2) if rating_count else 0
    return enriched


def list_articles() -> list[dict[str, Any]]:
    with _LOCK:
        state = _load()
        comments_by_article: dict[int, int] = {}
        for comment in state.get('comments', []):
            article_id = int(comment.get('article_id', 0))
            comments_by_article[article_id] = comments_by_article.get(article_id, 0) + 1
        articles = []
        for article in state.get('articles', []):
            if article.get('status') == 'deleted':
                continue
            articles.append(_with_counts(article, comments_by_article.get(int(article['id']), 0)))
        return articles


def get_article(article_id: int, *, increment_view: bool = False) -> dict[str, Any] | None:
    with _LOCK:
        state = _load()
        comments_by_article = {
            int(c.get('article_id', 0)): 0 for c in state.get('comments', [])
        }
        for comment in state.get('comments', []):
            aid = int(comment.get('article_id', 0))
            comments_by_article[aid] = comments_by_article.get(aid, 0) + 1
        for article in state.get('articles', []):
            if int(article['id']) == int(article_id) and article.get('status') != 'deleted':
                if increment_view:
                    article['views'] = int(article.get('views', 0)) + 1
                    _save(state)
                return _with_counts(article, comments_by_article.get(int(article_id), 0))
    return None


def create_article(payload: dict[str, Any]) -> dict[str, Any]:
    title = str(payload.get('title', '')).strip()
    text = str(payload.get('text', '')).strip()
    if not title or not text:
        raise ValueError('title and text are required')

    with _LOCK:
        state = _load()
        article_id = int(state.get('next_article_id', 1))
        article = {
            'id': article_id,
            'title': title[:180],
            'text': text[:7000],
            'category': str(payload.get('category') or 'user').strip()[:50],
            'language': str(payload.get('language') or 'ru').strip()[:10],
            'url': str(payload.get('url') or '').strip(),
            'image_url': str(payload.get('image_url') or DEFAULT_IMAGES[article_id % len(DEFAULT_IMAGES)]).strip(),
            'author': str(payload.get('author') or 'Гость').strip()[:80],
            'source': str(payload.get('source') or 'User article').strip()[:120],
            'created_at': _now(),
            'likes': 0,
            'saves': 0,
            'views': 0,
            'rating_sum': 0,
            'rating_count': 0,
            'comments_count': 0,
            'status': 'published',
        }
        state['next_article_id'] = article_id + 1
        state.setdefault('articles', []).insert(0, article)
        _save(state)
        return _with_counts(article, 0)


def like_article(article_id: int) -> dict[str, Any]:
    with _LOCK:
        state = _load()
        for article in state.get('articles', []):
            if int(article['id']) == int(article_id) and article.get('status') != 'deleted':
                article['likes'] = int(article.get('likes', 0)) + 1
                _save(state)
                return _with_counts(article)
    raise KeyError('article not found')


def save_article(article_id: int) -> dict[str, Any]:
    with _LOCK:
        state = _load()
        for article in state.get('articles', []):
            if int(article['id']) == int(article_id) and article.get('status') != 'deleted':
                article['saves'] = int(article.get('saves', 0)) + 1
                _save(state)
                return _with_counts(article)
    raise KeyError('article not found')


def rate_article(article_id: int, rating: int) -> dict[str, Any]:
    if rating < 1 or rating > 5:
        raise ValueError('rating must be between 1 and 5')
    with _LOCK:
        state = _load()
        for article in state.get('articles', []):
            if int(article['id']) == int(article_id) and article.get('status') != 'deleted':
                article['rating_sum'] = int(article.get('rating_sum', 0)) + rating
                article['rating_count'] = int(article.get('rating_count', 0)) + 1
                _save(state)
                return _with_counts(article)
    raise KeyError('article not found')


def delete_article(article_id: int) -> bool:
    with _LOCK:
        state = _load()
        changed = False
        for article in state.get('articles', []):
            if int(article.get('id', 0)) == int(article_id):
                article['status'] = 'deleted'
                changed = True
                break
        if changed:
            _save(state)
        return changed


def list_comments(article_id: int) -> list[dict[str, Any]]:
    with _LOCK:
        state = _load()
        items = []
        for comment in state.get('comments', []):
            if int(comment.get('article_id', 0)) == int(article_id):
                comment.setdefault('likes', 0)
                items.append(comment)
        return items


def add_comment(article_id: int, payload: dict[str, Any]) -> dict[str, Any]:
    text = str(payload.get('text', '')).strip()
    if not text:
        raise ValueError('comment text is required')
    if get_article(article_id) is None:
        raise KeyError('article not found')

    with _LOCK:
        state = _load()
        comment_id = int(state.get('next_comment_id', 1))
        comment = {
            'id': comment_id,
            'article_id': int(article_id),
            'author': str(payload.get('author') or 'Гость').strip()[:80],
            'text': text[:1000],
            'created_at': _now(),
            'likes': 0,
        }
        state['next_comment_id'] = comment_id + 1
        state.setdefault('comments', []).append(comment)
        _save(state)
        return comment


def like_comment(comment_id: int) -> dict[str, Any]:
    with _LOCK:
        state = _load()
        for comment in state.get('comments', []):
            if int(comment.get('id', 0)) == int(comment_id):
                comment['likes'] = int(comment.get('likes', 0)) + 1
                _save(state)
                return comment
    raise KeyError('comment not found')


def delete_comment(comment_id: int) -> bool:
    with _LOCK:
        state = _load()
        comments = state.get('comments', [])
        new_comments = [c for c in comments if int(c.get('id', 0)) != int(comment_id)]
        if len(new_comments) == len(comments):
            return False
        state['comments'] = new_comments
        _save(state)
        return True


def stats() -> dict[str, Any]:
    articles = list_articles()
    all_comments = []
    with _LOCK:
        state = _load()
        all_comments = state.get('comments', [])
    return {
        'articles': len(articles),
        'comments': len(all_comments),
        'likes': sum(int(a.get('likes', 0)) for a in articles),
        'saves': sum(int(a.get('saves', 0)) for a in articles),
        'views': sum(int(a.get('views', 0)) for a in articles),
        'avg_rating': round(
            sum(float(a.get('rating', 0)) for a in articles) / len(articles), 2
        ) if articles else 0,
    }
