from flask import Blueprint, jsonify, request

from backend import community_store as store

bp = Blueprint('community', __name__)


def _is_admin() -> bool:
    return str(request.headers.get('X-Admin', '')).lower() in {'1', 'true', 'yes'}


@bp.get('/community/articles')
def list_articles():
    articles = store.list_articles()
    return jsonify({'items': articles, 'total': len(articles)})


@bp.post('/community/articles')
def create_article():
    try:
        article = store.create_article(request.get_json(silent=True) or {})
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400
    return jsonify(article), 201


@bp.get('/community/articles/<int:article_id>')
def get_article(article_id: int):
    article = store.get_article(article_id, increment_view=True)
    if not article:
        return jsonify({'error': 'article not found'}), 404
    return jsonify(article)


@bp.post('/community/articles/<int:article_id>/like')
def like_article(article_id: int):
    try:
        article = store.like_article(article_id)
    except KeyError:
        return jsonify({'error': 'article not found'}), 404
    return jsonify({'id': article['id'], 'likes': article.get('likes', 0)})


@bp.post('/community/articles/<int:article_id>/save')
def save_article(article_id: int):
    try:
        article = store.save_article(article_id)
    except KeyError:
        return jsonify({'error': 'article not found'}), 404
    return jsonify({'id': article['id'], 'saves': article.get('saves', 0)})


@bp.post('/community/articles/<int:article_id>/rate')
def rate_article(article_id: int):
    try:
        rating = int((request.get_json(silent=True) or {}).get('rating', 0))
        article = store.rate_article(article_id, rating)
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400
    except KeyError:
        return jsonify({'error': 'article not found'}), 404
    return jsonify({'id': article['id'], 'rating': article.get('rating', 0), 'rating_count': article.get('rating_count', 0)})


@bp.delete('/community/articles/<int:article_id>')
def delete_article(article_id: int):
    if not _is_admin():
        return jsonify({'error': 'admin access required'}), 403
    if not store.delete_article(article_id):
        return jsonify({'error': 'article not found'}), 404
    return jsonify({'ok': True})


@bp.get('/community/articles/<int:article_id>/comments')
def list_comments(article_id: int):
    return jsonify({'items': store.list_comments(article_id)})


@bp.post('/community/articles/<int:article_id>/comments')
def add_comment(article_id: int):
    try:
        comment = store.add_comment(article_id, request.get_json(silent=True) or {})
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400
    except KeyError:
        return jsonify({'error': 'article not found'}), 404
    return jsonify(comment), 201


@bp.post('/community/comments/<int:comment_id>/like')
def like_comment(comment_id: int):
    try:
        comment = store.like_comment(comment_id)
    except KeyError:
        return jsonify({'error': 'comment not found'}), 404
    return jsonify({'id': comment['id'], 'likes': comment.get('likes', 0)})


@bp.delete('/community/comments/<int:comment_id>')
def delete_comment(comment_id: int):
    if not _is_admin():
        return jsonify({'error': 'admin access required'}), 403
    if not store.delete_comment(comment_id):
        return jsonify({'error': 'comment not found'}), 404
    return jsonify({'ok': True})


@bp.get('/community/stats')
def stats():
    return jsonify(store.stats())
