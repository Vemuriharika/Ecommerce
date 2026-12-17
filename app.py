"""
WatsonMart E-Commerce Store — Application Factory
Entry point: python app.py
"""

import os
from flask import Flask, render_template, request, g
from flask_login import LoginManager
from flask_migrate import Migrate
from dotenv import load_dotenv

# Load .env before reading config so environment variables are available
load_dotenv()

from config import config
from models import db, bcrypt, User
from utils import register_template_filters
from routes import main_bp, register_error_handlers
from auth import auth_bp
from cart import cart_bp
from admin import admin_bp
from chat import chat_bp


def create_app(config_name: str | None = None) -> Flask:
    """Application factory."""
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "development")

    app = Flask(__name__, instance_relative_config=True)

    # ── Configuration ─────────────────────────────────────────
    app.config.from_object(config[config_name])

    # Ensure required directories exist
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(os.path.join(app.config["UPLOAD_FOLDER"], "products"),          exist_ok=True)
    os.makedirs(os.path.join(app.config["UPLOAD_FOLDER"], "avatars"),           exist_ok=True)
    os.makedirs(os.path.join(app.config["UPLOAD_FOLDER"], "profile_pictures"),  exist_ok=True)
    os.makedirs(os.path.join(app.config["UPLOAD_FOLDER"], "categories"),        exist_ok=True)
    os.makedirs(app.instance_path, exist_ok=True)

    # ── Extensions ─────────────────────────────────────────────
    db.init_app(app)
    bcrypt.init_app(app)
    Migrate(app, db)

    # ── Flask-Login ────────────────────────────────────────────
    login_manager = LoginManager(app)
    login_manager.login_view        = "auth.login"
    login_manager.login_message     = "Please sign in to access that page."
    login_manager.login_message_category = "warning"
    login_manager.session_protection = "strong"

    @login_manager.user_loader
    def load_user(user_id: str):
        return db.session.get(User, int(user_id))

    # ── CSRF (Flask-WTF global) ────────────────────────────────
    # Store the extension on app.extensions["csrf"] so init_api() can exempt
    # the /api/* blueprint from CSRF checks (JWT bearer auth is used instead).
    from flask_wtf.csrf import CSRFProtect
    csrf = CSRFProtect(app)
    app.extensions["csrf"] = csrf

    # ── Blueprints ─────────────────────────────────────────────
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(chat_bp)   # AI chat widget — POST /chat, GET /chat/history

    # ── REST API (IBM watsonx Orchestrate) ─────────────────────
    from api import init_api
    init_api(app)

    # ── Template Helpers ───────────────────────────────────────
    register_template_filters(app)
    register_error_handlers(app)

    # Inject categories + avatar helper into every template
    from models import Category
    @app.context_processor
    def inject_globals():
        from flask_login import current_user
        from flask import url_for as _url_for

        def user_avatar_url(user=None):
            """
            Return a fully-resolved static URL for the user's avatar.
            Falls back to default-avatar.png when no picture is uploaded.
            Called in templates as: user_avatar_url()  or  user_avatar_url(some_user)
            """
            u = user or current_user
            try:
                path = u.avatar_url          # property on User model
            except AttributeError:
                path = "images/default-avatar.png"
            return _url_for("static", filename=path)

        cats = Category.query.filter_by(is_active=True).order_by(Category.sort_order).all()
        return {
            "categories":      cats,
            "current_user":    current_user,
            "user_avatar_url": user_avatar_url,
        }

    # Security headers
    @app.after_request
    def set_security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"]        = "SAMEORIGIN"
        response.headers["X-XSS-Protection"]       = "1; mode=block"
        return response

    return app


# ── Database Initialization ────────────────────────────────────

def init_db(app: Flask):
    """Create tables and optionally seed initial data."""
    with app.app_context():
        db.create_all()
        print("[OK] Database tables created.")


# ── Entry Point ────────────────────────────────────────────────

if __name__ == "__main__":
    app = create_app("development")
    with app.app_context():
        db.create_all()
        print("[OK] Database ready.")

        # Auto-seed if empty
        from models import User, Category, Product
        if User.query.count() == 0:
            print("[INFO] Database is empty - running seeder...")
            from seed import seed
            seed()

    app.run(
        debug=True,
        host="0.0.0.0",
        port=5000,
        use_reloader=True,
    )
