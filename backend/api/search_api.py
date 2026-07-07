from flask import Blueprint, jsonify, request

from backend.community_store import list_articles
from backend.search.vector_index import VectorIndex

bp = Blueprint('search', __name__)


def build_index() -> VectorIndex:
    articles = list_articles()
    index = VectorIndex()
    index.add([f"{a.get('title', '')} {a.get('text', '')}" for a in articles], articles)
    return index


@bp.get('/search')
def search():
    query = request.args.get('q', '').strip()
    limit = min(max(int(request.args.get('limit', '20')), 1), 50)
    if not query:
        return jsonify({'query': query, 'results': [], 'total': 0})
    results = build_index().search(query, k=limit)
    return jsonify({'query': query, 'results': results, 'total': len(results)})
