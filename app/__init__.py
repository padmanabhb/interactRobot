from flask import Flask
from flask_cors import CORS
from app.config import Config
from app.utils.logger import Logger
from app.api.queue_manager import QueueManager

queue_manager = None

def create_app(config=None):
    """Create and configure Flask application"""
    app = Flask(__name__)

    # Load configuration
    if config:
        app.config.from_object(config)
    else:
        app.config.from_object(Config)

    # Initialize CORS
    CORS(app)

    # Setup logging
    Logger.setup_logging(app)

    # Initialize queue manager
    global queue_manager
    queue_manager = QueueManager(max_queue_size=Config.QUEUE_MAX_SIZE)
    queue_manager.start()
    app.queue_manager = queue_manager

    # Register blueprints
    from app.api import routes
    app.register_blueprint(routes.bp)

    return app
