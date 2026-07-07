from flask import Flask, jsonify
from flask_cors import CORS

from backend.api.ai_api import bp as ai_bp
from backend.api.content_api import bp as content_bp
from backend.api.search_api import bp as search_bp
from backend.api.settings_api import bp as settings_bp
from backend.api.stats_api import bp as stats_bp
from backend.api.community_api import bp as community_bp
from backend.config import Config

app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

app.register_blueprint(search_bp, url_prefix='/api')
app.register_blueprint(content_bp, url_prefix='/api')
app.register_blueprint(settings_bp, url_prefix='/api')
app.register_blueprint(stats_bp, url_prefix='/api')
app.register_blueprint(ai_bp, url_prefix='/api')
app.register_blueprint(community_bp, url_prefix='/api')


@app.get('/health')
def health():
    return jsonify(
        {
            'status': 'ok',
            'openai_configured': bool(Config.OPENAI_API_KEY),
            'model': Config.OPENAI_MODEL,
            'fallback_mode': Config.AI_FALLBACK_MODE,
        }
    )


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=Config.PORT, debug=Config.DEBUG)
