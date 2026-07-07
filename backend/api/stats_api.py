from flask import Blueprint, jsonify
from backend.data_store import ARTICLES

bp = Blueprint('stats', __name__)

@bp.get('/stats')
def stats():
    categories = {}
    for article in ARTICLES:
        categories[article['category']] = categories.get(article['category'], 0) + 1
    return jsonify({
        'articles_total': len(ARTICLES),
        'categories': categories,
    })
