"""Flask application factory."""

import logging
from flask import Flask
from flask_cors import CORS

from app.config.settings import config, logger
from app.models.db import init_db
from app.routes.api import register_blueprint as register_api
from app.routes.ui import register_blueprint as register_ui


def create_app():
    """Create Flask application."""
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = config.flask.secret_key
    app.config['SESSION_TYPE'] = 'filesystem'
    
    # CORS
    CORS(app)
    
    # Initialize database
    try:
        engine, SessionLocal = init_db(config.database.url)
        app.db_engine = engine
        app.SessionLocal = SessionLocal
        logger.info("Database initialized")
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        raise
    
    # Register blueprints
    register_api(app)
    register_ui(app)
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return {'error': 'Not found'}, 404
    
    @app.errorhandler(500)
    def server_error(error):
        logger.error(f"Server error: {error}")
        return {'error': 'Internal server error'}, 500
    
    logger.info("Flask app created successfully")
    return app
