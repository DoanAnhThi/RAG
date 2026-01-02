"""
Main Flask application for RAG system
"""

from flask import Flask
from flask_cors import CORS
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_app():
    """Create and configure Flask application"""
    app = Flask(__name__)

    # Configure CORS
    cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000")
    CORS(app, origins=cors_origins.split(","))

    # Register blueprints
    from routes.chat import chat_bp
    from routes.upload import upload_bp
    from routes.search import search_bp

    app.register_blueprint(chat_bp, url_prefix='/api')
    app.register_blueprint(upload_bp, url_prefix='/api')
    app.register_blueprint(search_bp, url_prefix='/api')

    # Health check endpoint
    @app.route('/api/health', methods=['GET'])
    def health():
        return {"status": "healthy", "message": "RAG API is running"}

    return app

# Create app instance
app = create_app()

if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=int(os.getenv('PORT', 5000)),
        debug=os.getenv('FLASK_ENV') == 'development'
    )
