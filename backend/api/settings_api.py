from flask import Blueprint, jsonify, request
from backend.data_store import SETTINGS

bp = Blueprint('settings', __name__)

@bp.get('/settings')
def get_settings():
    return jsonify(SETTINGS)

@bp.post('/settings')
def update_settings():
    payload = request.get_json(silent=True) or {}
    SETTINGS.update({k: v for k, v in payload.items() if k in SETTINGS})
    return jsonify(SETTINGS)
