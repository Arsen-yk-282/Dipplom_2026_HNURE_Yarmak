from flask import Blueprint, jsonify, abort
from backend.community_store import get_article as get_article_from_store, list_articles as list_all_articles

bp = Blueprint('content', __name__)


@bp.get('/articles')
def list_articles():
    items = list_all_articles()
    return jsonify({'items': items, 'total': len(items)})


@bp.get('/articles/<int:article_id>')
def get_article(article_id: int):
    article = get_article_from_store(article_id)
    if article is None:
        abort(404)
    return jsonify(article)
