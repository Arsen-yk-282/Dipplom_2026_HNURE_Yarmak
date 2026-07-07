from flask import Blueprint, jsonify, request

from backend.ai_service import AIServiceError, OpenAIService
from backend.community_store import list_articles
from backend.search.vector_index import VectorIndex

bp = Blueprint('ai', __name__)
service = OpenAIService()


def _search_local(query: str) -> list[dict]:
    articles = list_articles()
    index = VectorIndex()
    index.add([f"{a.get('title', '')} {a.get('text', '')}" for a in articles], articles)
    return index.search(query, k=5)


def _resolve_results(payload: dict) -> list[dict]:
    results = payload.get('results')
    if isinstance(results, list) and results:
        return results
    query = str(payload.get('query', '')).strip()
    if query:
        return _search_local(query)
    return []


@bp.post('/ai/ask')
def ask_ai():
    payload = request.get_json(silent=True) or {}
    question = str(payload.get('question', '')).strip()
    language = str(payload.get('language', 'ru')).strip() or 'ru'
    if not question:
        return jsonify({'error': 'question is required'}), 400

    results = _resolve_results(payload)
    try:
        response = service.ask(question=question, results=results, language=language, task='answer')
    except AIServiceError as exc:
        return jsonify({'error': str(exc)}), 502

    return jsonify({
        'answer': response.text,
        'model': response.model,
        'provider': response.provider,
        'fallback': response.fallback,
        'results_used': len(results),
    })


@bp.post('/ai/summarize')
def summarize_ai():
    payload = request.get_json(silent=True) or {}
    language = str(payload.get('language', 'ru')).strip() or 'ru'
    results = _resolve_results(payload)
    if not results:
        return jsonify({'error': 'query or results are required'}), 400

    prompt = str(payload.get('prompt', 'Summarize the results')).strip() or 'Summarize the results'
    try:
        response = service.ask(question=prompt, results=results, language=language, task='summary')
    except AIServiceError as exc:
        return jsonify({'error': str(exc)}), 502

    return jsonify({
        'summary': response.text,
        'model': response.model,
        'provider': response.provider,
        'fallback': response.fallback,
        'results_used': len(results),
    })
