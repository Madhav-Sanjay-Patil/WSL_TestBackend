from flask import Flask
from config import Config
from app.models import db, jwt

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    jwt.init_app(app)

    with app.app_context():
        # Import routes here to avoid circular imports
        from app import auth, routes
        app.register_blueprint(auth.auth_bp)
        app.register_blueprint(routes.main_bp)

    return app
