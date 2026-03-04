from flask import Flask
from .extensions import db, jwt, limiter, admin
from .routes import api
from .admin import setup_admin
from config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    jwt.init_app(app)
    limiter.init_app(app)

    app.register_blueprint(api)

    with app.app_context():
        db.create_all()

    setup_admin(app)

    return app
